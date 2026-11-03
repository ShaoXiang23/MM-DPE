# Demonstrations

[Back to README](../README.md)

## Weights-free interactive illustration

```bash
mm-dpe demo --output outputs/demo
```

Open the generated `index.html`. The timeline has three anonymous speakers and shows:

- **Keep:** A's initial 0–1 s activity is preserved.
- **Add:** A is activated at 1–2 s; C is activated at 3–5 s.
- **Remove:** B's 4–5 s spurious activity is deactivated.

Every value is synthetic. The demo does not load a network or report DER. The output folder includes `primary.rttm`, `edited.rttm`, and `synthetic.json` for inspection. A local-video picker uses a browser object URL and sends no media to a server. Loading a video does not infer predictions or align that video to the synthetic example.

![Synthetic action illustration](../assets/actions.gif)

The GIF uses the same deterministic activity arrays. Rebuild it using `python scripts/render_assets.py` after installing `requirements-visuals.txt`. All rendered content consists of shapes, labels and timelines, with no photos or dataset pixels.

## Actual neural inference

Follow [INSTALL.md](INSTALL.md), [DATA_PREPARATION.md](DATA_PREPARATION.md), and [INPUT_SCHEMA.md](INPUT_SCHEMA.md). `mm-dpe infer` is the actual trained-model path. It requires a separately supplied checkpoint and feature package. The output is a predicted RTTM and a hash receipt. It never substitutes the synthetic demo if input files or weights are missing.

## Existing real SD_demo cases

The [private project page](../project-page/README.md) contains three real, previously verified Keep/Add/Remove cases, their local and context GIF/MP4 views, and full selected recordings. They are stored only under `project-page/` with an explicit hash allowlist, separately from the weights-free synthetic CLI demo. Run `node project-page/preview.mjs 8768` from the repository root for local viewing. No Pages workflow is configured.

When preparing a permitted presentation later, describe edits as differences between the committed Primary and final DPE timelines. Reference labels can be used for post-hoc demonstration verification, but are not inputs to the inference network. A Keep interval is preservation, not evidence of an error reduction. Clip selection is illustrative and does not replace aggregate evaluation.

