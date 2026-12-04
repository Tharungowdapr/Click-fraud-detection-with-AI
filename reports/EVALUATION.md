# AegisClick Evaluation Report

_Generated 2026-12-05 01:28:42 by `make evaluate`. All values are measured; simulator data only._

Model version: **v2**  |  test rows: 8,279  |  fraud rate: 18.05%

## A. Model-level (held-out test, threshold 0.5)

| layer | precision | recall | F1 | ROC-AUC | PR-AUC | FPR | FNR |
|---|---|---|---|---|---|---|---|
| logreg | 0.8144 | 0.9337 | 0.8700 | 0.9894 | 0.9614 | 0.0469 | 0.0663 |
| mlp | 0.9582 | 0.9217 | 0.9396 | 0.9964 | 0.9872 | 0.0088 | 0.0783 |
| hgb | 0.9573 | 0.9304 | 0.9437 | 0.9975 | 0.9908 | 0.0091 | 0.0696 |
| xgb | 0.9612 | 0.9297 | 0.9452 | 0.9974 | 0.9905 | 0.0083 | 0.0703 |
| ensemble(mlp+hgb) | 0.9700 | 0.9290 | 0.9491 | 0.9972 | 0.9899 | 0.0063 | 0.0710 |
| anomaly(isolation-forest) | 0.8260 | 0.8133 | 0.8196 | 0.9170 | 0.8503 | 0.0377 | 0.1867 |
| rules | 1.0000 | 0.5321 | 0.6946 | 0.7661 | 0.6166 | 0.0000 | 0.4679 |
| graph | 1.0000 | 0.4826 | 0.6510 | 0.8143 | 0.6970 | 0.0000 | 0.5174 |

## B. Full system (streamed through the real pipeline, fusion + auto-block)

Events: 16,518 | throughput: 297 events/s (single process, includes feature engineering, 4 ML layers, persistence) | detection latency p50 190.8 ms, p95 206.0 ms (batch of 200)

Flag decision (HIGH or above): precision 0.9978, recall 0.8855, F1 0.9383, FPR 0.0004

| attack | events | flagged | blocked/rejected |
|---|---|---|---|
| normal | 13,382 | 0.0% | 0.0% |
| burst | 480 | 99.2% | 98.3% |
| bot | 185 | 99.5% | 98.4% |
| click_farm | 1,290 | 93.0% | 76.7% |
| ip_rotation | 203 | 98.5% | 98.0% |
| device_farm | 567 | 96.6% | 93.7% |
| low_and_slow | 76 | 81.6% | 50.0% |
| campaign_hopping | 246 | 10.2% | 0.0% |
| mimicry | 89 | 92.1% | 38.2% |

Per actor (a user/device identity running an attack): fraction detected and clicks needed before the first flag.

| attack | actors | detected | median clicks to first flag |
|---|---|---|---|
| bot | 2 | 2 | 1.5 |
| burst | 2 | 2 | 3.0 |
| campaign_hopping | 12 | 6 | 14.5 |
| click_farm | 80 | 80 | 2.0 |
| device_farm | 66 | 66 | 1.0 |
| ip_rotation | 2 | 2 | 2.5 |
| low_and_slow | 2 | 2 | 8.0 |
| mimicry | 10 | 10 | 1.5 |

Legitimate users auto-blocked: **0**

## C. Generalisation to unseen attacks

Models trained only on burst, bot, click_farm, device_farm, campaign_hopping; tested on ip_rotation, low_and_slow, mimicry.

| layer | PR-AUC | recall@0.5 | FPR | ip_rotation | low_and_slow | mimicry |
|---|---|---|---|---|---|---|
| ml(mlp+hgb) | 0.6329 | 0.5154 | 0.0053 | 0.60 | 0.76 | 0.00 |
| logreg | 0.0864 | 0.1586 | 0.0516 | 0.01 | 0.92 | 0.00 |
| anomaly | 0.7328 | 0.8194 | 0.0395 | 0.99 | 0.89 | 0.19 |
| rules | 0.7911 | 0.7841 | 0.0000 | 0.99 | 0.50 | 0.35 |
| graph | 0.1880 | 0.0000 | 0.0000 | 0.00 | 0.00 | 0.00 |

## Figures

![pr_curve.png](pr_curve.png)
![confusion.png](confusion.png)
![per_attack.png](per_attack.png)

## Caveats

- Simulator-generated data: results show the pipeline works as designed, not production accuracy.
- Mimicry and low-and-slow attacks are the hardest; see sections B/C for honest per-attack numbers.
- The same simulator family generates train and test (different seeds); section C removes attack-type leakage.