# Frozen evaluation and interpretation

[Back to README](../README.md)

## MSDWild protocol

The four reported configurations use NIST md-eval-22 through the preserved scorelib wrapper, a **0.25-second collar**, **overlap included**, and the **full recording UEM**. DER is the sum of speaker error (ES), missed speech (MS) and false alarm (FA), aggregated by total reference speaker time. It is not a mean of per-recording DERs.

| Condition | Primary DER | DPE DER | DPE ES | DPE MS | DPE FA |
|---|---:|---:|---:|---:|---:|
| Official boxes / Few490 | 10.9180 | 7.4250 | 2.0669 | 3.8729 | 1.4851 |
| Official boxes / Many177 | 25.3845 | 19.4230 | 6.0165 | 10.3539 | 3.0526 |
| Automatic / Few490 | 11.4199 | 8.8221 | 2.8396 | 4.2259 | 1.7566 |
| Automatic / Many177 | 28.1772 | 21.9159 | 7.4786 | 10.2995 | 4.1379 |

Full precision is preserved in [results.json](results.json). Each row has a matched Primary bundle, Editor and candidate rule. Few and Many are not interchangeable paths; official and automatic visual inputs are separate conditions.

## Selection and limitations

The listed fixed evaluations selected configurations from Train/Dev, committed all predictions, and then scored with references in a separate process. However, aggregate test results had been observed across earlier development rounds. The overall research should therefore **not** be described as wholly blind or as having only one lifetime test exposure. The final GT Many Dev acceptance tolerance was revised after observing Dev, before its final test prediction.

Many adaptation used 72 training and 24 development synthetic stress recordings assembled from complete audio/visual blocks within the same development split, with 5–10 source identities and isolated block context. These are concatenated blocks, not mixed audio and not a true natural Many training distribution. Training implementation and manifests are not distributed here.

This repository preserves published-to-the-project results but has not rerun the entire dataset. Refactored component checks establish forward/decoder compatibility only to their tested scope. They do not by themselves certify end-to-end reconstruction of the result table from raw media.

## Independent scoring

Inference requires no reference RTTM, true count, or reference speech activity. Save every hypothesis first and verify its recording coverage and SHA256. Run the licensed scorer separately against the authorized local references with the settings above. The scoring tool and references are not vendored here. Do not adjust a threshold or select a checkpoint after inspecting test DER.

## MISP anchor

The official AVSD Primary reproduction is **DER 13.358542633349108%, MS 5.4742923184%, FA 4.0191707882%, ES 3.8650795268%**, with ref-VAD, zero collar, overlap, and 11,586.19239 reference speaker-seconds. This is an external official-Primary anchor, not a self-trained MM Primary result or a new DPE gain. Keep compatibility checks preserve that anchor; this release makes no claim of a trained MISP DPE improvement.

