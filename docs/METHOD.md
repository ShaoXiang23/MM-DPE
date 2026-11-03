# Method and inference architecture

[Back to README](../README.md)

![Architecture](../assets/overview.svg)

The drawing is an original vector overview using the manuscript Figure 2's purple, blue, green and gold palette. It contains no dataset frame. The frozen implementation is described below; the figure does not imply every raw-media stage is distributed in this release.

## From multimodal observations to a draft

Frozen OE2 audio features, Face embeddings and continuous Lip/TCN features provide complementary observations. SpeakingFace predicts visual speaking activity; MMRelation models audio/visual correspondence. Spectral clustering and query-disjoint registration produce anonymous candidates. ActivityPrimary predicts continuous candidate activity and the initial diarization draft. The Coarse component supplies the semantic prompt representation.

The package exposes the three neural Primary components as Python classes in `mm_dpe.models.primary`. Candidate discovery, registration, prompt construction and frozen frontend encoders are external stages. A Primary checkpoint cannot be replaced without rebuilding all dependent candidate evidence.

## One unified Editor

`ConfidenceEditor` has 1,215,299 parameters, a 128-dimensional backbone, two temporal Transformer layers, and two candidate Transformer layers. Each Transformer uses four attention heads and a 512-dimensional feed-forward block. Three adjacent windows provide temporal context with a context prior of 0.25. The EvidenceReader combines 109-dimensional local evidence with seven 127-dimensional context slots and a prompt-conditioned query.

The state input explicitly includes the continuous Primary activity probability. Six checkpoint buffers normalize local, base-context and relation-context features; they are frozen inference state.

For each candidate and temporal slot the Editor produces three scores:

| Draft state | Active score | Inactive score |
|---|---|---|
| Active | Keep | Remove |
| Inactive | Add | Keep |

The difference between the active and inactive score is the candidate margin. An identity change can be expressed by jointly removing one candidate and adding another; there is no extra Swap head.

## Joint decisions in physical time

For a legal active subset S, its score is the sum of candidate margins plus the matched Primary count log-prior for |S|. Immutable draft decisions are conditioned exactly. The adopted MSDWild state space allows up to three simultaneous active candidates, even when the recording-level candidate bank is larger.

The decoder computes identity-inclusion probabilities and count probabilities, pools overlapping native views on their exact physical sample intervals, and minimizes the expected unit-DER cost:

```text
R(A) = E[max(N, |A|)] − sum_{i in A} P(i is active)
```

This is a joint Bayes decision, not independent thresholding of three action probabilities. Full recording coverage is checked before RTTM export. The original-owner constraints and partial end-bin geometry remain in force.

The new MISP adapter uses a native 100 Hz draft and a complete 2^K state space for K≤6. It is distinct from this frozen MSDWild decoder; the CLI rejects that schema rather than silently downsampling it.

