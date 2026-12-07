# Romanus of Antioch · The Unlit Fire

A standalone BibleMap film for creator review. The final edit runs 69⅓ seconds at native 1080 × 1920 and constant 24 fps.

| Deliverable | Path in this folder |
| --- | --- |
| MP4 with burned-in mobile captions | `Romanus-of-Antioch.mp4` |
| Sidecar captions and TikTok post copy | `Romanus-of-Antioch.srt`, `TikTok-Caption.txt` |
| Cover and character art | `Romanus-of-Antioch-Cover.jpg`, `Character-Reference.jpg` |
| Editable production | `source/`, `media/`, `Romanus-of-Antioch-Source.zip` |
| Independent WAV stems | `stems/narration.wav`, `stems/ambience.wav`, `stems/foley.wav`, `stems/music.wav`, premaster `stems/mix.wav` |
| Story and evidence | `SCREENPLAY.md`, `Narration.md`, `SHOT-MANIFEST.md`, `SOURCE-LEDGER.md` |
| Production checks and progress | `Verification.md`, `Verification.json`, `STATUS.md` |

## Render the locked cut

From the project directory, use an existing Windows Python environment with Pillow and NumPy, FFmpeg with libx264, and the Windows fonts Georgia and Segoe UI. The local source archive includes the exact performed phrases and editable plate originals. With those supplied voice takes, the render has no network or model dependency.

```powershell
$genesisPython = 'C:/Dev/genesis/shared/narration/.venv/Scripts/python.exe'
& $genesisPython -B source/render.py --audio-only
& $genesisPython -B source/render.py
& $genesisPython -B source/verify.py
```

After a picture correction, `source/render.py --shots 05-offering` replaces only the named shot and remuxes from the existing image segments. `--resume` reuses completed segments from an interrupted render. `--mux-only` copies the native video packets while finishing the audio. To reproduce the plate derivatives from the archived PNGs, run `source/prepare_plates.py`. Keep the narration takes used by the lock when editing picture. `source/voice.py` and `source/lock_audio.py` are available for an explicitly new recorded performance.

This is the actual Second Gate render path adapted from `C:/Dev/biblemap-peter-film/artifacts/peter-second-gate/source/`. It retains Pillow crop, practical animation, grade and title functions, NumPy sound assembly and raw RGB to a color-tagged FFmpeg H.264 encode. The RGB compositing canvas is native. Some individual backgrounds are sampled from smaller painted panels. Each shot is encoded independently to allow targeted replacements at the same delivery size.

Generated master media, private voice takes, intermediate review material and WAV stems remain local. The compact painted inputs, scripts and review record are tracked. The content and media ledger records the use of interpretive paintings and synthetic narration.
