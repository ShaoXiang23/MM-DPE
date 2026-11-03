<div align="center">

# MM-DPE
### A Multimodal Dynamic Prompt Editor<br>for Audio-Visual Speaker Diarization

**Shaoxiang Guo · Susanto Rahardja**  
Zhejiang University  
<sub>College of Information Science and Electronic Engineering</sub>

[**Project page**](project-page/README.md) &nbsp; / &nbsp; [**Method**](#method) &nbsp; / &nbsp; [**Results**](#results) &nbsp; / &nbsp; [**Quick start**](#quick-start) &nbsp; / &nbsp; [**Demo**](docs/DEMO.md) &nbsp; / &nbsp; [**中文**](README.zh-CN.md)

<sub>Manuscript in preparation · Private research repository</sub>

<br>

<a href="assets/method.png"><img src="assets/method.png" width="100%" alt="Figure 2. Audio-visual features and initial diarization feed a dynamic prompt predictor, speaker-conditioned encoding, context aggregation, temporal and inter-speaker attention, and joint Keep/Add/Remove decoding."></a>

**Keep reliable activity. Add missed speech. Remove false activity.**  
<sub>Original manuscript Figure 2 · Click to view at full resolution</sub>

</div>

## Abstract

Audio-visual speaker diarization determines **who spoke when** by combining speech with complementary visual cues. Overlapping speech, changing speaker composition, and missing visual observations make reliable attribution difficult. We present **MM-DPE**, a Multimodal Dynamic Prompt Editor that refines an initial diarization through explicit conversational structure and identity-aligned evidence.

Predicted overlap patterns and speaker-composition relations form continuous structural prompts. These prompts guide speaker encoding and the aggregation of audio, face, and lip evidence across neighboring windows. A unified editor models temporal continuity and interactions among candidate speakers to score **Keep, Add, and Remove**; a joint decoder then selects the refined active-speaker set. Paired experiments on AVA-AVD, AMI, and MSDWild evaluate the change from each matched MM Primary to its MM-DPE refinement.

## Method

1. **Describe the conversation.** Predict overlap and speaker-composition structure from multimodal observations.
2. **Gather speaker evidence.** Condition speaker encoding and contextual aggregation on the dynamic prompt, preserving missing-modality masks.
3. **Edit jointly.** Combine temporal and inter-speaker attention, score the three actions, and decode a consistent active-speaker set.

The prompt is a continuous structural representation; the phrases in Figure 2 illustrate its meaning. Identity correction uses coordinated Remove and Add actions. [Architecture and inference details →](docs/METHOD.md)

## Results

**Our matched MM Primary → MM-DPE only.** DER is reported in percent; lower is better. All rows use a 0.25 s collar, include overlap, and score the full audio. Figures below are the authors' existing error-decomposition plots; table values retain four decimal places from the frozen records.

### With reference VAD

<a href="assets/results-ref-vad.png"><img src="assets/results-ref-vad.png" width="100%" alt="Original error decomposition with reference VAD: AMI Primary 14.25 to MM-DPE 9.99; AVA-AVD 19.46 to 16.98. Stacks show missed speech, speaker confusion, and false alarm."></a>

| Dataset | Test set | MM Primary ↓ | MM-DPE ↓ | Reduction (pp) |
|:--|:--|--:|--:|--:|
| AVA-AVD | 54 recordings | 19.4575 | **16.9793** | 2.4782 |
| AMI SDM · Array01 | 16 meetings | 14.2527 | **9.9936** | 4.2591 |

### Without reference VAD

<a href="assets/results-system-vad.png"><img src="assets/results-system-vad.png" width="100%" alt="Original error decomposition without reference VAD: AMI 19.63 to 15.80; AVA-AVD 34.36 to 32.67; MSDWild Few official boxes 10.92 to 7.42 and automatic boxes 11.42 to 8.82."></a>

| Dataset | Evaluation condition | MM Primary ↓ | MM-DPE ↓ | Reduction (pp) |
|:--|:--|--:|--:|--:|
| AVA-AVD · Test54 | Predicted temporal VAD | 34.3591 | **32.6732** | 1.6860 |
| AMI SDM · Test16 | Predicted temporal VAD | 19.6330 | **15.8012** | 3.8317 |
| MSDWild · Few490 | Official boxes/tracks | 10.9180 | **7.4250** | 3.4930 |
| MSDWild · Few490 | Automatic boxes/tracks | 11.4199 | **8.8221** | 2.5979 |
| MSDWild · Many177 | Official boxes/tracks | 25.3845 | **19.4230** | 5.9614 |
| MSDWild · Many177 | Automatic boxes/tracks | 28.1772 | **21.9159** | 6.2613 |

**Protocol notes.** AVA-AVD and AMI retain their documented annotation-assisted visual association; replacing temporal VAD does not remove that assistance. MSDWild official boxes denote visual geometry, not reference speech activity. Compare each pair within its own condition. Many177 results supplement the existing Few490 figure.

These are archived measurements, not new evaluations performed by this code release. AVD retains its original MAP route; AMI uses its frozen unified Editor and calibrated risk decoder; MSDWild uses four separately matched configurations. [Full precision](docs/results.json) · [Protocols, component errors and selection history](docs/EVALUATION.md) · [Source hashes](docs/results_provenance.json)

## Quick start

The offline illustration runs with Python 3.10–3.12 and NumPy:

```bash
git clone https://github.com/ShaoXiang23/MM-DPE.git
cd MM-DPE
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
mm-dpe demo --output outputs/demo
```

Open `outputs/demo/index.html` for the interactive timeline. It supports play, pause, and seeking and exports the two illustrative RTTMs. This example is synthetic and requires no checkpoint.

<details>
<summary><strong>Preview the Keep / Add / Remove illustration</strong></summary>

<br>
<img src="assets/actions.gif" width="100%" alt="Synthetic animation of initial and refined speaker timelines showing Keep, Add and Remove.">

The animation illustrates action semantics. It does not report measured model predictions. [Demo guide →](docs/DEMO.md)

</details>

### Run neural inference

Install the matched PyTorch environment using [INSTALL.md](docs/INSTALL.md), supply a checkpoint separately, and prepare the candidate-bound feature package described in [INPUT_SCHEMA.md](docs/INPUT_SCHEMA.md).

```bash
mm-dpe validate-inputs --features /local/features/recording.npz \
  --metadata /local/features/recording.json

mm-dpe infer --features /local/features/recording.npz \
  --metadata /local/features/recording.json \
  --scheme configs/GT_Few490.json --checkpoint-root /local/model_bundle \
  --output outputs/recording.rttm --device cuda:0
```

Use `--device cpu` if needed. The CLI verifies the selected Editor SHA256 and writes RTTM plus a provenance receipt. **The included presets implement the frozen MSDWild feature-to-RTTM route.** AVD/AMI results document their preserved research systems; raw-media frontends, registration and their dataset-specific inference runners remain external.

## Data and documentation

| Start here | What it covers |
|:--|:--|
| [Installation](docs/INSTALL.md) | Pinned packages, CPU/CUDA environments, optional tools |
| [Data preparation](docs/DATA_PREPARATION.md) | Splits, audio/video alignment, crops, masks, features and candidate evidence |
| [Input schema](docs/INPUT_SCHEMA.md) | Tensor dimensions, timestamps and validation |
| [Checkpoints](docs/CHECKPOINTS.md) | Matched configurations and SHA256 identifiers |
| [Evaluation](docs/EVALUATION.md) | Dataset conditions, DER components and interpretation |
| [Release scope](docs/RELEASE_SCOPE.md) | Included inference components and external dependencies |

The preparation sequence is **local media → synchronized observations → frozen features → Primary and candidate evidence → validated inputs → MM-DPE → independent scoring**. Follow the full guide before substituting a dataset, visual condition, or Primary.

## Implementation

The release includes the **1,215,299-parameter ConfidenceEditor**, SpeakingFace/MMRelation/ActivityPrimary component definitions, the MSDWild physical-view joint decoder, input validation, and RTTM export. Eight CPU checks and a synthetic forward comparison against all four frozen Editor checkpoints are recorded in [VALIDATION.json](docs/VALIDATION.json). These checks establish the stated component compatibility, not a new full-dataset reproduction.

Training code, datasets, labels, feature caches and checkpoints are excluded from the inference package. The original manuscript structure figure is included with the owner's approval. The repository remains **Private**, with GitHub Pages disabled.

## Private project page

The refined academic page and real Keep/Add/Remove demonstrations are colocated in [project-page/](project-page/README.md): six GIFs, six audio-enabled clips, three full SD_demo recordings and display timelines. Run `node project-page/preview.mjs 8768` from the repository root, then open `http://127.0.0.1:8768/`. Large media are stored in lossless pieces and restored automatically with SHA256 verification.

This presentation folder is a limited exception to the inference package's media exclusion. Original dataset/media terms apply; the MIT code license does not relicense the footage. The repository remains private and Pages stays disabled.

## Citation and acknowledgements

Publication metadata and BibTeX will be added when the manuscript is available. The included code uses the owner's [MIT License](LICENSE); external data and checkpoints retain their respective terms. See [upstream resources](THIRD_PARTY.md).

The presentation follows our project page and the concise research layouts of [SuGaR](https://github.com/Anttwo/SuGaR), [Nerfies](https://github.com/google/nerfies), and [Segment Anything](https://github.com/facebookresearch/segment-anything). All method and result figures shown here are our own existing manuscript assets.
