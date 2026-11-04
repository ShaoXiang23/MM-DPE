<h1 align="center"><img src="project-page/assets/favicon.svg" width="32" height="32" alt=""> MM-DPE</h1>
<p align="center"><strong>A Multimodal Dynamic Prompt Editor<br>for Audio-Visual Speaker Diarization</strong></p>
<p align="center">Shaoxiang Guo &nbsp;·&nbsp; Susanto Rahardja<br><sub>College of Information Science and Electronic Engineering · Zhejiang University</sub></p>

<div align="center">

[🎬 Project page](project-page/README.md) &nbsp;·&nbsp; [Method](#method) &nbsp;·&nbsp; [📊 Results](#results) &nbsp;·&nbsp; [Quick start](#quick-start) &nbsp;·&nbsp; [中文](README.zh-CN.md)

</div>

<p align="center">
<a href="project-page/assets/v2/keep-local.jpg"><img src="project-page/assets/v2/keep-local.jpg" width="258" alt="Keep preserves the overlapping activity of S2 and S3."></a>
<a href="project-page/assets/v2/add-local.jpg"><img src="project-page/assets/v2/add-local.jpg" width="258" alt="Add recovers a missed utterance from S3."></a>
<a href="project-page/assets/v2/remove-local.jpg"><img src="project-page/assets/v2/remove-local.jpg" width="258" alt="Remove suppresses the extra S2 activation while retaining S1."></a>
</p>

**Keep · Add · Remove.** In the middle example, the initial diarization misses 1.595 seconds of speech from S3. MM-DPE restores that utterance. Select a still for a closer look, or open the [local project page](project-page/README.md) to play the clips with audio.

## Abstract

Audio-visual speaker diarization estimates who spoke when. During overlap, an initial system can identify one voice and miss a second, or continue assigning speech to someone who has stopped. MM-DPE refines this initial diarization using predicted overlap patterns and changes in speaker composition as a continuous structural prompt. The prompt guides the aggregation of speaker-aligned audio, face and lip evidence across neighboring windows. Temporal and inter-speaker attention score Keep, Add and Remove for each candidate. A joint decoder uses these scores to select the refined set of active speakers.

## Method

[![Figure 2. Audio-visual front end, dynamic prompt, two attention axes and joint speaker activity decoding.](assets/method.png)](assets/method.png)

**Figure 2.** Temporal attention follows one candidate across windows. Inter-speaker attention compares candidates at the same instant. Together they allow the editor to retain both speakers during overlap or correct an identity by removing one candidate and adding another. [Architecture and decoding](docs/METHOD.md)

## Results

Each row pairs our initial **MM Primary** with its **MM-DPE** refinement. The last column subtracts the edited DER from the initial DER. For example, the AVA-AVD reference-VAD pair gives **19.46 − 16.98 = 2.48** when displayed to two decimals. The table uses the full-precision scores before rounding.

### AMI and AVA-AVD

| Test set | Condition | MM Primary | MM-DPE | DER reduction |
|:--|:--|--:|--:|--:|
| AMI SDM · Test16 | Reference VAD | 14.2527 | 9.9936 | **4.2591** |
| AMI SDM · Test16 | Predicted VAD | 19.6330 | 15.8012 | **3.8317** |
| AVA-AVD · Test54 | Reference VAD | 19.4575 | 16.9793 | **2.4782** |
| AVA-AVD · Test54 | Predicted VAD | 34.3591 | 32.6732 | **1.6860** |

With reference VAD, missed speech on AMI falls from **9.55** to **4.35**. On AVA-AVD, speaker confusion falls from **16.54** to **14.22**. [Development and validation results](docs/EVALUATION.md#development-and-validation-splits)

### MSDWild

| Test set | Condition | MM Primary | MM-DPE | DER reduction |
|:--|:--|--:|--:|--:|
| MSDWild · Few490 | Official tracks | 10.9180 | 7.4250 | **3.4930** |
| MSDWild · Few490 | Automatic tracks | 11.4199 | 8.8221 | **2.5979** |
| MSDWild · Many177 | Official tracks | 25.3845 | 19.4230 | **5.9614** |
| MSDWild · Many177 | Automatic tracks | 28.1772 | 21.9159 | **6.2613** |

All rows use a 0.25 s collar, include overlapping speech and score the full audio. AVD and AMI retain annotation-assisted visual association in both VAD conditions. MSDWild uses predicted speech support with either official or automatic tracks. The Many177 pairs extend the Few490 cases shown in the second figure. [Protocol and component errors](docs/EVALUATION.md) · [Full precision](docs/results.json)

<p align="center">
<a href="assets/results-ref-vad.pdf"><img src="assets/results-ref-vad.png" width="385" alt="With reference VAD"></a>
<a href="assets/results-system-vad.pdf"><img src="assets/results-system-vad.png" width="385" alt="Without reference VAD"></a>
</p>

[With reference VAD · PDF](assets/results-ref-vad.pdf) &nbsp;·&nbsp; [Without reference VAD · PDF](assets/results-system-vad.pdf)

## Quick start

Clone the private repository and run the project page locally to explore the three selected recordings and their timelines.

```bash
git clone https://github.com/ShaoXiang23/MM-DPE.git
cd MM-DPE
node project-page/preview.mjs 8768
```

Open `http://127.0.0.1:8768/`. To try the synthetic timeline, activate a Python 3.10–3.12 environment and run:

```bash
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
mm-dpe demo --output outputs/demo
```

Open `outputs/demo/index.html` to play or seek through the edits and inspect the two RTTMs. [Demo guide](docs/DEMO.md)

### Neural inference

The four included presets take **prepared MSDWild candidate features** and a matching checkpoint. Follow the [installation guide](docs/INSTALL.md) for PyTorch and the [input schema](docs/INPUT_SCHEMA.md) for the NPZ and metadata.

```bash
mm-dpe validate-inputs --features /local/features/recording.npz \
  --metadata /local/features/recording.json
mm-dpe infer --features /local/features/recording.npz \
  --metadata /local/features/recording.json --scheme configs/GT_Few490.json \
  --checkpoint-root /local/model_bundle --output outputs/recording.rttm --device cpu
```

The CLI verifies the Editor checksum and exports RTTM plus a provenance receipt. AVD and AMI use their documented external frontends and dataset-specific runners. [Release scope](docs/RELEASE_SCOPE.md)

## Working with your data

Start by freezing the recording list and split. Align the audio and visual tracks, keep validity masks for missing face or lip observations, and generate the matched Primary draft. Bind evidence to its predicted candidates, validate the package, then run the Editor and score the saved RTTM. [Data preparation](docs/DATA_PREPARATION.md) · [Checkpoint pairing](docs/CHECKPOINTS.md)

Component checks are recorded in [Validation](docs/VALIDATION.json). The manuscript is in preparation. [Code license](LICENSE) · [Upstream resources](THIRD_PARTY.md)
