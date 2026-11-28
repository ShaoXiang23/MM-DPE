<h1 align="center"><img src="project-page/assets/favicon.svg" width="32" height="32" alt=""> MM-DPE</h1>
<p align="center"><strong>A Multimodal Dynamic Prompt Editor<br>for Audio-Visual Speaker Diarization</strong></p>
<p align="center">Shaoxiang Guo &nbsp;·&nbsp; Zhen Xue &nbsp;·&nbsp; Xue Wen &nbsp;·&nbsp; Susanto Rahardja<br><sub>College of Information Science and Electronic Engineering · Zhejiang University</sub></p>

<div align="center">

[📊 Quantitative evaluation](#quantitative-evaluation) &nbsp;·&nbsp; [🎬 Qualitative evaluation](#qualitative-evaluation) &nbsp;·&nbsp; [中文](README.zh-CN.md)

</div>

MM-DPE uses changes in speech overlap and speaker composition to guide edits to an initial audio-visual diarization. The editor combines audio, face and lip evidence to keep valid activity, recover missed speech and remove false assignments.

## Quantitative evaluation

| Benchmark | Collar | Reference VAD | Predicted VAD |
|:--|--:|--:|--:|
| AMI far-field · Test16 | 0.25 s | 6.23 | 11.14 |
| AVA-AVD · Test54 | 0.25 s | 15.97 | 30.23 |
| MSDWild · Few490 | 0.25 s | — | 6.96 |
| MSDWild · Many177 | 0.25 s | — | 19.27 |
| MSDWild · Few490 | 0 s | — | 14.99 |
| MISP 2022 · Dev10 | 0 s | 7.05 | — |

AMI uses far-field predictions fused across four microphones with DOVER-Lap. MSDWild uses automatically detected face tracks. MISP 2022 follows the official reference-VAD protocol on Dev10. All scores include overlapping speech.

<p align="center">
<a href="assets/results-ref-vad.pdf"><img src="assets/results-ref-vad.png" width="385" alt="DER with reference VAD"></a>
<a href="assets/results-system-vad.pdf"><img src="assets/results-system-vad.png" width="385" alt="DER with predicted VAD"></a>
</p>

[Feature and component ablations](docs/EVALUATION.md#ablations) · [Reference VAD figure (PDF)](assets/results-ref-vad.pdf) · [Predicted VAD figure (PDF)](assets/results-system-vad.pdf)

## Qualitative evaluation

In the qualitative analysis, MM-DPE restores missed or shortened overlap in MSDWild and AMI. It also adjusts speaker boundaries in AVA-AVD, including cases where both speakers’ boundaries need to move to recover a short overlap. The examples show how edits respond when the active speakers change, including changes that preserve the speaker count.

The three existing MSDWild examples illustrate **Keep, Add and Remove**. Select a thumbnail to inspect the speaker timelines. The [project page](project-page/README.md) includes clips with audio and the full recordings.

<p align="center">
<a href="project-page/assets/v2/keep-local.jpg"><img src="project-page/assets/v2/keep-local.jpg" width="258" alt="Keep preserves detected overlap."></a>
<a href="project-page/assets/v2/add-local.jpg"><img src="project-page/assets/v2/add-local.jpg" width="258" alt="Add restores missed speech."></a>
<a href="project-page/assets/v2/remove-local.jpg"><img src="project-page/assets/v2/remove-local.jpg" width="258" alt="Remove corrects a false speaker assignment."></a>
</p>
