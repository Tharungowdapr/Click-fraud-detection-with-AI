# AegisClick Product

## Problem
Ad click fraud wastes advertiser budgets and distorts campaign analytics. Analysts need to triage suspicious traffic quickly, understand why a click was flagged, and take reversible actions with audit trails.

## Personas
- **Fraud Analyst**: Triages alerts/incidents, investigates users, blocks entities. Needs clear reasons and evidence.
- **Ad Operations / Campaign Manager**: Monitors wasted spend per campaign, trends, estimated savings.
- **Security/Platform Lead**: Runs the system safely. Needs SLOs, drift alerts, audit trails, RBAC.
- **Advertiser/Finance**: Trusts the numbers. Needs evidence per decision, appeal workflow.

## Jobs to Be Done
1. Triage suspicious traffic quickly and block with confidence
2. Stop wasted spend without hurting reach
3. Run the system safely with model drift and outage visibility
4. Trust the numbers with evidence per decision

## Success Metrics
- North star: invalid click spend prevented per 1,000 clicks, net of legitimate clicks wrongly blocked
- Quality: precision of blocks, recall at fixed FPR (0.1%, 1%), calibration error, analyst override rate
- Efficiency: median time to triage an incident, alerts per incident, analyst actions per hour
- Reliability: p95 decision latency, error rate, availability SLO, drift detection delay
- Trust: share of decisions with readable reason, appeal rate, appeal reversal rate

## Non-Goals
- Not a real-time bidding platform
- Not a customer-facing ad network
- Not a replacement for platform-level fraud detection (Google Ads, etc.)

## Risks
- False positives blocking legitimate users
- Model drift degrading detection over time
- Data quality issues in feature pipeline
- Single-worker bottleneck for high throughput

## Rollout Plan
1. Local demo (current) — SQLite, in-memory bus, single worker
2. Staging — PostgreSQL, Redis, multi-worker
3. Production — Kafka, Kubernetes, monitoring, alerting