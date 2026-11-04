# Paired evaluation: MM Primary to MM-DPE

[Back to README](../README.md) · [Full-precision results](results.json) · [Source hashes](results_provenance.json)

## Scope and scoring

This page compares only each frozen MM Primary with its matched MM-DPE refinement. It adds no external-method ranking. Scores show 100 times the error-rate fraction. Each DER decrease is the MM Primary score minus the MM-DPE score, calculated before rounding. All rows use a 0.25-second collar, overlap included, and full-audio UEM. Overall DER is aggregated by reference speaker time, not averaged over recording-level DERs.

AVD/AMI retain the original scorelib-based 10 ms evaluation implementation. MSDWild uses NIST md-eval-22 through its preserved scorelib wrapper. Sharing collar and overlap settings does not imply identical input assistance, candidate construction, or scoring implementation across datasets. Interpret improvements within each paired row.

The metrics were read from existing frozen results; this documentation update ran no model, training job, or dataset scoring. The AVD/AMI dedicated runners are not included as CLI presets. The shipped neural inference presets are the four MSDWild configurations.

## Test-set pairs

| Dataset / condition | System | DER ↓ | ES | MS | FA |
|:--|:--|--:|--:|--:|--:|
| AVD Test54 / Ref-VAD | MM Primary | 19.4575 | 16.5363 | 2.9207 | 0.0005 |
|  | MM-DPE | 16.9793 | 14.2236 | 2.6160 | 0.1397 |
| AMI Test16 / Ref-VAD | MM Primary | 14.2527 | 4.7072 | 9.5455 | 0.0000 |
|  | MM-DPE | 9.9936 | 4.7762 | 4.3457 | 0.8717 |
| AVD Test54 / system VAD | MM Primary | 34.3591 | 13.4150 | 18.0088 | 2.9354 |
|  | MM-DPE | 32.6732 | 11.7200 | 17.7939 | 3.1593 |
| AMI Test16 / system VAD | MM Primary | 19.6330 | 4.9381 | 13.2073 | 1.4876 |
|  | MM-DPE | 15.8012 | 5.1614 | 8.2462 | 2.3937 |
| MSDWild Few490 / official boxes | MM Primary | 10.9180 | 3.7914 | 4.7187 | 2.4079 |
|  | MM-DPE | 7.4250 | 2.0669 | 3.8729 | 1.4851 |
| MSDWild Few490 / automatic boxes | MM Primary | 11.4199 | 4.2572 | 4.8116 | 2.3511 |
|  | MM-DPE | 8.8221 | 2.8396 | 4.2259 | 1.7566 |
| MSDWild Many177 / official boxes | MM Primary | 25.3845 | 6.3266 | 11.8414 | 7.2164 |
|  | MM-DPE | 19.4230 | 6.0165 | 10.3539 | 3.0526 |
| MSDWild Many177 / automatic boxes | MM Primary | 28.1772 | 7.2573 | 12.5184 | 8.4015 |
|  | MM-DPE | 21.9159 | 7.4786 | 10.2995 | 4.1379 |

AMI Primary FA is 0.000012696196439614097 under Ref-VAD; the four-decimal table rounds it to 0.0000. The original manuscript figure uses a '<0.0001' label. Small display-rounding differences do not change the full-precision values in results.json.

## Development and validation splits

AMI Dev18 contains 18 meetings. AVA-AVD Val54 contains 54 recordings. These archived pairs use the same score convention as the test table. Each reduction is computed before rounding.

| Development split | Condition | MM Primary | MM-DPE | DER reduction |
|:--|:--|--:|--:|--:|
| AMI SDM · Dev18 | Reference VAD | 9.6198 | 5.0175 | **4.6023** |
| AMI SDM · Dev18 | Predicted VAD | 14.9523 | 10.7016 | **4.2508** |
| AVA-AVD · Val54 | Reference VAD | 21.3706 | 18.9965 | **2.3742** |
| AVA-AVD · Val54 | Predicted VAD | 42.1387 | 40.5082 | **1.6305** |

[Full-precision development pairs and source hashes](results_provenance.json)

## Error decomposition

[![With reference VAD, AMI and AVA-AVD error decomposition](../assets/results-ref-vad.png)](../assets/results-ref-vad.pdf)

[![Without reference VAD, AMI, AVA-AVD and MSDWild Few error decomposition](../assets/results-system-vad.png)](../assets/results-system-vad.pdf)

The brackets give the absolute DER decrease for each pair. For example, the AVA-AVD reference-VAD pair reads 19.46 → 16.98, **DER ↓ 2.48**. Bar segments show missed speech, speaker confusion and false alarm. The PDFs use the authors' existing figure layout and archived aggregates. Select a preview to open its vector PDF. The MSDWild Many177 pairs appear in the table above. [Figure provenance](figure_provenance.json)

