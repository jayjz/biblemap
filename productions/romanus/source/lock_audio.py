"""Set edit and caption times from the selected, naturally paced performances."""

import argparse
import json
import shutil
from math import ceil
from pathlib import Path

import numpy as np

from sound import RATE, voice_take
from voice import PRIVATE, REFERENCES

ROOT = Path(__file__).resolve().parents[1]
FPS = 24


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def frame(seconds):
    return round(seconds * FPS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", choices=REFERENCES)
    parser.add_argument("--seed", nargs=2, action="append", default=[], metavar=("CUE", "SEED"))
    args = parser.parse_args()
    private = PRIVATE / "takes" / args.reference
    selected = dict(args.seed)
    script = read_json(ROOT / "source" / "narration.json")
    plans = read_json(ROOT / "source" / "shot-plan.json")
    voice = ROOT / "media" / "voice"
    voice.mkdir(parents=True, exist_ok=True)

    cues = []
    onset = frame(.12) / FPS
    for item in script:
        cue = item["id"]
        seed = int(selected.get(cue, 19261 + int(cue) * 11))
        audio = private / f"{cue}-{seed}.wav"
        take = voice_take(audio, 30)
        audible = np.flatnonzero(np.abs(take) > .006)
        stop = onset + len(take) / RATE
        cues.append({
            "id": cue,
            "in": onset,
            "limit": stop + .25,
            "end": stop,
            "speechStart": onset + audible[0] / RATE,
            "speechEnd": onset + audible[-1] / RATE,
            "captionStart": frame(onset + audible[0] / RATE),
            "captionEnd": frame(onset + audible[-1] / RATE + .039),
            "seed": seed,
        })
        shutil.copyfile(audio, voice / f"{cue}.wav")
        onset = ceil((stop + item["gap"]) * FPS) / FPS

    cue_by_id = {item["id"]: item for item in cues}
    # A final hold lets the name and production disclosure remain readable.
    frames = max(60 * FPS, frame(onset))
    if frames > 80 * FPS:
        raise ValueError(f"Performance exceeds the 80 s window: {frames / FPS:.3f} seconds")
    starts = [max(0, frame(cue_by_id[item["cue"]]["in"] - item["lead"])) for item in plans]
    shots = [
        {"id": item["id"], "start": start, "end": end}
        for item, start, end in zip(plans, starts, starts[1:] + [frames], strict=True)
    ]
    if any(item["start"] >= item["end"] for item in shots):
        raise ValueError("Shot windows must be in strictly ascending frame order")
    result = {"fps": FPS, "frames": frames, "voice": args.reference, "cues": cues, "shots": shots}
    path = ROOT / "source" / "timing.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in shots:
        print(f"{item['id']:18} {item['start']:4}–{item['end'] - 1:4}  {item['start']/FPS:06.2f}s")
    print(f"Locked {frames} frames, {frames / FPS:.3f} seconds")


if __name__ == "__main__":
    main()
