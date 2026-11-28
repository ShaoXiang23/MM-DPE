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

AMI uses far-field predictions fused across four microphones with DOVER-Lap. MSDWild uses automatically detected face tracks. All DER scores include overlapping speech.

<p align="center">
<a href="assets/figure-5.png"><img src="assets/figure-5.png" alt="DER on AVA-AVD and MSDWild"></a><br>
<sub>Figure 5. DER on AVA-AVD and MSDWild.</sub>
</p>

[Feature and component ablations](docs/EVALUATION.md#ablations)

## Qualitative evaluation

In the qualitative analysis, MM-DPE restores missed or shortened overlap in MSDWild and AMI. It also adjusts speaker boundaries in AVA-AVD, including cases where both speakers’ boundaries need to move to recover a short overlap. The examples show how edits respond when the active speakers change, including changes that preserve the speaker count.

<p align="center">
<a href="assets/figure-6.png"><img src="assets/figure-6.png" alt="Initial, refined and reference speaker timelines for six clips from MSDWild, AMI and AVA-AVD"></a><br>
<sub>Figure 6. Speaker timelines before and after editing, alongside reference activity.</sub>
</p>

The three existing MSDWild examples illustrate **Keep, Add and Remove**. Select a thumbnail to inspect the speaker timelines. The [project page](project-page/README.md) includes clips with audio and the full recordings.

<p align="center">
<a href="project-page/assets/v2/keep-local.jpg"><img src="project-page/assets/v2/keep-local.jpg" width="258" alt="Keep preserves detected overlap."></a>
<a href="project-page/assets/v2/add-local.jpg"><img src="project-page/assets/v2/add-local.jpg" width="258" alt="Add restores missed speech."></a>
<a href="project-page/assets/v2/remove-local.jpg"><img src="project-page/assets/v2/remove-local.jpg" width="258" alt="Remove corrects a false speaker assignment."></a>
</p>
