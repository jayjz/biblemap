# Local film narration

Invoke `$biblemap-film-production` from a BibleMap film worktree. For synthesized narration, use the existing local Genesis Chatterbox environment and a creator-owned reference from the canonical library. The creator must explicitly authorize any alternative. If local resources are unavailable, diagnose the problem before proceeding with synthesis. System voices, cloud TTS, and unrelated voices require the same explicit authorization.

## Select a voice

| Reference | Initial candidate |
| --- | --- |
| `natural.wav` | Conversational, grounded, intimate historical accounts |
| `philosopher.wav` | Reflective, theological, and existential passages |
| `storyteller.wav` | Dramatic biblical narratives, suspense, and supernatural encounters |

These are creative hypotheses. Compare takes on the same representative lines and listen for text fidelity, pronunciation, cadence, emotional fit, consistency, and artifacts. Prefer one reference throughout the film. Switch only when a comparison demonstrates an improvement and the vocal transition works in the cut.

## Set up and render

On Strawman, dot-source the existing private setup from PowerShell:

```powershell
. (Join-Path $env:LOCALAPPDATA 'BibleMap/narration.ps1')
```

For another host, set `$NarrationPython` to the existing Genesis narration environment's Python executable and `BIBLEMAP_NARRATION_VOICE_DIR` to its absolute approved `reference` directory. The Windows interpreter is `.venv/Scripts/python.exe` relative to the Genesis narration directory. Optionally set `BIBLEMAP_NARRATION_MODEL_DIR` to a trusted local English checkpoint directory, or use `HF_HOME` or `HF_HUB_CACHE` to select the existing Hugging Face cache. Keep machine-specific paths in the private setup file or shell environment.

```powershell
& $NarrationPython .agents/skills/biblemap-film-production/scripts/synthesize.py `
  --text-file '.narration-local/scene-01.txt' `
  --reference 'natural.wav' --output 'scene-01-take-01.wav' --seed 9261
```

The helper sets `HF_HUB_OFFLINE=1` before loading `ResembleAI/chatterbox`. That setting limits Hugging Face Hub access to the local cache. Use a separate process-level network control if comprehensive isolation is required. Reuse the existing interpreter and cached model. The verified setup used Chatterbox TTS 0.1.7, PyTorch and torchaudio 2.6.0 with CUDA 12.6, and snapshot `5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18`.

Genesis starts at `--exaggeration 0.65 --cfg-weight 0.30`. Hold the phrase and seed steady when comparing voices, then compare settings and seeds on representative cues for the selected reference. The helper accepts exaggeration from 0 through 1 and CFG above 0 through 1. CUDA is the default. Use `--device cpu` explicitly for a CPU audition. Record the source cue and text revision, reference basename, model snapshot, package versions, device, seed, settings, selected filename, and measured cue times in private take notes.

The helper writes mono PCM WAVs in the worktree's ignored `.narration-local/` directory. Invalid or out-of-range samples fail before PCM encoding. A successful take atomically replaces an existing output of the same name. Keep private transcripts, references, auditions, weights, caches, and credentials outside the checkout or in `.narration-local/`.

## Build the cut from the vocal performance

Generate emotionally coherent phrases or scenes. Retain useful breaths, cadence, and silence. Select the actual takes, then lay them out at their natural pace and measure the cue starts, ends, and intentional gaps. Use that audio timeline for shot timing. Check captions against the words and timing in the selected takes and verify them in the encoded cut. Keep narration, music, ambience, and Foley as separate stems. Mix at 48 kHz and start around −14 to −16 LUFS integrated with true peaks at or below −1 dBTP. Check intelligibility on mobile speakers and adjust for the story and destination.

**Prior production practice.** Oklo's original cue generator defaulted to `philosopher.wav` at 0.64 / 0.34, with selected cue files laid into a measured timeline. Its later edit explored different performances against an already locked picture. Chernobyl: The First Night documented per-cue `philosopher.wav` at original speed, using 0.40 / 0.54 for variants 2–4 and 0.34 / 0.55 for variant 5. It trimmed quiet edges, level-matched selected cues, and ducked Foley and score under speech. Romanus generated separate lines with seeded performance presets and measured caption timing from the reads. Its records specify a supplied reference, and the preset name “storyteller” identifies a performance setting. Carry forward cue-level auditioning, measured timing, independent stems, and verification against the encoded master.

For release, carry the transcript, translation, passage references, voice rights, generator disclosure, and human audio review into the existing [media requirements](../public/media/AGENTS.md).
