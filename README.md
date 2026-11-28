<h1 align="center"><img src="project-page/assets/favicon.svg" width="32" height="32" alt=""> MM-DPE</h1>
<p align="center"><strong>A Multimodal Dynamic Prompt Editor<br>for Audio-Visual Speaker Diarization</strong></p>
<p align="center">Shaoxiang Guo &nbsp;·&nbsp; Zhen Xue &nbsp;·&nbsp; Xue Wen &nbsp;·&nbsp; Susanto Rahardja<br><sub>College of Information Science and Electronic Engineering · Zhejiang University</sub></p>

<div align="center">

[🎬 Project page](project-page/README.md) &nbsp;·&nbsp; [Method](#method) &nbsp;·&nbsp; [📊 Results](#results) &nbsp;·&nbsp; [Qualitative](#qualitative-evaluation) &nbsp;·&nbsp; [Quick start](#quick-start) &nbsp;·&nbsp; [中文](README.zh-CN.md)

</div>

<p align="center">
<a href="project-page/assets/v2/keep-local.gif"><img src="project-page/assets/v2/keep-local.gif" width="258" alt="Keep preserves the overlapping activity of S2 and S3."></a>
<a href="project-page/assets/v2/add-local.gif"><img src="project-page/assets/v2/add-local.gif" width="258" alt="Add recovers a missed utterance from S3."></a>
<a href="project-page/assets/v2/remove-local.gif"><img src="project-page/assets/v2/remove-local.gif" width="258" alt="Remove suppresses the extra S2 activation while retaining S1."></a>
</p>

**Keep · Add · Remove.** In the middle example, the initial diarization misses 1.595 seconds of speech from S3. MM-DPE restores that utterance. Select a GIF for a closer look, or open the [local project page](project-page/README.md) to play the clips with audio.

## Abstract

Audio-visual speaker diarization estimates who spoke when. During overlap, an initial system can identify one voice and miss a second, or continue assigning speech to someone who has stopped. MM-DPE refines this initial diarization using predicted overlap patterns and changes in speaker composition as a continuous structural prompt. The prompt guides the aggregation of speaker-aligned audio, face and lip evidence across neighboring windows. Temporal and inter-speaker attention score Keep, Add and Remove for each candidate. A joint decoder uses these scores to select the refined set of active speakers.

## Method

[![Figure 2. Audio-visual front end, dynamic prompt, two attention axes and joint speaker activity decoding.](assets/method.png)](assets/method.png)

**Figure 2.** Temporal attention follows one candidate across windows. Inter-speaker attention compares candidates at the same instant. Together they allow the editor to retain both speakers during overlap or correct an identity by removing one candidate and adding another. [Architecture and decoding](docs/METHOD.md)

## Results

### AMI and AVA-AVD

| Test set | VAD | Collar | MM-DPE DER |
|:--|:--|--:|--:|
| AMI far-field · Test16 | Reference VAD | 0.25 s | **6.23** |
| AMI far-field · Test16 | Predicted VAD | 0.25 s | **11.14** |
| AVA-AVD · Test54 | Reference VAD | 0.25 s | **15.97** |
| AVA-AVD · Test54 | Predicted VAD | 0.25 s | **30.23** |

AMI uses DOVER-Lap to fuse predictions from four far-field microphones. On AVA-AVD Test54 with reference VAD, MM-DPE lowers DER from 18.05 to 15.97, a reduction of 2.08. [AVA-AVD ablations](docs/EVALUATION.md#ablations)

### MSDWild

| Test set | VAD | Collar | MM-DPE DER |
|:--|:--|--:|--:|
| MSDWild · Few490 | Predicted VAD | 0.25 s | **6.96** |
| MSDWild · Many177 | Predicted VAD | 0.25 s | **19.27** |
| MSDWild · Few490 | Predicted VAD | 0 s | **14.99** |

MSDWild uses automatically detected face tracks. All scores include overlapping speech. [Evaluation protocol](docs/EVALUATION.md) · [Result data](docs/results.json)

<p align="center">
<a href="assets/figure-5.png"><img src="assets/figure-5.png" alt="DER on AVA-AVD and MSDWild under the settings in the manuscript"></a><br>
<sub>Figure 5. DER on AVA-AVD and MSDWild.</sub>
</p>

## Qualitative evaluation

The paper examples show how MM-DPE restores missing or shortened overlap on MSDWild and AMI and adjusts speaker boundaries on AVA-AVD. Figure 6 compares the initial and refined timelines with reference activity.

<p align="center">
<a href="assets/figure-6.png"><img src="assets/figure-6.png" alt="Six examples with initial, refined and reference speaker timelines"></a><br>
<sub>Figure 6. Qualitative examples from MSDWild, AMI and AVA-AVD.</sub>
</p>

## Quick start

From the repository root, launch the project page locally to view the three demonstrations.

```bash
node project-page/preview.mjs 8768
```

The viewer includes wider-context clips, audio and the full-recording timelines.

[Open the local preview](http://127.0.0.1:8768/) · [Project page guide](project-page/README.md)

[Code license](LICENSE) · [Upstream resources](THIRD_PARTY.md)
