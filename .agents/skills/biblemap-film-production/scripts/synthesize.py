"""Render one private, voice-conditioned film narration take."""

import argparse
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def wav_name(value: str) -> str:
    if Path(value).name != value or Path(value).suffix.lower() != ".wav":
        raise argparse.ArgumentTypeError("Use a WAV basename, without directories.")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text-file", type=Path, required=True, help="UTF-8 text for one take")
    parser.add_argument("--reference", type=wav_name, required=True, help="Authorized voice WAV basename")
    parser.add_argument("--output", type=wav_name, required=True, help="WAV basename in .narration-local/")
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    parser.add_argument("--exaggeration", type=float, default=0.65)
    parser.add_argument("--cfg-weight", type=float, default=0.3)
    args = parser.parse_args()

    voice_dir = os.environ.get("BIBLEMAP_NARRATION_VOICE_DIR")
    if not voice_dir or not Path(voice_dir).is_absolute():
        parser.error("Set BIBLEMAP_NARRATION_VOICE_DIR to the absolute path of the authorized voice directory.")
    voice_root = Path(voice_dir).resolve()
    reference = (voice_root / args.reference).resolve()
    if reference.parent != voice_root or not reference.is_file():
        parser.error("The selected reference WAV is unavailable in BIBLEMAP_NARRATION_VOICE_DIR.")

    model_dir = os.environ.get("BIBLEMAP_NARRATION_MODEL_DIR")
    if model_dir and (not Path(model_dir).is_absolute() or not Path(model_dir).is_dir()):
        parser.error("BIBLEMAP_NARRATION_MODEL_DIR must point to an existing absolute model directory.")
    try:
        text = args.text_file.read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError) as error:
        parser.error(f"Cannot read the UTF-8 narration text file: {error}")
    if not text:
        parser.error("The narration text file is empty.")

    # Chatterbox reads this setting through huggingface_hub at import time.
    os.environ["HF_HUB_OFFLINE"] = "1"
    try:
        import soundfile
        import torch
        from chatterbox.tts import ChatterboxTTS
        from huggingface_hub.errors import LocalEntryNotFoundError
    except (ImportError, OSError) as error:
        parser.exit(1, f"Cannot load narration dependencies. Use the local Chatterbox environment: {error}\n")

    if args.device == "cuda" and not torch.cuda.is_available():
        parser.exit(1, "CUDA is unavailable in this Python environment. Check PyTorch or select --device cpu.\n")
    try:
        if soundfile.info(reference).frames == 0:
            parser.error("The selected reference WAV contains no audio.")
    except soundfile.SoundFileError as error:
        parser.exit(1, f"Cannot decode the selected reference WAV: {error}\n")

    try:
        if model_dir:
            model = ChatterboxTTS.from_local(Path(model_dir), device=args.device)
        else:
            model = ChatterboxTTS.from_pretrained(device=args.device)
    except (LocalEntryNotFoundError, FileNotFoundError) as error:
        parser.exit(1, f"Chatterbox model files are unavailable locally. Check the cache or model directory: {error}\n")

    samples = model.generate(
        text,
        audio_prompt_path=str(reference),
        exaggeration=args.exaggeration,
        cfg_weight=args.cfg_weight,
    ).squeeze(0).detach().cpu()
    if samples.ndim != 1 or not samples.numel() or not torch.isfinite(samples).all():
        parser.exit(1, "Chatterbox did not return valid mono audio.\n")
    if samples.abs().max() < 1 / 32768:
        parser.exit(1, "Chatterbox returned silent audio.\n")

    output_dir = Path(__file__).resolve().parents[4] / ".narration-local"
    output_dir.mkdir(exist_ok=True)
    if output_dir.resolve() != output_dir:
        parser.exit(1, "The private output directory must be inside this worktree.\n")
    output = output_dir / args.output
    with NamedTemporaryFile(suffix=".wav", dir=output_dir, delete=False) as temp_file:
        temp_path = Path(temp_file.name)
    try:
        soundfile.write(temp_path, samples.numpy(), model.sr, subtype="PCM_16")
        temp_path.replace(output)
    finally:
        temp_path.unlink(missing_ok=True)
    print(f"Wrote {output} ({samples.numel() / model.sr:.2f} s, {model.sr} Hz, mono PCM_16)")


if __name__ == "__main__":
    main()
