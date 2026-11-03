# Private release scope

[Back to README](../README.md)

| Component | Included now | Scope |
|---|---|---|
| ConfidenceEditor | Yes | Actual neural definition, checkpoint-compatible keys |
| Primary neural components | Yes | SpeakingFace, MMRelation, ActivityPrimary |
| Joint decoding | Yes | Adopted MSDWild capacity3 physical-view decoder |
| Input validation and RTTM | Yes | One expanded feature package per recording |
| Dataset processing guide | Yes | Ordered procedure, field definitions, external dependencies |
| Manifest/media checker | Yes | Local files only; optional ffprobe |
| Synthetic local demo and animation | Yes | No weights, no dataset pixels |
| Original manuscript figures | Yes | Author-approved Figure 2, including its embedded example frame, and aggregate-only error-decomposition charts |
| AVD / AMI paired results | Yes | Frozen aggregate metrics and preparation notes; dedicated runners are external |
| Full raw-media encoder frontend | External | Matching original code and weights needed |
| Candidate registration/evidence builder | External | Scheme-specific frozen implementation needed |
| Training implementation | No | No optimizer, losses, target builders or training launcher |
| Model files | No | Server-only task-weight package |
| Full datasets/training labels/features | No | Kept outside Git |
| Selected real presentation media | Yes | Three SD_demo recordings, derived clips and display metadata under project-page/ only |
| Hosted project site | No | Project-page sources included; local preview only, Pages disabled |

The repository is a private code pre-release and preserves the MIT License selected by its owner when creating the GitHub repository. The license applies to included code; it does not redistribute or relicense external data and checkpoints. A later public release still needs verified manuscript metadata and an explicit visibility change. No GitHub Pages workflow or publication action is included.

The build process selects named inference definitions from frozen source and records source-file hashes in [source_provenance.json](source_provenance.json). It does not copy a research directory wholesale. `scripts/audit_release.py` rejects unexpected files, checkpoint/media/data extensions, training code patterns and common credential signatures. Synthetic assets and the specific author-approved manuscript figures are explicitly allowlisted; see [figure provenance](figure_provenance.json). The user-authorized `project-page/` addition uses a separate exact file/size/SHA256 allowlist; broad media, datasets and weights remain rejected elsewhere.

