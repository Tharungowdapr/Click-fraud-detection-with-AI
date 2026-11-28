# AegisClick Model Card

## Model Description
Multi-layer fusion ensemble for ad-click fraud detection. Combines:
- Logistic Regression (baseline)
- MLP Neural Network (scikit-learn)
- HistGradientBoosting (scikit-learn)
- XGBoost (optional)
- LightGBM (optional)
- IsolationForest (anomaly)
- River SGD (online learning)

## Training Data
- Source: Simulator-generated synthetic click events (aegis.data.dataset)
- Features: 23 behavioral features (clicks_10s, clicks_1m, avg_interval, etc.)
- Labels: Simulated attack types (burst, bot, click_farm, etc.) vs normal
- Note: Labels are synthetic; real-world fraud patterns may differ

## Evaluation
- Split: train/val/test (time-based seeds)
- Metrics: PR-AUC, ROC-AUC, F1@0.5
- Ensemble PR-AUC: ~0.98 (on simulated data)
- Flag precision: ~0.99, recall: ~0.91, FPR: ~0.0008

## Limitations
- Trained and evaluated on simulator data (not real fraud)
- No time-based or group-based holdout splits yet
- No calibration (raw scores, not probabilities)
- Thresholds are fixed, not cost-optimized
- Online learner can be poisoned by mislabeled feedback

## Intended Use
- Demo and evaluation of fraud detection approaches
- Research and experimentation
- Not for production fraud blocking without further validation

## Ethical Considerations
- False positives can block legitimate users
- Model may encode biases from simulated data
- Requires human approval for all blocking actions (by design)