# Master verification

| Check | Result |
| --- | --- |
| Decoded picture | 1,664 frames with evenly spaced timestamps at 24 fps, 69⅓ seconds, 1080 × 1920 |
| Codec and color | H.264 High Profile, progressive, 8-bit 4:2:0, limited-range BT.709 |
| Audio | AAC-LC stereo, 48 kHz, starts at zero and agrees with picture duration within one AAC frame |
| Integrated level and true peak | −15.0 LUFS, −2.8 dBTP from the final AAC stream |
| Decode and darkness | FFmpeg `-xerror` decoded both streams through the end. No black intervals at the verification threshold. The lamp hold retains visible stone and pottery. |
| Silence | Quiet intervals begin at 32.889 s, during the lamp hold, and 69.050 s, during the final decay |
| Caption format and alignment | 19 ordered, frame-aligned cues, up to two lines. Largest difference from the processed narration's threshold-derived speech boundaries was 59.63 ms. These are acoustic measurements, with selected captions also checked visually at 360 × 640. |
| Cover and assets | Cover JPEG decoded at 1080 × 1920. The four source stems and stereo premaster are 48 kHz PCM and match the 69⅓-second picture. |
| Final MP4 | Fast start, 42,883,650 bytes, SHA-256 `9dd95f15bdb375ea22f5680422a5d5cb966dbeeab84311711c9e77dc298003be` |

## Sampled visual review

Reviewed three decoded samples per shot and sequential frames across seven actions. The 81 unique review frames were extracted at 360 × 640. The timber, lip-to-basin pour, raised palm, sleeve contact, extinguishing lamp, leaf turn and closing gate register in sequence with audio off. The arrest starts at visible contact. The shadow and fading lamp mark an offscreen event whose nature is supplied by narration and captions. The Greek and Syriac headings remain separately readable. [Three frames per shot](Verification-Frames.jpg) · [Action strips](Verification-Actions.jpg)

The nose profile, curls, beard and madder mantle held up against the character sheet in the sampled compositions. Individual painted views vary slightly in beard contrast and tunic detail. The selected samples showed no obvious detached limb or floating hand. The illustration-led performance favors held poses, glances, short local movement and prop action. Playback pacing and creator judgment remain for the complete viewing.

## Sound and remaining review

Full-master offline speech recognition recovered the narration except for cue 07, where both the individual-take check and full-master check returned “birth” for intended “burn” near 00:27. The subtitle carries the screenplay word. The selected audio is preserved as requested. Continuous subjective viewing and listening, phone-speaker intelligibility and the ambiguous word remain for creator review. The voice audition comparison used text fidelity, measured phrasing and waveform evidence.

The native master received a final audio-level adjustment with picture packets copied. The initial and final encoded video streams have identical SHA-256 `65faceb7c9b801fd219090ad4881bc10cfe9118d27f9e3fb148d32eab60621a6`. The creator deferred further artistic changes until playback. Film verification used the production scripts and encoded samples. BibleMap website suites were outside this film assignment.
