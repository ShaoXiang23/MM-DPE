# Checkpoints and matched configurations

[Back to README](../README.md)

Weights are held separately on the research server and **are not uploaded to this repository**. The code does not download them. The four JSON configurations contain relative paths, original byte sizes and SHA256 values. No server address, credential or original machine path is included.

| Configuration | Activity | Editor |
|---|---|---|
| `GT_Few490` | `task/gt/Activity6000.pt` | `task/gt/Few_Editor6000.pt` |
| `GT_Many177` | `task/gt/Activity6000.pt` | `task/gt/Many_Editor_adapt3000.pt` |
| `Auto_Few490` | `task/auto/Activity6000.pt` | `task/auto/Few_Editor12000.pt` |
| `Auto_Many177` | `task/auto/Many_Activity_adapt1000.pt` | `task/auto/Many_Editor_balance1000.pt` |

ASD, Relation and Coarse are also required when constructing a complete Primary upstream. There are 13 distinct task-checkpoint hashes across the four configurations. Keep the complete model-to-feature pairing; equal Activity weights do not imply equal Primary output when candidate registration changes.

With an externally supplied bundle, the directory layout is:

```text
/local/model_bundle/
  checkpoints/task/gt/...
  checkpoints/task/auto/...
```

Pass `/local/model_bundle` to `--checkpoint-root`. `infer` selects the Editor from the scheme configuration and checks its original SHA256 before loading. Checkpoints use their original bytes; some contain optimizer/metadata state from research preservation, but the inference path reads only the model state and creates no optimizer.

The package loader uses `torch.load(..., weights_only=True)` and strict state-dictionary loading. Do not disable safe loading for arbitrary files. Raw encoder/front-end checkpoints and semantic prompt resources are separate dependencies; the 13 task weights are not a complete raw-video frontend bundle.

## Server-only preservation packages

Two separate archives were prepared and verified on the research server. Neither archive was downloaded or uploaded to GitHub:

| Archive | Contents | Bytes | SHA256 |
|---|---|---:|---|
| `mm_dpe_msdwild_task_weights.tar` | 13 unique matched task checkpoints | 108789760 | `4266f95561075d22ca050dbded2d41bec89ade3aad3375b49dbd6109b3438229` |
| `mm_dpe_frozen_frontend_weights.tar` | 7 unique frozen frontend/support checkpoints | 807413760 | `16c49e3303468d4d30bdd841b58613f2c422e00775595b368c3a0da66188fc59` |

The frontend metadata is in [frontends.json](../configs/frontends.json). It includes OE2, Face, Lip/TCN, S3FD, ArcFace, 106-landmark and legacy detector-constructor support. Existing source files remain unchanged. Templates, semantic resources, media and external frontend source code are still separate dependencies. The archive hashes establish packaging integrity, not a claim of a complete standalone raw-data reproduction kit.

