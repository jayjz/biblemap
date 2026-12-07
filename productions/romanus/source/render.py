"""Second Gate raw RGB / H.264 render with replaceable frame-locked shots."""

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from picture import FPS, cover, film_frame
from sound import make_mix

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "media"
WORK = ROOT / "review"
STEMS = ROOT / "stems"
MASTER = ROOT / "Romanus-of-Antioch.mp4"


def read(name):
    return json.loads((ROOT / "source" / f"{name}.json").read_text(encoding="utf-8"))


def load_edit():
    lock = read("timing")
    lines = read("narration")
    plan = read("shot-plan")
    if lock["fps"] != FPS:
        raise ValueError("Invalid time base")
    groups = []
    captions = []
    for item, timing in zip(lines, lock["cues"], strict=True):
        if item["id"] != timing["id"]:
            raise ValueError("Narration and audio lock IDs differ")
        groups.append({**item, **timing})
        start, end = timing["captionStart"], timing["captionEnd"]
        if not (0 <= start < end <= lock["frames"]) or (captions and start < captions[-1][1]):
            raise ValueError(f"Invalid caption boundary: {item['id']}")
        captions.append((start, end, item["cues"][0].replace("|", "\n")))
    shots = []
    for item, timing in zip(plan, lock["shots"], strict=True):
        if item["id"] != timing["id"]:
            raise ValueError("Shot plan and edit IDs differ")
        shots.append({**item, **timing})
    return lock, groups, captions, shots


def clock(index):
    elapsed_ms = round(index * 1000 / FPS)
    minutes, remaining = divmod(elapsed_ms, 60000)
    seconds, milliseconds = divmod(remaining, 1000)
    return f"00:{minutes:02}:{seconds:02},{milliseconds:03}"


def write_editorial(groups, cues, shots):
    srt = "\n\n".join(f"{i}\n{clock(start)} --> {clock(end)}\n{text}"
                      for i, (start, end, text) in enumerate(cues, 1))
    (ROOT / "Romanus-of-Antioch.srt").write_text(srt + "\n", encoding="utf-8")
    transcript = "\n\n".join(item.get("perform", item["cues"][0].replace("|", " ")) for item in groups)
    (ROOT / "Narration.md").write_text(
        "# Romanus of Antioch · Narration\n\nSourced editorial paraphrase. Synthesized locally with Genesis Chatterbox.\n\n"
        + transcript + "\n", encoding="utf-8")
    rows = ["# Shot manifest", "",
            "Frame ranges are inclusive at 24 fps. Match these to the actual voice lock in `source/timing.json`.", "",
            "| Shot and frames | Discovery and action | Camera | Narration | Sound | Source and plate |",
            "| --- | --- | --- | --- | --- | --- |"]
    for shot in shots:
        rows.append(f"| {shot['id']} · {shot['start']}–{shot['end']-1} | {shot['discovery']} {shot['action']} "
                    f"| {shot['camera']} | {shot['narration']} | {shot['audio']} | "
                    f"{shot['source']} · `media/{shot['plate']}.webp` |")
    (ROOT / "SHOT-MANIFEST.md").write_text("\n".join(rows) + "\n", encoding="utf-8")


def encode_shot(size, cues, shot, times, directory, preview):
    w, h = size
    target = directory / f"{shot['id']}.mp4"
    pending = target.with_suffix(".partial.mp4")
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-thread_queue_size", "8",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{w}x{h}",
        "-framerate", str(FPS), "-i", "-", "-an", "-filter_threads", "2", "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-c:v", "libx264", "-threads:v", "3", "-preset", "veryfast" if preview else "medium",
        "-crf", "21" if preview else "16", "-profile:v", "high", "-level:v", "4.1",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-color_range", "tv", "-bsf:v", "h264_metadata=colour_primaries=1:"
        "transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
        "-video_track_timescale", "24000", str(pending),
    ]
    encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        with encoder.stdin as pipe:
            for index in range(shot["start"], shot["end"]):
                pipe.write(film_frame(index, size, cues, shot, times).tobytes())
    finally:
        code = encoder.wait()
        if code:
            raise RuntimeError(f"FFmpeg exited with {code} on {target.name}")
    pending.replace(target)
    print(f"{'Proxy' if preview else '1080'} {shot['id']}: {shot['end']-shot['start']} frames", flush=True)


