"""Second Gate voice assembly, with original Antioch ambience, Foley and score."""

import subprocess
import wave

import numpy as np

RATE = 48000


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def voice_take(path, space):
    filters = (
        "highpass=f=78,lowpass=f=11200,equalizer=f=235:t=q:w=1:g=-1.3,"
        "equalizer=f=2800:t=q:w=1:g=1.3,acompressor=threshold=0.13:ratio=1.9:attack=8:release=75"
    )

    def read(extra=""):
        data = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(path), "-af", filters + extra,
            "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-",
        ])
        pcm = np.frombuffer(data, dtype="<f4").copy()
        audible = np.flatnonzero(abs(pcm) > 0.0045)
        return pcm[max(0, audible[0] - 1440):audible[-1] + 2880]

    pcm = read()
    if len(pcm) / RATE > space - 0.06:
        speed = len(pcm) / RATE / (space - 0.14)
        pcm = read(f",atempo={speed:.6f}")
    if len(pcm) / RATE >= space:
        raise ValueError(f"Narration exceeds cue window: {path}")
    pcm *= 0.102 / np.sqrt(np.mean(pcm ** 2))
    pcm[:576] *= np.linspace(0, 1, 576)
    pcm[-1056:] *= np.linspace(1, 0, 1056)
    return pcm


