# AegisClick Model Card

## Model Description
Multi-layer fusion ensemble for ad-click fraud detection. Combines:
- Logistic Regression (baseline)
- MLP Neural Network (scikit-learn `MLPClassifier`, not PyTorch)
- HistGradientBoosting (scikit-learn)
- XGBoost (optional dependency)
- LightGBM (optional dependency)
- IsolationForest (anomaly)
- River SGD (online learning, optional dependency)

## Training Data
- Source: simulator-generated synthetic click events (`aegis.data.dataset`).
- Features: behavioral and context features such as `clicks_10s`, `clicks_1m`, `avg_interval`, device/IP fan-out.
- Labels: simulated attack types (burst, bot, click_farm, device_farm, campaign_hopping, ip_rotation, low_and_slow, mimicry) versus normal traffic.
- Caveat: labels are synthetic; real-world fraud patterns may differ.

## Evaluation Protocol
- The `standard_splits` protocol uses separate simulator episode seeds for train, validation and test, and each split now runs with its own identity namespace (per-split `id_prefix`), so a held-out user/device identity cannot also appear in training or validation. It is **not** a time-based split; overlap-noise difficulty levels remain a documented roadmap item.
- Section C of the evaluation trains without three attack families (`ip_rotation`, `low_and_slow`, `mimicry`) and reports recall on those unseen families. That is a genuine held-out-family check.
- All reported numbers are measured on simulated data. They show the pipeline works as designed; they are not production accuracy claims.

<!-- AUTO:evaluation -->
Measured (2026-12-04, Intel64 Family 6 Model 183 Stepping 1, GenuineIntel, 24 cores, RAM unknown) on 8,279 held-out simulated rows (model `v2`): ensemble PR-AUC 0.9899, F1 0.9491; full-system flag precision 0.9978, recall 0.8855, FPR 0.0004. Source `reports/metrics.json`.
<!-- /AUTO -->

## Action Policy (what is automatic)
- Risk levels come from `configs/config.yaml` (`risk.levels`): medium 0.30, high 0.70, critical 0.90.
- **Automatic:** a `CRITICAL` decision blocks the user and its linked devices when `risk.auto_block` is true (the default). This is an automatic action, not a human-approved one.
- **Automatic:** `HIGH` and `CRITICAL` decisions are correlated into incidents and raise alerts.
- **Manual:** acknowledging/resolving alerts, blocking additional entities, unblocking, retraining, promotion/rollback, rule changes and data resets require an analyst or admin action through the console/API.
- Operators can set `risk.auto_block: false` to require a human block action for every decision.

## Limitations
- Trained and evaluated on simulator data, not real ad-fraud traffic.
- No probability calibration yet (scores are fusion scores, not calibrated probabilities).
- Thresholds are fixed configuration values, not cost-optimised.
- The online learner can be poisoned by mislabelled feedback; feedback is treated as evaluation data, not as an immediate model rewrite.
- Mimicry and low-and-slow attacks remain the hardest families (see per-attack results).

## Intended Use
- Demonstration and evaluation of a fraud-detection and investigation pipeline.
- Research and experimentation on simulated traffic.
- Not for production blocking without validation on real labelled traffic, calibration, and an operator review of the auto-block policy.

## Ethical Considerations
- False positives can block legitimate users. Because `CRITICAL` decisions auto-block by default, operators should monitor alerts and use the reversible unblock action.
- The model may encode biases present in the simulator; real traffic may differ substantially.
- Every blocking decision should remain auditable and reversible.
