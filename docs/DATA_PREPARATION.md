# Dataset preparation

[Back to README](../README.md) · [Tensor schema](INPUT_SCHEMA.md)

This guide records the **MSDWild feature-package preparation contract** used by the included CLI. **Steps 1–5 require separately held data, frozen frontend code, and weights.** The repository provides the manifest checker, feature-package validator, Editor forward, and decoder. The separate AVD/AMI preparation notes below describe the historical systems behind the expanded result table; they are not additional CLI presets.

![Data preparation stages](../assets/data-pipeline.svg)

## 1. Obtain data and freeze the recording lists

Acquire MSDWild from its [official repository](https://github.com/X-LANCE/MSDWILD), under its owners' terms. Keep audio, video, boxes/tracks, and reference annotations outside the code checkout. Do not commit media, reference RTTM, feature shards, or checkpoint files.

Our frozen experiment internally divides the original `few.train` into **2,398 Train / 78 Dev** recordings. Final evaluation uses **490 Few / 177 Many** recordings. Preserve the original split manifest for exact historical replay; a fresh random 2,398/78 split is not equivalent. This code-only repository does not redistribute recording-level dataset manifests or labels.

Prepare a local layout such as:

```text
/local/msdwild/
  media/audio/<recording>.wav
  media/video/<recording>.mp4
  geometry/official_boxes/<recording>.csv
  geometry/automatic_tracks/<recording>.json
  manifests/recordings.json
  features/audio/<recording>/
  features/visual/<condition>/<recording>/
  editor/<scheme>/<recording>.npz
  editor/<scheme>/<recording>.json
  references/                         # scoring process only
```

Copy [recordings.template.json](../examples/recordings.template.json) to a local directory and replace its paths. Relative paths are resolved against the manifest's directory, not the shell working directory.

```bash
mm-dpe prepare-manifest --input /local/msdwild/manifests/recordings.json \
  --output outputs/checked_manifest.json --inspect-media
```

This checks distinct recording IDs, explicit split/visual condition, file existence, and 16 kHz mono audio when `--inspect-media` is used. It records media metadata; it does not validate crop semantics, A/V synchronization, or the official split against hidden information.

## 2. Audio, timestamps, and windows

Preserve the original synchronized audio if it is already suitable. For a new custom video, an explicit audio conversion is:

```bash
ffmpeg -i /local/input.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le /local/input_16k.wav
```

Record any timestamp offset and resampling decision. Conversion alone does not prove A/V synchronization. Do not force an arbitrary frame rate then reuse old frame-indexed boxes. The frozen visual timeline is **25 fps**. Inspect source timestamps and preserve/remap annotations consistently when preparing a different source.

The frozen MSDWild window has **30,720 audio samples = 1.92 s**, a **7,680-sample = 0.48 s** hop, **16 temporal slots**, and **48 continuous Lip frames** at 25 fps. A slot is 1,920 samples = 120 ms. Clip the physical tail of the last window; never stretch a short tail to 1.92 s. Store starts and owned intervals in integer audio samples.

Keep full-recording support. The frozen MSDWild inference does not use reference VAD to crop inputs. Missing video must remain missing through its masks rather than dropping the corresponding audio.

## 3. Select one visual condition

| Condition | Geometry source | Must not be inferred from this condition |
|---|---|---|
| Official boxes/tracks (`GT_*`) | Provided person boxes and track continuity | GT speech, true speaker count, or true audio-to-face binding |
| Automatic tracks (`Auto_*`) | S3FD detection → IoU tracking → ArcFace track aggregation | Permission to substitute official test boxes |

Official person numbers are anonymized before model use. Merely discarding their numeric IDs does not make official-box evaluation fully automatic. ArcFace track aggregation and the MM Face Encoder have different roles and weights.

For the frozen MSDWild aligned visual route, the recorded processing uses `2d106det` landmarks, a fixed five-point alignment convention, five-frame median smoothing for the mouth center, and a fixed **96×96 mouth ROI**. The Lip encoder takes its **88×88 center crop** internally. Face representative frames are at positions **6, 18, 30, 42** within a 48-frame window. Lip evidence is continuous, not four repeated Face samples. Preserve the matching mean-face template, interpolation, crop color convention, boundary handling, and checkpoint hashes from the original frontend manifest.

The historical implementation contains older geometry backends. Their presence does not make them interchangeable with the adopted 106-landmark route. Do not introduce a new detector/alignment model and call the result a replay of the frozen scores.

Save missing/invalid geometry as validity masks. Do not fill an absent person with a different person's pixels, a reference label, or a Primary's augmentation/filler clip.

## 4. Frozen feature extraction

Run the separate matching encoders in evaluation mode and preserve their state:

| Representation | Shape / role |
|---|---|
| OE2 temporal audio | 16 × 256 per window |
| Primary / secondary audio identity | 256-dimensional vectors |
| OE2 count evidence | 16 × 4, counts 0/1/2/3 |
| Composition affinity | 16 × 16 |
| Face | 512-dimensional appearance representation |
| Lip CNN | Frame-level 512-dimensional representation |
| Lip TCN | 768-dimensional segment representation |

Keep independent acoustic evidence distinct from the continuous Primary posterior. Do not overwrite fields merely because both describe speaker count. The adopted MSDWild route has historical field semantics that must be preserved when exporting a package; later MISP experiments are not a drop-in replacement.

Store hashes of the media, geometry, encoder checkpoints, frontend source, and window geometry. Cache raw per-track representations before candidate binding if future Primary substitution is intended. An old compact cache already bound to an old candidate set cannot be repaired by changing only its `draft` tensor.

## 5. Primary, registration, and candidate-bound evidence

The full Primary is a bundle: SpeakingFace + MMRelation + spectral clustering/registration + ActivityPrimary + the frozen Coarse prompt component. Loading Activity alone is insufficient.

Build anonymous candidates from **predicted** relations and activity. Do not read reference speaker count or GT voice/face correspondence. Registration supports up to 16 time/quality-stratified references and excludes references overlapping the query interval. Preserve each reference's modality-specific timestamp and missingness.

The frozen SC search can produce up to 12 recording-level candidates; the adopted MSDWild decoder allows up to three active candidates at one instant. GT Many uses the adopted all-predicted-speech bank; Auto Many uses its recorded recurrent speaking-face/secondary-audio candidate rules. Do not substitute the Few candidate constructor for a Many result.

Create local 109-dimensional evidence, seven-slot 127-dimensional context, prompt tensors, Primary activity probabilities, and Primary count posteriors with the matching builder. Refresh all draft-dependent evidence when the Primary changes, while preserving the explicitly frozen registered identity evidence. The six normalization buffers come from the frozen checkpoint; never recompute them from Dev/Test inputs.

Export one recording at a time using the exact [input schema](INPUT_SCHEMA.md). Expanded packages are a transparent interoperability format, not the storage-efficient original compact cache. Large recordings should be exported/processed individually; the current loader materializes one recording in RAM.

## 6. Validate, infer, and score separately

```bash
mm-dpe validate-inputs --features /local/editor/clip.npz --metadata /local/editor/clip.json
mm-dpe infer --features /local/editor/clip.npz --metadata /local/editor/clip.json \
  --scheme configs/Auto_Few490.json --checkpoint-root /local/model_bundle \
  --output outputs/clip.rttm --device cuda:0
```

The package contains no `truth`, `fraction`, `reference_cost`, `reliable`, label RTTM, or GT speaker mapping fields. Unknown fields are rejected. Commit all predictions and their hashes before an independent scoring process reads references. See [EVALUATION.md](EVALUATION.md).

## AVD and AMI: preparation behind the reported results

### AVA-AVD

1. Preserve the archived Train243 / Val54 / Test54 recording lists and synchronized media. Recreating a random split does not reproduce the frozen experiment.
2. Retain the declared audible-face association assistance. The Ref-VAD experiment also uses the original LAB temporal speech support. The system-VAD result replaces temporal speech support only; it does not establish an annotation-free visual pipeline.
3. Reuse the matched frozen OE2 audio, Face IR_50, Lip LRW and Lip TCN representations. Preserve continuous Lip timing, observation quality, missingness, and the original candidate-binding rules.
4. Run the matched multimodal relationship Primary with its actual audio fallback and AHC (average linkage, threshold 0.5). Candidate identities are predicted; reference identities are not inserted into the candidate bank.
5. Build the three-window, speaker-aligned evidence and structural prompt with the archived builder. Use the original single Editor and joint MAP inference, with the explicit count log-prior zeroed. The MSDWild physical-view decoder is not a drop-in replacement.
6. Commit all hypotheses, then score independently under 0.25 s collar, overlap included, and full-audio UEM. Some historical AVD input caches were absent at the last freeze audit; recovering them is required for raw-media replay.

### AMI SDM / Array01

1. Preserve Train134 / Dev18 / Test16 and the selected Array01 waveform provenance. The frozen system-VAD replay verified the selected output of the original joint-channel WPE frontend; it is not a four-output inference ensemble.
2. Use the original RetinaFace + DeepSORT tracks and the matched Closeup for Face/Lip. Face is sampled sparsely; Lip retains continuous timing. This route uses no FAN.
3. Preserve the declared annotation-assisted visual association, including verified meeting/seat mappings and visual validity/veto masks. Missing, unreliable, or switched-seat intervals remain masked; audio and the meeting timeline are retained.
4. Apply the matched multimodal Primary and actual audio fallback. Keep SC top20, the 2–4 eigengap search, fixed spectral seed, and the selected reliable-anchor expansion rule. These constraints do not mean the system is given a fixed four-speaker answer.
5. Build fresh candidate-bound evidence for that Primary. Use the final unified Editor and the four fixed count-calibration scalars in [EVALUATION.md](EVALUATION.md); calibration changes the decoder prior while the neural count input remains the original prediction.
6. Keep Ref-VAD and predicted-temporal-VAD inputs separate. The latter uses the frozen temporal VAD and preserves the existing visual association and veto masks. Score saved predictions independently with the same 0.25 s, overlap, full-audio protocol.

Both routes need their original external frontend and evidence builders. The stable package's pinned dependencies cover its released inference code, not every historical dataset-preparation dependency. [INSTALL.md](INSTALL.md) and [RELEASE_SCOPE.md](RELEASE_SCOPE.md) define that boundary.

## MISP is a separate adapter

The official MISP baseline uses its own WPE/FBANK/i-vector pipeline, official grayscale 96-pixel expanded Lip crops, Train filler pool, six-channel AVSD and fusion. Native small mouth crops cannot reconstruct the surrounding pixels required by that official crop. Do not treat the MSDWild preprocessing above as the official MISP input recipe.

The current MISP integration preserves the official Primary's 100 Hz activity grid, absolute sample offsets and up to six candidates. It is outside the stable capacity-three CLI in this release. Its **13.358542633349108%** is an official-Primary reproduction result under ref-VAD, zero collar, overlap and full reference; it is not comparable to MSDWild's 0.25 s protocol and is not a DPE improvement.

