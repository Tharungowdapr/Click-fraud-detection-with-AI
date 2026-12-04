# AegisClick Service Level Objectives

Targets are engineering budgets for this simulator-backed demo, not production guarantees. They are
set from the committed baseline in `reports/baseline/` with headroom. Re-run `make baseline` on the
deployment hardware before promising an SLO externally.

## Measured baseline

<!-- AUTO:benchmark -->
Measured (2026-12-04, Intel64 Family 6 Model 183 Stepping 1, GenuineIntel, 24 cores, RAM unknown): in-process single-event p50 21 ms, p95 139 ms, p99 151 ms; single-worker HTTP ingest 928 events/s; batched (1000) 2,171 events/s. Simulated traffic; source `reports/benchmark.json`.
<!-- /AUTO -->

<!-- AUTO:evaluation -->
Measured (2026-12-04, Intel64 Family 6 Model 183 Stepping 1, GenuineIntel, 24 cores, RAM unknown) on 8,279 held-out simulated rows (model `v2`): ensemble PR-AUC 0.9899, F1 0.9491; full-system flag precision 0.9978, recall 0.8855, FPR 0.0004. Source `reports/metrics.json`.
<!-- /AUTO -->

## Latency and throughput

| Objective | Target | Baseline basis |
|---|---|---|
| In-process single-event p50 | < 25 ms | measured 20.6 ms |
| In-process single-event p95 | < 40 ms | measured 139.4 ms |
| In-process single-event p99 | < 60 ms | measured 150.6 ms |
| Single-worker HTTP ingest | > 800 events/s | measured 928 events/s |
| Full-system replay (batch 200, persistence on) | > 300 events/s | measured 296.5 events/s |

Latency is measured by `python -m aegis.evaluation.benchmark` on the same host; numbers vary with CPU,
model version and optional backends.

## Quality

| Objective | Target | Baseline basis |
|---|---|---|
| Full-system flag precision | > 0.95 | measured 0.9978 |
| Full-system flag recall | > 0.80 | measured 0.8855 |
| Full-system false-positive rate | < 0.002 | measured 0.000448 |
| Ensemble PR-AUC (held-out simulated test) | > 0.95 | measured 0.9899 |

These are simulator-only measurements. They are not production accuracy claims.

## Availability and reliability (aspirational)

These objectives are not yet backed by a committed measurement; they are operational intentions.

- Availability: 99.9% monthly, measured by `/health` probes every 30 s (aspirational).
- Drift detection: PSI alert within 5 minutes of an injected shift (aspirational; no committed test yet).
- Recovery after retrain: within 10 minutes (aspirational).
- WebSocket reconnection: within 30 seconds (aspirational).

## Data retention (policy)

- Events: 7 days by default (configurable).
- Alerts: 30 days.
- Incidents: 90 days.
- Audit log: retained indefinitely unless an admin explicitly clears it.

## Alert thresholds

- p95 latency > 40 ms (5-minute window) for the in-process benchmark profile; production HTTP p95 has its own budget.
- Error rate > 1% (5-minute window).
- PSI drift > 0.25.
- Queue lag > 1,000 events.
- Database connection failures.

Prometheus rules implementing these thresholds are a roadmap item (T8); until then this table is the
reference for dashboard and alert configuration.
