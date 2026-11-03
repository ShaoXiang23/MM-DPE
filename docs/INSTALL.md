# Installation and dependencies

[Back to README](../README.md)

## 1. Choose the environment you actually need

| Task | Required | Not needed |
|---|---|---|
| View bundled SVG/GIF | Any browser | Python, CUDA, data, weights |
| Generate the interactive synthetic demo | Python + NumPy | PyTorch, GPU, dataset |
| Validate input tensors / local manifests | Python + NumPy | Model checkpoints |
| Run the Editor on prepared features | Above + PyTorch + matched Editor checkpoint | Raw video decoder, training code |
| Regenerate the illustration GIF | Above + Pillow | Dataset or weights |
| Probe local media | FFmpeg/ffprobe on PATH | Any model |
| Rebuild historical raw-media features | Original frozen encoder/frontend stack and source | Not provided by `pip install mm-dpe` |

## 2. Minimal environment

Use an isolated virtual environment with Python 3.10–3.12:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
python -m mm_dpe --help
python -m mm_dpe demo --output outputs/demo
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Alternatively invoke `.venv\Scripts\python.exe` directly; no system execution-policy change is required.

## 3. Neural inference

The preserved research runtime used **PyTorch 2.7.1+cu128**, torchvision 0.22.1+cu128, torchaudio 2.7.1+cu128, and NumPy 1.26.4. This repository's Editor uses PyTorch and NumPy only. Install one of the following wheel variants, then install the project:

```bash
# CPU (Linux/Windows)
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu

# Or CUDA 12.8 (Linux/Windows with a compatible NVIDIA driver)
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cu128

python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

These version-specific install routes follow the [official PyTorch archive](https://pytorch.org/get-started/previous-versions/). CPU is sufficient for all tests and the small synthetic neural check. A locally installed CUDA toolkit is not used to compile custom kernels in this repository.

The full historical environment also contained OpenCV 4.11.0.86, SciPy 1.10.1, scikit-learn 1.7.2, scikit-image 0.24.0, soundfile 0.13.1, facexlib 0.3.0, plus pinned local frontend sources. These are **reference environment facts**, not a claim that this list alone reconstructs the external preprocessing pipeline. Do not install both `opencv-python` and `opencv-python-headless` into one new environment. The historical snapshot contained both; new environments should select one appropriate build.

## 4. Media tools and illustrations

Install FFmpeg using your operating system's package manager or an installer linked by [FFmpeg](https://ffmpeg.org/download.html). Verify `ffmpeg -version` and `ffprobe -version`. Neural inference on feature packages does not call either binary.

```bash
python -m pip install -r requirements-visuals.txt
python scripts/render_assets.py
```

## 5. Verification

```bash
python -m unittest discover -s tests -v
python scripts/audit_release.py
```

Torch-dependent tests skip explicitly if PyTorch is absent; they are not counted as passing neural checks in that case. The release audit has no network access and checks only the local repository allowlist.

No package installation downloads an MM-DPE checkpoint or dataset. No script starts training, logs in to a service, or creates a scheduled task.

