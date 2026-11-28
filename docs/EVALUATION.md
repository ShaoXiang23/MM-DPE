# MM-DPE evaluation

[Back to results](../README.md#quantitative-evaluation)

## Benchmark results

| Benchmark | Collar | Reference VAD | Predicted VAD |
|:--|--:|--:|--:|
| AMI far-field · Test16 | 0.25 s | 6.23 | 11.14 |
| AVA-AVD · Test54 | 0.25 s | 15.97 | 30.23 |
| MSDWild · Few490 | 0.25 s | — | 6.96 |
| MSDWild · Many177 | 0.25 s | — | 19.27 |
| MSDWild · Few490 | 0 s | — | 14.99 |
| MISP 2022 · Dev10 | 0 s | 7.05 | — |

AMI uses far-field predictions fused across four microphones with DOVER-Lap. MSDWild uses automatically detected face tracks. MISP 2022 follows the official reference-VAD protocol on Dev10. All scores include overlapping speech. DER pools missed speech, false alarms and speaker confusion over reference speaker time.

## Ablations

Both studies use reference VAD. The MISP 2022 Dev10 results use zero collar. AVA-AVD uses a 0.25 s collar.

### Input features

| Input | MISP 2022 Dev10 DER | AVA-AVD Dev54 DER |
|:--|--:|--:|
| Audio | 26.04 | 23.79 |
| Audio + Lip | 17.51 | 21.02 |
| Audio + Lip + Face | 7.05 | 18.17 |

### Editor components

The variants within each split start from the same initial diarization.

| Configuration | MISP 2022 Dev10 DER | AVA-AVD Dev54 DER | AVA-AVD Test54 DER |
|:--|--:|--:|--:|
| MM Initial | 21.80 | 20.16 | 18.05 |
| Basic Editor | 18.11 | 19.75 | 18.21 |
| Conditioned encoding | 9.29 | 19.15 | 17.03 |
| Context aggregation | 7.51 | 18.58 | 16.48 |
| Both branches, prompt disabled | 7.40 | 18.32 | 16.36 |
| MM-DPE full | 7.05 | 18.17 | 15.97 |

[DER, missed speech, false alarms and speaker confusion for the ablations](results.json)

## Qualitative evaluation

In the qualitative analysis, MM-DPE restores missed or shortened overlap in MSDWild and AMI. It also adjusts speaker boundaries in AVA-AVD, including cases where both speakers’ boundaries need to move to recover a short overlap. The examples show how edits respond when the active speakers change, including changes that preserve the speaker count.

See the [existing Keep, Add and Remove examples](../README.md#qualitative-evaluation) and [project page](../project-page/README.md).
