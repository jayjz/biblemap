"""Render one private, voice-conditioned film narration take."""

import argparse
import os
from pathlib import Path, PureWindowsPath
from tempfile import NamedTemporaryFile


def wav_name(value: str) -> str:
    if (any(character in value for character in "/\\:")
            or PureWindowsPath(value).is_reserved()
            or Path(value).suffix.lower() != ".wav"):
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
    parser.add_argument("--seed", type=int, help="Optional PyTorch seed for comparable auditions")
    args = parser.parse_args()
    if not 0 <= args.exaggeration <= 1:
        parser.error("--exaggeration must be finite and between 0 and 1.")
    if not 0 < args.cfg_weight <= 1:
        parser.error("--cfg-weight must be finite, greater than 0, and at most 1.")
    if args.seed is not None and not 0 <= args.seed < 2**32:
        parser.error("--seed must be an unsigned 32-bit integer.")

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

    output_dir = Path(__file__).resolve().parents[4] / ".narration-local"
    if output_dir.resolve() != output_dir or (output_dir.exists() and not output_dir.is_dir()):
        parser.error("The private output directory must be inside this worktree.")
    output = output_dir / args.output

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

    if args.seed is not None:
        torch.manual_seed(args.seed)
    try:
        samples = model.generate(
            text,
            audio_prompt_path=str(reference),
            exaggeration=args.exaggeration,
            cfg_weight=args.cfg_weight,
        ).squeeze(0).detach().cpu()
    except (RuntimeError, ValueError, OSError) as error:
        parser.exit(1, f"Chatterbox synthesis failed: {error}\n")

    if samples.ndim != 1 or not samples.numel() or not torch.isfinite(samples).all():
        parser.exit(1, "Chatterbox did not return valid mono audio.\n")
    # PCM_16 has an asymmetric range. Reject values that would saturate on write.
    if samples.min() < -1 or samples.max() > 32767 / 32768:
        parser.exit(1, "Chatterbox audio exceeds the PCM_16 amplitude range.\n")
    if samples.abs().max() < 1 / 32768:
        parser.exit(1, "Chatterbox returned silent audio.\n")

    try:
        output_dir.mkdir(exist_ok=True)
        if output_dir.resolve() != output_dir:
            parser.exit(1, "The private output directory must be inside this worktree.\n")
        with NamedTemporaryFile(suffix=".wav", dir=output_dir, delete=False) as temp_file:
            temp_path = Path(temp_file.name)
        try:
            soundfile.write(temp_path, samples.numpy(), model.sr, subtype="PCM_16")
            temp_path.replace(output)
        finally:
            temp_path.unlink(missing_ok=True)
    except (OSError, soundfile.SoundFileError) as error:
        parser.exit(1, f"Cannot write the narration WAV: {error}\n")
    print(f"Wrote {output} ({samples.numel() / model.sr:.2f} s, {model.sr} Hz, mono PCM_16)")


if __name__ == "__main__":
    main()
