"""Inspect phrase fidelity and word boundaries with an existing offline Whisper."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
import whisper


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    if not args.model.is_file():
        parser.error("Supply the existing local model checkpoint")
    torch.set_num_threads(4)
    model = whisper.load_model(str(args.model), device="cuda")
    output = {}
    for path in args.files:
        pcm = whisper.load_audio(str(path))
        result = model.transcribe(
            pcm, language="en", temperature=0, condition_on_previous_text=False,
            word_timestamps=True, fp16=True,
        )
        key = f"{path.parent.name}/{path.name}"
        words = [word for section in result["segments"] for word in section["words"]]
        active = np.flatnonzero(np.abs(pcm) > .0045)
        output[key] = {
            "text": result["text"].strip(), "words": words,
            "seconds": round(len(pcm) / 16000, 3),
            "active_seconds": [round(active[0]/16000, 3), round(active[-1]/16000, 3)],
        }
        print(f"{key}: {output[key]['text']}", flush=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
