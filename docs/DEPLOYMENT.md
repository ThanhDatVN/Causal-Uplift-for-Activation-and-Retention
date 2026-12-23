# Services and containers

**English** | [Tiếng Việt](vi/DEPLOYMENT.md)

## Services

| Service | Default address | Purpose |
|---|---|---|
| API / Planner | `127.0.0.1:8000` | Churn scoring, campaign preview, exports |
| Research Console | `127.0.0.1:8050` | Saved reports, sources, check status |

Run directly in the installed environment:

```powershell
$env:TELCO_MODEL_PATH = "runs/quick/model/champion.joblib"
python -m uvicorn telco_churn.api:app --host 127.0.0.1 --port 8000
```

In a separate terminal, run `python -m telco_churn.dashboard`. `TELCO_ARTIFACT_ROOT` selects the report root; `TELCO_CONSOLE_HOST` and `TELCO_CONSOLE_PORT` configure the Console.

## Docker Compose

```powershell
docker compose up --build -d
docker compose ps
python -m telco_churn.deployment_smoke --dsn "postgresql://telco:local-development-only@127.0.0.1:5432/telco_churn"
docker compose down
```

Compose starts the API, Console, and PostgreSQL for schema checks. The database uses tmpfs for the local session. Ports bind to localhost; services have no authentication layer and do not send emails, SMS, or offers automatically.

The API image uses `artifacts/models/champion.joblib`. The Console image includes a `reports/` snapshot and cited documents. Runtime uses a non-root user, read-only filesystem, and private temporary directory. Console dependencies are reduced to those needed for artifact inspection.

## Checks

`/health/ready` reports readiness for each service. Console endpoint `/api/deployment` returns the evidence snapshot's content digest. Compare digests after rebuilding or replacing artifacts to determine whether instances serve identical data.

The [historical deployment smoke](../reports/deployment/DEPLOYMENT_SMOKE.md) records 12 checks with its run time and environment. Run smoke checks after a new build to evaluate current parity, schema, and snapshot. [API performance](../reports/api/PERFORMANCE_REPORT.md) stores latency from its recorded benchmark.

[Usage](USAGE.md) covers CSV, Planner, and replay; [reproducibility](REPRODUCIBILITY.md) covers model creation from source.
