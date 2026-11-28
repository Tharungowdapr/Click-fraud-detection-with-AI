# AegisClick Service Level Objectives

## Availability
- Target: 99.9% uptime (monthly)
- Measurement: health endpoint checks every 30s

## Latency
- p50 decision latency: < 50ms (in-process)
- p95 decision latency: < 200ms (in-process)
- p99 decision latency: < 500ms (in-process)
- HTTP ingest: > 100 events/s single worker

## Quality
- Flag precision: > 0.95
- Recall at 1% FPR: > 0.80
- False positive rate: < 0.001

## Reliability
- Drift detection delay: < 5 minutes after injected shift
- Recovery after retrain: < 10 minutes
- WebSocket reconnection: < 30 seconds

## Data
- Event retention: 7 days (configurable)
- Alert retention: 30 days
- Incident retention: 90 days
- Audit log: indefinite

## Monitoring Alerts
- p95 latency > 200ms (5 min window)
- Error rate > 1% (5 min window)
- PSI drift > 0.25
- Queue lag > 1000 events
- Database connection failures