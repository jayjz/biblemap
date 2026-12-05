# Local film narration

For a new BibleMap film, invoke `$biblemap-film-production` in a Codex session rooted at the film worktree. Reuse the local Chatterbox environment and record the chosen model revision and take settings in your private production notes. Keep the source-linked transcript and publication review in the film's existing workflow.

## Run a take

The helper uses the English `ResembleAI/chatterbox` model and the Genesis settings of `0.65` exaggeration and `0.3` CFG weight. It defaults to CUDA and loads the model from an existing Hugging Face cache in offline mode. Use the existing Python environment with Chatterbox, CUDA-enabled PyTorch and SoundFile. For an intentional CPU run, pass `--device cpu`. Install or seed the model cache separately if needed. The verified Strawman environment used Python 3.11, Chatterbox TTS 0.1.7, and PyTorch 2.6.0 with CUDA 12.6.

In PowerShell, run from the repository root. Replace the example paths and filenames with your local values.

```powershell
$NarrationPython = 'D:/local/chatterbox/.venv/Scripts/python.exe'
$env:BIBLEMAP_NARRATION_VOICE_DIR = 'D:/private/authorized-voice-references'

# Optional. Point to the directory containing the cached English model files.
# $env:BIBLEMAP_NARRATION_MODEL_DIR = 'D:/local/chatterbox/model-snapshot'

& $NarrationPython .agents/skills/biblemap-film-production/scripts/synthesize.py `
  --text-file 'D:/private/film/scene-01.txt' `
  --reference 'authorized-voice.wav' --output 'scene-01-take-01.wav'
```

Set `HF_HOME` or `HF_HUB_CACHE` before running if the Hugging Face cache lives elsewhere. Use `--help` to see the available take settings. The reference and output arguments are WAV basenames. Choose a reference explicitly from the authorized directory and give each take a distinct output name. The text file should be a short UTF-8 passage for one take.

The helper writes a mono PCM WAV under the worktree's ignored `.narration-local/` directory. Reusing an output name replaces that take after synthesis succeeds. Missing voice, model, dependencies, or CUDA cause a nonzero exit with a diagnostic. Keep references, private transcripts, audition files, weights, caches, and credentials outside the repository or inside `.narration-local/`. Keep credentials in their normal local credential store when available. This workflow requires no Hugging Face token for an existing cache.

## Review a take

Listen against the transcript and check names, places, phrasing, unnatural pauses, and the ending. Check that the WAV decodes and inspect its duration, rate, and channels with `ffprobe` or an audio editor. Use the selected take to time the edit, mix, and captions. For release, record the speaker's usage rights and generator disclosure as applicable, retain the transcript and source references, and complete the human audio review under the [media requirements](../public/media/AGENTS.md).
