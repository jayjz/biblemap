"""Verify the Romanus master using the Second Gate FFprobe and FFmpeg gates."""

import hashlib
import json
import re
import subprocess
import wave
from fractions import Fraction

from PIL import Image

from render import MASTER, ROOT, STEMS, clock, load_edit


def run(*args):
    result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(f"{args[0]} exited with {result.returncode}:\n{result.stderr[-2400:]}")
    return result


def verify_captions(cues, timing):
    blocks = MASTER.with_suffix(".srt").read_text(encoding="utf-8").strip().split("\n\n")
    raw_diffs = []
    for i, (block, cue, measured) in enumerate(zip(blocks, cues, timing, strict=True), 1):
        number, interval, *lines = block.splitlines()
        start, end, text = cue
        if number != str(i) or interval != f"{clock(start)} --> {clock(end)}":
            raise ValueError(f"Invalid SRT interval {number}")
        if not 1 <= len(lines) <= 2 or "\n".join(lines) != text:
            raise ValueError(f"Caption content differs from the compositor at {number}")
        raw_diffs.extend((abs(start/24 - measured["speechStart"]), abs(end/24 - measured["speechEnd"])))
    maximum = round(1000*max(raw_diffs), 2)
    if maximum > 100:
        raise ValueError(f"Caption boundary differs from the processed voice by {maximum:.1f} ms")
    return {"cues": len(blocks), "maximum_lines": 2, "max_ms_from_acoustic_boundaries": maximum}


def verify_stems(frames):
    result = {}
    for name in ("narration", "ambience", "foley", "music", "mix"):
        with wave.open(str(STEMS / f"{name}.wav"), "rb") as file:
            params = (file.getnchannels(), file.getframerate(), file.getsampwidth(), file.getnframes())
        channels = 1 if name == "narration" else 2
        if params != (channels, 48000, 2, frames * 2000):
            raise ValueError(f"Invalid {name} format: {params}")
        result[name] = {"channels": channels, "sample_rate": 48000, "pcm_samples_per_channel": params[3]}
    return result


def verify_master(lock):
    probe = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                           "-show_entries", "frame=best_effort_timestamp",
                           "-select_streams", "v:0", "-show_frames", "-of", "json", str(MASTER)).stdout)
    streams = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                             "-of", "json", str(MASTER)).stdout)
    video, audio = streams["streams"]
    assert (video["codec_name"], video["width"], video["height"], video["pix_fmt"]) == (
        "h264", 1080, 1920, "yuv420p")
    assert video["color_range"] == "tv" and video["color_space"] == "bt709"
    assert video["color_transfer"] == video["color_primaries"] == "bt709"
    assert Fraction(video["avg_frame_rate"]) == Fraction(video["r_frame_rate"]) == 24
    frames = lock["frames"]
    ticks = int(1/(24*Fraction(video["time_base"])))
    assert [item["best_effort_timestamp"] for item in probe["frames"]] == list(range(0, frames*ticks, ticks))
    assert (audio["codec_name"], audio["sample_rate"], audio["channels"]) == ("aac", "48000", 2)
    assert float(video["start_time"]) == float(audio["start_time"]) == 0.0
    duration = frames / 24
    assert 60 <= duration <= 80
    assert abs(float(video["duration"]) - duration) < 1e-5
    assert abs(float(audio["duration"]) - duration) <= .022
    stats = run("ffmpeg", "-hide_banner", "-nostats", "-xerror", "-threads", "3", "-i", str(MASTER),
                "-map", "0:v:0", "-map", "0:a:0", "-vf",
                "scale=360:640,blackdetect=d=0:pic_th=0.98:pix_th=0.035",
                "-af", "ebur128=peak=true,silencedetect=noise=-58dB:duration=0.20",
                "-f", "null", "-").stderr
    summary = stats.rsplit("Integrated loudness:", 1)[-1]
    loudness = float(re.search(r"I:\s+(-?[0-9.]+) LUFS", summary).group(1))
    peak = float(re.search(r"Peak:\s+(-?[0-9.]+) dBFS", summary).group(1))
    black = re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", stats)
    silence = re.findall(r"silence_start: ([0-9.]+)", stats)
    assert not black, f"Black detector flagged {black}"
    assert -16 <= loudness <= -14 and peak <= -1, f"Final AAC measures {loudness} LUFS, {peak} dBTP"
    with MASTER.open("rb") as file:
        header = file.read(2**19)
        assert 0 <= header.find(b"moov") < header.find(b"mdat"), "Missing fast start"
        file.seek(0)
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    return {
        "status": "passed", "complete_decode": True, "frames": frames, "fps": 24,
        "duration_seconds": round(duration, 9), "width": 1080, "height": 1920,
        "picture": "H.264 High, yuv420p, limited-range BT.709",
        "audio": "AAC LC stereo, 48000 Hz", "audio_duration_seconds": float(audio["duration"]),
        "lufs_integrated": loudness, "dbtp": peak, "silence_starts_seconds": [float(i) for i in silence],
        "unintended_black_intervals": black, "fast_start": True, "bytes": MASTER.stat().st_size,
        "sha256": digest,
    }


def main():
    lock, groups, cues, _ = load_edit()
    result = verify_master(lock)
    result["captions"] = verify_captions(cues, groups)
    result["stems"] = verify_stems(lock["frames"])
    with Image.open(ROOT / "Romanus-of-Antioch-Cover.jpg") as cover:
        assert cover.format == "JPEG" and cover.size == (1080, 1920)
        cover.verify()
    result["cover_size"] = [1080, 1920]
    data = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    (ROOT / "Verification.json").write_text(data, encoding="utf-8")
    print(data, end="")


if __name__ == "__main__":
    main()