def mux(shots, directory, target, count, gain):
    playlist = directory / "join.ffconcat"
    lines = ["ffconcat version 1.0"]
    for shot in shots:
        name = f"{shot['id']}.mp4"
        if not (directory / name).is_file():
            raise FileNotFoundError(directory / name)
        lines.extend((f"file '{name}'", f"duration {(shot['end']-shot['start'])/FPS:.9f}"))
    playlist.write_text("\n".join(lines) + "\n", encoding="ascii")
    pending = target.with_suffix(".partial.mp4")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "concat", "-safe", "1", "-i", str(playlist), "-i", str(STEMS / "mix.wav"),
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-video_track_timescale", "24000",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-af", f"volume={gain:.3f}dB,alimiter=limit=.82:level=false:latency=true",
        "-t", f"{count/FPS:.9f}", "-movflags", "+faststart",
        "-metadata", "title=Romanus of Antioch: The Unlit Fire", "-metadata", "artist=BibleMap",
        "-metadata", "comment=Eusebius, Martyrs of Palestine | AI interpretive imagery and synthetic narration",
        str(pending),
    ], check=True)
    pending.replace(target)


def samples(shots, cues, times):
    size = (360, 640)
    for offset in range(0, len(shots), 5):
        canvas = Image.new("RGB", (5 * 184, 3 * 344), "#1b1917")
        draw = ImageDraw.Draw(canvas)
        for column, shot in enumerate(shots[offset:offset+5]):
            for row, part in enumerate((.15, .50, .84)):
                index = shot["start"] + round((shot["end"]-shot["start"]-1) * part)
                still = film_frame(index, size, cues, shot, times)
                still.save(WORK / f"proxy-{shot['id']}-{index:04}.jpg", quality=93)
                x, y = column * 184, row * 344
                canvas.paste(still.resize((180,320), Image.Resampling.LANCZOS), (x,y))
                draw.text((x+3,y+324), f"{shot['id']}  {index}", fill="#eee2ce")
        canvas.save(WORK / f"proxy-sheet-{offset//5+1}.jpg", quality=90)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true", help="Use the 360 × 640 picture proxy")
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--stills", action="store_true")
    parser.add_argument("--shots", nargs="+", help="Replace named shot segments only")
    parser.add_argument("--resume", action="store_true", help="Reuse verified completed segments")
    parser.add_argument("--mux-only", action="store_true", help="Remux existing shot segments and stems")
    parser.add_argument("--gain", type=float, default=-3.45)
    args = parser.parse_args()

    lock, groups, cues, shots = load_edit()
    times = {group["id"]: group["in"] for group in groups}
    WORK.mkdir(exist_ok=True)
    write_editorial(groups, cues, shots)
    if args.audio_only or (not args.stills and not (STEMS / "mix.wav").is_file()):
        ends = make_mix(groups, MEDIA, STEMS, lock["frames"]/FPS, shots)
        if any(abs(group["end"]-end) > 1e-5 for group, end in zip(groups, ends, strict=True)):
            raise ValueError("Mix differs from audio lock")
    if args.audio_only:
        return
    cover((1080, 1920)).save(ROOT / "Romanus-of-Antioch-Cover.jpg", quality=95, subsampling=0)
    if args.stills:
        samples(shots, cues, times)
        return

    directory = WORK / ("proxy-shots" if args.preview else "native-shots")
    directory.mkdir(exist_ok=True)
    size = (360, 640) if args.preview else (1080, 1920)
    selected = set(args.shots or [])
    if selected - {shot["id"] for shot in shots}:
        parser.error("Unknown shot ID")
    if not args.mux_only:
        for shot in shots:
            if selected and shot["id"] not in selected:
                continue
            if args.resume and (directory / f"{shot['id']}.mp4").is_file():
                continue
            encode_shot(size, cues, shot, times, directory, args.preview)
    target = WORK / "preview.mp4" if args.preview else MASTER
    mux(shots, directory, target, lock["frames"], args.gain)
    print(target, flush=True)


if __name__ == "__main__":
    main()
