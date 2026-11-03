# Editor input package: `msdwild_editor_v1`

Each package is an unpickled NumPy `.npz` plus a small JSON sidecar. It is created locally by a matching external feature builder. It contains per-window observations, not annotations. N is the number of physical windows, K is the recording's anonymous candidate count (1–12), and T is 16. There is no batch padding in the package; all K candidates are valid for the recording. The runtime assembles adjacent-window triples.

```json
{
  "schema": "msdwild_editor_v1",
  "recording_id": "clip01",
  "speaker_ids": ["speaker_0", "speaker_1"],
  "sample_rate": 16000,
  "duration_samples": 61440
}
```

The example above describes shape only and is not a dataset manifest. All paths are supplied by CLI flags. The sidecar permits exactly these five fields.

| Array | Shape | Type | Meaning |
|---|---|---|---|
| `draft` | N,K,16 | bool | Initial candidate activity |
| `candidate_mask` | N,K | bool | All true in an unpadded recording export |
| `h_temporal` | N,16,256 | float32 | Frozen temporal acoustic features |
| `count_probs` | N,16,4 | float32 | Adopted feature builder's count evidence |
| `composition_affinity` | N,16,16 | float32 | Composition evidence |
| `prototype_vectors` | N,K,256 | float32 | Registered audio identity prototypes |
| `prototype_present` | N,K | bool | Prototype availability |
| `primary_similarity` | N,K | float32 | Primary stream / candidate similarity |
| `secondary_similarity` | N,K | float32 | Secondary stream / candidate similarity |
| `secondary_rank` | N,K | float32 | Candidate rank; original convention |
| `semantic_raw` | N,16,772 | float32 | 2×384 semantic dimensions plus 4 scalars |
| `editable` | N,K,16 | bool | Original-owner edit permission |
| `X` | N,K,16,109 | float32 | Raw local evidence, before checkpoint normalization |
| `context` | N,K,16,7,127 | float32 | Seven context slots: 67 base + 60 relation features |
| `context_valid` | N,K,16,7 | bool | Context availability |
| `primary_probability` | N,K,16 | float32 | Continuous matched Primary activity confidence |
| `primary_count` | N,16,4 | float32 | Matched Primary count posterior for joint decoding |
| `starts` | N | int64 | Window start in 16 kHz audio samples |
| `owned_intervals` | N,16,2 | int64 | Exact owned [start,end) sample bounds; equal endpoints mean unowned |

Both count arrays must be nonnegative and sum to one along the last axis. Probability fields are not arbitrary logits. All numeric arrays must be finite. The schema deliberately does not accept label fields or opaque pickled Python objects.

The feature builder fixes the meaning/order of the 109, 67 and 60 evidence channels. Matching these widths is necessary but **not sufficient** for checkpoint compatibility. This release does not invent a generic substitute evidence builder. Preserve the original builder's semantics, frozen normalization and candidate ordering.

The inference module repeats edge windows to form triples `(previous, center, next)`, evaluates the actual ConfidenceEditor, retains center outputs, constructs legal joint posteriors, pools overlapping physical views and chooses the minimum-risk active set. Owned intervals preserve original partial-bin geometry and immutable constraints. It rejects uncovered recording time.

Current resource boundary: arrays are expanded in memory for one recording. `--batch-centers` controls neural batching, not total input-package RAM. This is a clear inspection/export interface; it does not replace the original compact storage implementation.

