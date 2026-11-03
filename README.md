<div align="center">

# MM-DPE
### A Multimodal Dynamic Prompt Editor for Audio-Visual Speaker Diarization

**Shaoxiang Guo · Susanto Rahardja**  
College of Information Science and Electronic Engineering, Zhejiang University

[Abstract](#abstract) · [Method](docs/METHOD.md) · [Quick start](#quick-start) · [Data preparation](docs/DATA_PREPARATION.md) · [Demo](docs/DEMO.md) · [中文](README.zh-CN.md)

**Private pre-release · Inference code · Manuscript in preparation**

<img src="assets/overview.svg" width="100%" alt="MM-DPE overview: multimodal features and initial diarization feed a prompt-guided Keep/Add/Remove editor and joint decoder">

*Preserve correct activity. Recover missing speakers. Remove spurious activity.*

</div>

## Abstract

Audio-visual speaker diarization seeks to determine who spoke when from audio and video. Initial diarization can contain missed activity, false alarms, and identity confusion, especially in overlapping speech and incomplete visual observations. MM-DPE formulates refinement as structured editing of an existing diarization draft. Frozen audio and visual representations, registered speaker evidence, and dynamic semantic prompts condition a unified editor that scores **Keep, Add, and Remove** for each candidate speaker. Temporal and inter-speaker attention integrate complementary context, while a joint decoder selects a consistent set of active speakers. This formulation preserves the draft as an explicit input and allows identity corrections through coordinated additions and removals. Across four frozen MSDWild configurations, MM-DPE improves the paired Primary outputs under both official and automatic visual conditions. In the automatic condition, DER decreases from 11.4199% to 8.8221% on Few490 and from 28.1772% to 21.9159% on Many177. These results support multimodal editing as a practical refinement stage for an existing diarization system.

## What is included

- The actual **1,215,299-parameter ConfidenceEditor**, with the frozen checkpoint key layout.
- SpeakingFace, MMRelation, and ActivityPrimary neural component definitions.
- Original MSDWild overlapping-view pooling and unit-DER minimum-risk decoding.
- A CLI for inference from a **precomputed, candidate-bound feature package** and RTTM export.
- Local dataset-manifest checks, explicit tensor schemas, environment instructions, synthetic GIFs, and a browser demo.
- Four matched model configurations and SHA256 identifiers, with no checkpoint bytes.

**Release boundary:** raw-media encoders, complete candidate registration/cache construction, and the historical split manifests remain external dependencies. This release is not a one-command raw-video reproduction of the table. Training entry points, losses, optimizers, training labels, datasets, real footage, and weights are excluded. See [release scope](docs/RELEASE_SCOPE.md).

## Quick start

Python 3.10–3.12 is the intended range. The basic demo needs only NumPy and a browser.

```bash
git clone https://github.com/ShaoXiang23/MM-DPE.git
cd MM-DPE
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
mm-dpe demo --output outputs/demo
```

Open `outputs/demo/index.html` directly in a browser. It works offline. The demo exports two illustrative RTTMs and an interactive timeline with play, pause, seek, and optional local-video loading.

<img src="assets/actions.gif" width="100%" alt="Synthetic Keep/Add/Remove animation with synchronized initial and refined timelines">

*The animation is synthetic and contains no dataset media. It illustrates edit semantics, not measured model performance.*

For a loopback preview, run `python -m http.server 8772 --bind 127.0.0.1 --directory outputs/demo` and open `http://127.0.0.1:8772`. This command is local; no hosted page is created.

## Neural inference

Install the pinned PyTorch environment from [INSTALL.md](docs/INSTALL.md). Obtain the matching checkpoints separately and prepare a package following [INPUT_SCHEMA.md](docs/INPUT_SCHEMA.md). There is no automatic model download.

```bash
mm-dpe validate-inputs --features /local/features/recording.npz \
  --metadata /local/features/recording.json

mm-dpe infer --features /local/features/recording.npz \
  --metadata /local/features/recording.json \
  --scheme configs/GT_Few490.json --checkpoint-root /local/model_bundle \
  --output outputs/recording.rttm --device cuda:0
```

Use `--device cpu` when CUDA is unavailable. Inference verifies the selected Editor SHA256, loads the complete state dictionary strictly, reads no reference labels, and writes the prediction plus a provenance receipt. A checkpoint trained for one visual condition must be paired with features and Primary outputs from that condition. Existing output files are not overwritten.

## Frozen results

MSDWild, **0.25 s collar, overlap included, full-recording UEM**, NIST scoring. Lower DER is better. These are preserved research results, not a rerun with this refactored repository.

| Visual input | Evaluation set | Matched MM Primary DER ↓ | MM-DPE DER ↓ | Reduction (pp) |
|---|---|---:|---:|---:|
| Official boxes/tracks | Few, 490 recordings | 10.9180 | **7.4250** | 3.4930 |
| Official boxes/tracks | Many, 177 recordings | 25.3845 | **19.4230** | 5.9614 |
| Automatic boxes/tracks | Few, 490 recordings | 11.4199 | **8.8221** | 2.5979 |
| Automatic boxes/tracks | Many, 177 recordings | 28.1772 | **21.9159** | 6.2613 |

Each row is its own frozen, matched configuration, not one checkpoint evaluated four times. “Official boxes” describes reference-assisted visual geometry, not GT speech, speaker count, or an audio-to-face identity oracle. Full precision and ES/MS/FA are in [results.json](docs/results.json); selection limitations and prior test-result exposure are disclosed in [EVALUATION.md](docs/EVALUATION.md).

The separate MISP route starts from the **official AVSD Primary DER 13.358542633349108% (13.36%)**. Keep-preservation checks are interface checks, not a new DPE gain. No improved MISP DPE score is claimed here.

## Data preparation

Use your own authorized local copy of the data. Start with [the step-by-step guide](docs/DATA_PREPARATION.md):

1. Obtain data from its owner and freeze recording/split manifests.
2. Preserve synchronization and prepare 16 kHz mono audio and a verified 25 fps visual timeline.
3. Choose official-box or automatic-track preprocessing explicitly.
4. Construct continuous Face/Lip observations and validity masks; run the matching frozen encoders.
5. Generate Primary predictions, anonymous candidates, non-overlapping registration evidence, prompts, and candidate-bound Editor inputs.
6. Validate inputs, run frozen inference, commit predictions, then score separately.

The guide distinguishes implemented CLI steps from external preprocessing dependencies. No dataset download, upload, or label-driven inference is performed by this repository.

## Repository layout

```text
assets/                 Original vector illustrations and synthetic animation
configs/                Four matched checkpoint descriptions (hashes only)
docs/                   Method, installation, data, schema, demo, evaluation
examples/               User-editable local-path template
src/mm_dpe/models/      Editor and Primary neural components
src/mm_dpe/decoding.py  Frozen physical-view inference decoder
src/mm_dpe/inference.py Feature-package → RTTM inference
scripts/                Asset rendering and release audit
tests/                  Input, interval, posterior and inference checks
```

## Validation

Eight CPU tests pass, including independent exhaustive checks of the joint posterior and Bayes decision. On a synthetic input batch, all four matched Editor checkpoints produce logits and margins exactly equal to the original frozen implementation. The CLI and Python API produce byte-identical RTTM in the synthetic full-path check. These checks use no dataset evaluation and no GPU. Details: [VALIDATION.json](docs/VALIDATION.json).

## Citation and acknowledgements

The manuscript is in preparation. A verified BibTeX entry will be added when publication metadata exists; this repository does not invent a venue, DOI, or arXiv identifier.

We acknowledge [MSDWild](https://github.com/X-LANCE/MSDWILD), the [MISP 2022 baseline](https://github.com/mispchallenge/misp2022_baseline), and the external frontends listed in [THIRD_PARTY.md](THIRD_PARTY.md). Documentation organization was inspired by [Nerfies](https://github.com/google/nerfies), [SuGaR](https://github.com/Anttwo/SuGaR), and [Segment Anything](https://github.com/facebookresearch/segment-anything). Their code, prose, and media are not copied here.

**License and access:** the code uses the repository owner's [MIT License](LICENSE). The repository remains private. Dataset and external checkpoint terms are separate; no datasets or weights are distributed here. GitHub Pages and public deployments are not configured.