## AVA-AVD: original frozen route

- Train243 / Val54 / Test54. The Ref-VAD result retains LAB temporal speech support and the original annotation-assisted audible-face association.
- The system-VAD row replaces temporal support while retaining the declared visual assistance. It must not be called an entirely annotation-free deployment.
- The multimodal relationship Primary uses its actual audio fallback and AHC average linkage at threshold 0.5; the candidates are predicted.
- The original single Editor uses joint MAP decoding with an explicit count log-prior of zero. Predicted count features still enter the network. AMI's later calibration and risk decision were not retrospectively applied to this result.
- The Ref-VAD pair is 19.457534419012237 → 16.979313088342803. Its main improvement is lower speaker confusion; false alarm increases slightly. It is not an across-the-board reduction in every component.

Primary SHA256: `b6735c8e33af69af096b2d2cb303b47d67e2a80b0c7a44fd1098cc8f51517936`.
Ref-VAD Editor SHA256: `290f6e14c2caa963bb3a3b793bb629a83e9b5bce0bf158b401e6f20ad28256fa`.
The system-VAD row is preserved from its own archived evaluation record, not regenerated with the MSDWild CLI.

## AMI SDM: final unified Editor

- Train134 / Dev18 / Test16, selected Array01 audio. This is the 9.993595192102763 single unified Editor, not the historical 9.9373 auxiliary-readout system.
- Both temporal-VAD conditions retain annotation-assisted visual association and the original visual validity/veto masks. Dev/Test annotations participated in that declared upstream association, separately from weight training and checkpoint selection.
- The Primary is the selected reliable-anchor SC route, with a 2–4 eigengap search and the matching audio fallback; it is not the older Primary checkpoint.
- Four Train-fitted, fixed count-calibration values are part of the system: inverse temperature 0.19249656052661634 and count biases [0.0, 0.0, 0.09856913158812561, -0.7269395094949453] for counts 0–3. These are additional probability-calibration parameters, even though the neural Editor architecture is unchanged.
- Joint inference minimizes unit-DER posterior risk with the original legal-set and nonempty-draft constraints. A fixed maximum of three simultaneously active speakers is distinct from recording-level candidate count.
- The system-VAD replay used frozen pyannote segmentation-3.0 temporal VAD and the same selected waveform and models. Replacing temporal VAD did not remove visual annotation assistance.
- Relative to the paired Primary, AMI's DER improvement is mainly lower missed speech. Speaker confusion and false alarm increase in both displayed VAD conditions.

Primary SHA256: `677268ddf2b3e5426cf45befb5ef18ccf470554cf0ba405f55e05f744312f734`.
Editor SHA256: `2055f8c9554e3df7fccf091cb7005159e17e0379968eb5cdd32a25a3cfca2e3c`.

## MSDWild: four matched configurations

Few490 and Many177 are separate evaluation sets. Each of the four reported rows has its own matched Primary bundle, Editor and candidate rule; these are not four evaluations of one universal checkpoint. The source figures' 'GT bbox' means official visual geometry, not GT speech, true speaker count, or an audio-to-face identity oracle.

Both visual conditions use predicted speech support and no reference VAD. Automatic geometry uses the preserved S3FD / IoU / ArcFace route. GT Many uses its adopted all-predicted-speech bank; Auto Many retains its recurrent speaking-face/secondary-audio candidate rule. [Checkpoint pairing](CHECKPOINTS.md) records the full bundles.

Many adaptation used 72 training and 24 development synthetic stress recordings assembled from complete audio/visual blocks within their respective development splits, with 5–10 source identities and isolated block context. These are concatenated blocks, not mixed audio or a natural Many training distribution. The training implementation and manifests are not distributed here.

## Selection history and interpretation

The final fixed evaluations used Train/Dev or Val selection, committed hypotheses, and scored in a separate reference-reading stage. Earlier aggregate test scores had already been seen during research and informed later research directions. The overall history is therefore not a globally blind, single-exposure test. For MSDWild GT Many, the final Dev acceptance tolerance was revised after viewing Dev and before its final test prediction.

No cross-seed significance claim or end-to-end reproduction claim follows from these tables. The component compatibility checks in VALIDATION.json are narrower: synthetic forward/decoder equivalence and CLI/API checks. The original data, hypotheses and protected research records have not been modified by this documentation update.

## Independent scoring

For the released MSDWild feature-package inference, reference RTTM, true count and reference speech activity are not inputs. Save every hypothesis and its coverage/hash receipt before running the licensed scorer against separately held references. AVD/AMI's historical upstream assistance must be preserved and disclosed when replaying those routes. Do not substitute a different protocol or select a checkpoint using test DER and then label the result as the same frozen pair.
