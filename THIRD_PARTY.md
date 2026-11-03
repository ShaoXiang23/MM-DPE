# Upstream resources and attribution

No third-party model source or checkpoint is vendored in the inference package. The owner-approved manuscript Figure 2 includes its original illustrative video frame; no standalone dataset footage is added by this documentation update. The following projects describe resources used by the broader research pipeline or its documentation.

| Resource | Role | Distribution in this repository |
|---|---|---|
| [MSDWild](https://github.com/X-LANCE/MSDWILD) | Audio-visual diarization dataset and annotations | None; obtain from the owner |
| [MISP 2022 baseline](https://github.com/mispchallenge/misp2022_baseline) | Separate official AVSD Primary route | Link and method context only |
| [Lipreading using TCNs](https://github.com/mpc001/Lipreading_using_Temporal_Convolutional_Networks) | External Lip encoder family and preprocessing reference | None |
| [S³FD](https://github.com/sfzhang15/SFD) | Face detector method for the automatic condition | None |
| [InsightFace](https://github.com/deepinsight/insightface) | Landmark/recognition ecosystem used by external frontends | None; obtain relevant code/weights under their own terms |
| [PyTorch](https://pytorch.org/) | Neural inference runtime | Package dependency |
| [NumPy](https://numpy.org/) | Arrays and geometry | Package dependency |
| [Pillow](https://python-pillow.github.io/) | Synthetic illustration rendering | Optional package dependency |

The private research snapshots are the provenance source for this repository's original MM-DPE definitions. Public documentation layout takes inspiration from [Nerfies](https://github.com/google/nerfies), [SuGaR](https://github.com/Anttwo/SuGaR), and [Segment Anything](https://github.com/facebookresearch/segment-anything); no code, media or prose from those repositories is redistributed.

