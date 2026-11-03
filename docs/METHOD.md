# Method and inference architecture

[Back to README](../README.md)

![Original manuscript Figure 2](../assets/method.png)

This is the author's actual manuscript Figure 2, rendered from the local paper PDF without content changes. It includes the illustrative video frame already embedded in that figure. Source and asset hashes are recorded in [figure_provenance.json](figure_provenance.json). The figure describes the overall method; the component-level implementation below describes the released MSDWild inference route.

The dynamic prompt is a continuous structural representation. The example phrases in the figure illustrate its overlap and speaker-composition semantics; they are not text strings supplied to a language model.

## Dataset-specific frozen variants

The reported results belong to distinct matched systems. AVA-AVD retains its original AHC and joint MAP decoder, with zero explicit count log-prior. AMI uses the final single unified Editor, reliable-anchor SC route, four fixed Train-fitted count-calibration scalars, and unit-DER risk decoding. MSDWild uses the four configurations shipped under `configs/` and the physical-view decoder below. A shared architectural diagram does not make these checkpoints or preprocessing routes interchangeable. See [EVALUATION.md](EVALUATION.md).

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

