# AegisClick Runbook

## Starting the Application

### Development
```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
cp .env.example .env
.venv\Scripts\python scripts/run_dualstack.py
```

### Production
```bash
export APP_ENV=production
export SECRET_KEY=<strong-unique-32+-char-secret>
export MASTER_KEY=<different-strong-secret>
export ADMIN_PASSWORD=<strong-password>
export ANALYST_PASSWORD=<strong-password>
export VIEWER_PASSWORD=<strong-password>
export DATABASE_URL=postgresql://user:pass@host:5432/db
python scripts/run_dualstack.py
```

## Health Checks
- `GET /health` → `{"status":"ok"}`
- `GET /metrics` → Prometheus metrics

## Troubleshooting
- **Port 8000 in use**: Kill the process or change PORT env var
- **Database connection failed**: Check DATABASE_URL, ensure PostgreSQL is running
- **Model not loading**: Check models/ directory has v2/bundle.joblib
- **High latency**: Check batch sizes, DB write batching, worker count

## Backup & Recovery
- SQLite: copy `data/aegis.db`
- PostgreSQL: `pg_dump`
- Models: copy `models/` directory
- Reset data: use Data & Reset page or `/api/admin/reset` endpoint

## Monitoring
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000
- Health: http://localhost:8000/health
- Metrics: http://localhost:8000/metrics