def wave_file(path, data):
    pcm = (np.clip(data, -.999, .999) * 32767).astype("<i2")
    channels = 1 if data.ndim == 1 else data.shape[1]
    with wave.open(str(path), "wb") as output:
        output.setparams((channels, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes(pcm.tobytes())


def make_mix(groups, media, stems, duration, shots):
    count = round(duration * RATE)
    clock = np.arange(count) / RATE
    rng = np.random.default_rng(1217)
    narration = np.zeros(count, dtype=np.float32)
    duck = np.ones(count, dtype=np.float32)
    narration_ends = []
    for index, group in enumerate(groups, 1):
        onset = group["in"]
        take = voice_take(media / "voice" / f"{index:02}.wav", group["limit"] - onset)
        start = round(onset * RATE)
        narration[start:start + len(take)] = take
        end = (start + len(take)) / RATE
        narration_ends.append(end)
        duck = np.minimum(duck, 1 - 0.60 * smooth((clock - onset + 0.18) / 0.21)
                          * smooth((end + 0.51 - clock) / 0.46))
        print(f"Voice {index:02}: {onset:05.2f} to {end:05.2f}", flush=True)

    cue = {group["id"]: group["in"] for group in groups}
    scene = {shot["id"]: shot["start"] / 24 for shot in shots}
    street = scene["03-street"]
    crowd_stop = scene["09-return"] - .40
    extinguish = scene["11-lamp"] + 1.13
    page = scene["12-greek"]
    rain = scene["05-offering"]

    def window(attack, release, fade):
        return smooth((clock - attack) / fade) * smooth((release - clock) / fade)

    # Reflections and people give way to a dry, sparse room and one held silence.
    floor = rng.normal(size=count)
    low = np.convolve(floor, np.hanning(121) / 60, mode="same")
    high = np.convolve(floor, np.hanning(15) / 7, mode="same")
    room = .63 + .64 * window(street-1.03, crowd_stop, .82)
    room += .25 * window(scene["14-prison"]-.16, scene["15-remembrance"]+.12, .62)
    silence = 1 - .96 * window(extinguish-.06, page+.25, .25)
    base = room * silence * (.022 * low + .006 * high)
    bed = np.column_stack((base, 0.92 * base + 0.08 * np.roll(base, 128)))
    foley = np.zeros_like(bed)

    def place(bus, when, body, pan=0., space=0.):
        at = round(when * RATE)
        if at < 0 or at >= count:
            return
        length = min(len(body), count - at)
        bus[at:at + length, 0] += body[:length] * (1 - 0.28 * pan)
        bus[at:at + length, 1] += body[:length] * (1 + 0.28 * pan)
        if space:
            place(bus, when + .042, space * .28 * body, -pan)
            place(bus, when + .087, space * .16 * body, pan)
            place(bus, when + .141, space * .10 * body, -pan)

    def impact(when, frequencies, decay, gain, grit, pan=0., space=0.):
        t = np.arange(round(decay * RATE * 8)) / RATE
        modes = sum(np.sin(2 * np.pi * f * t) / (1 + i * .39)
                    * np.exp(-t * (1 + i * .5) / decay) for i, f in enumerate(frequencies))
        noise = np.convolve(rng.normal(size=len(t)), np.hanning(9) / 4, mode="same")
        hit = smooth(t / .0012) * (modes + grit * noise * np.exp(-t / .014))
        place(foley, when, gain * hit, pan, space)

    def scrape(when, length, gain, center, rate, pan=0.):
        t = np.arange(round(length * RATE)) / RATE
        noise = np.convolve(rng.normal(size=len(t)), np.hanning(35) / 17, mode="same")
        phase = 2 * np.pi * (center * t + rate * t ** 2 + .42 * np.sin(34 * t))
        body = smooth(t / .07) * smooth((length - t) / .15) * (1 + .24 * np.sin(41 * t))
        place(foley, when, body * gain * (.43 * np.sin(phase) + .57 * noise), pan, .55)

    # Breath-shaped wordless crowd, spread across near and far positions.
    for person in range(7):
        pitch = (114, 141, 177, 199, 220, 155, 103)[person]
        pan = (person - 3) / 4
        for i, when in enumerate(np.arange(street-1.20 + person*.17, crowd_stop-.65, 1.17 + .11*person)):
            length = min(crowd_stop - when, rng.uniform(.28, .87))
            t = np.arange(round(length*RATE))/RATE
            vowel = 2*np.pi*pitch*t + np.sin(2*np.pi*(2.6+person*.38)*t)*.95
            body = (np.sin(vowel) + .33*np.sin(2*vowel) + .26*np.sin(4*vowel)
                    + .10*np.sin(7*vowel))*smooth(t/.085)*smooth((length-t)/.16)
            dip = .38 if scene["06-witness"] <= when else 1
            place(bed, when, (.0042+.001*(i%3))*dip*body, pan, .26)

    scrape(.022, .39, .035, 83, -28, .28)
    impact(scene["02-timbers"]+.32, (83, 149, 267, 485), .095, .049, 1.1, -.24, .2)
    impact(street+.66, (396, 610, 1017, 1603), .055, .042, .48, -.52, .14)
    impact(street+1.05, (485, 744, 1101), .046, .035, .41, -.30, .19)
    for instant, amplitude, pan in [(street-.30,.039,-.2),(street+.28,.037,.15),
                                     (street+.98,.036,.38),(street+1.51,.032,.43),
                                     (street+2.35,.024,.53),(scene["06-witness"]+.32,.031,-.26),
                                     (scene["08-arrest"]+.20,.064,-.34),
                                     (scene["08-arrest"]+.75,.048,-.12),
                                     (scene["10-wall"]+.20,.029,-.54),
                                     (scene["10-wall"]+.69,.037,-.37)]:
        impact(instant, (89, 139, 214, 383), .034, amplitude, 2.2, pan, .65)
    for instant, length, gain, pan in [(scene["04-shrine"]+.18,.52,.010,.36),
                                       (scene["07-confession"]+.23,.40,.018,.18),
                                       (scene["08-arrest"]+.17,.62,.034,-.28),
                                       (extinguish-.29,.32,.026,.23),
                                       (page-.14,.56,.022,-.21),
                                       (scene["13-syriac"]+.02,.81,.036,.32),
                                       (scene["15-remembrance"]+.18,.51,.018,.21)]:
        t = np.arange(round(length*RATE))/RATE
        noise = np.convolve(rng.normal(size=len(t)), np.hanning(11)/5, mode="same")
        envelope = smooth(t/.085)*smooth((length-t)/.15)
        place(foley, instant, gain*noise*envelope*(.72+.27*np.sin(t*85)), pan, .21)
    for i in range(16):
        impact(rain+.40+i*.065, (610+i*42,1147+i*66,2387+i*92),
               .014, .024-.0006*i, 1.5, .15, .27)
    scrape(cue["17"]-.07, 1.46, .052, 116, -18, -.37)
    impact(cue["17"]+1.61, (128,272,488,1122), .090, .090, .75, -.26, .92)

    # Two separated musical breaths leave streets, punishment and prison unscored.
    music = np.zeros_like(bed)

    def string(when, duration, pitch, level, rise, pan):
        t = np.arange(round(duration * RATE)) / RATE
        env = smooth(t / rise) * smooth((duration - t) / min(duration * .64, 2.1))
        curve = 2 * np.pi * pitch * t + .21 * smooth(t / .7) * np.sin(2 * np.pi * 4.16 * t)
        body = .7 * np.sin(curve) + .24 * np.sin(2.001 * curve + .2) + .06 * np.sin(3.01 * curve)
        place(music, when, level * env * body, pan, .64)

    for note in [(cue["14"]+.55,4.3,146.83,.024,1.5,-.23),
                 (cue["14"]+1.3,3.5,220,.013,1.8,.29),
                 (scene["15-remembrance"]+.28,6.2,110,.025,1.3,-.28),
                 (cue["19"]-.24,5.4,164.81,.018,1.5,.27),
                 (cue["19"]+.47,4.8,220,.013,1.7,-.07)]:
        string(*note)

    end = smooth((duration - clock[:, None]) / 1.2)
    bed *= (.64 + .36 * duck[:, None]) * end
    foley *= (.74 + .26 * duck[:, None]) * end
    music *= duck[:, None] * end
    mix = narration[:, None] + bed + foley + music
    mix = np.tanh(mix * 1.8) / np.tanh(1.8)
    stems.mkdir(parents=True, exist_ok=True)
    wave_file(stems / "mix.wav", mix)
    wave_file(stems / "narration.wav", narration)
    wave_file(stems / "ambience.wav", bed)
    wave_file(stems / "foley.wav", foley)
    wave_file(stems / "music.wav", music)
    return narration_ends
