"""Batch the canonical BibleMap Chatterbox workflow on the existing local model."""

import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT.parent.parent / ".narration-local" / "romanus-tiktok"
REFERENCES = ("philosopher", "natural", "storyteller")
AUDITION_CUES = ("01", "05", "15")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", choices=REFERENCES)
    parser.add_argument("--cues", nargs="+")
    parser.add_argument("--seed-offset", type=int, default=0)
    args = parser.parse_args()

    os.environ["HF_HUB_OFFLINE"] = "1"
    import soundfile
    import torch
    from chatterbox.tts import ChatterboxTTS

    voice_dir = Path(os.environ["BIBLEMAP_NARRATION_VOICE_DIR"]).resolve(strict=True)
    model_dir = Path(os.environ["BIBLEMAP_NARRATION_MODEL_DIR"]).resolve(strict=True)
    script = json.loads((ROOT / "source" / "narration.json").read_text(encoding="utf-8"))
    audition = args.reference is None
    selection = args.cues or (AUDITION_CUES if audition else [item["id"] for item in script])
    if not set(selection) <= {item["id"] for item in script}:
        parser.error("Unknown cue")
    model = ChatterboxTTS.from_local(model_dir, device="cuda")
    exaggeration, cfg, temperature = .43, .46, .68

    for name in REFERENCES if audition else (args.reference,):
        out = PRIVATE / ("auditions" if audition else "takes") / name
        out.mkdir(parents=True, exist_ok=True)
        reference = (voice_dir / f"{name}.wav").resolve(strict=True)
        if reference.parent != voice_dir:
            raise ValueError("The authorized reference must be in the canonical library")
        model.prepare_conditionals(str(reference), exaggeration=exaggeration)
        for item in script:
            cue = item["id"]
            if cue not in selection:
                continue
            seed = 19261 + int(cue) * 11 + args.seed_offset
            take = out / f"{cue}-{seed}.wav"
            if take.exists():
                continue
            text = item.get("perform", " ".join(item["cues"]).replace("|", " "))
            torch.manual_seed(seed)
            samples = model.generate(
                text, exaggeration=exaggeration, cfg_weight=cfg, temperature=temperature,
            ).squeeze(0).detach().cpu()
            if samples.ndim != 1 or not samples.numel() or not torch.isfinite(samples).all():
                raise ValueError(f"Invalid waveform for cue {cue}")
            maximum = float(samples.abs().max())
            if maximum < .0001:
                raise ValueError(f"Silent waveform for cue {cue}")
            samples *= min(1., .98 / maximum)
            pending = take.with_suffix(".partial.wav")
            soundfile.write(pending, samples.numpy(), model.sr, subtype="PCM_16")
            pending.replace(take)
            print(f"{name} | {cue} | seed {seed} | {samples.numel() / model.sr:.3f}s", flush=True)


if __name__ == "__main__":
    main()
