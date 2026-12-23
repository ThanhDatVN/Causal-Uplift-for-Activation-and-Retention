# Usage

**English** | [Tiếng Việt](vi/USAGE.md)

For campaign-specific uplift estimates, see [CSV/API allocation under two budget limits](ALLOCATION_METHODS.md). For Criteo features, use the [packaged model and recorded decision](../artifacts/benchmarks/criteo_expanded_v1/MODEL_CARD.md).

## Install and start

From the repository root with Python 3.11 or 3.12:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python scripts/reproduce_benchmark.py --fetch --output runs/quick --model-dir runs/quick/model
$env:TELCO_MODEL_PATH = "runs/quick/model/champion.joblib"
python -m uvicorn telco_churn.api:app --host 127.0.0.1 --port 8000
```

On Linux/macOS, use `source .venv/bin/activate` and `export TELCO_MODEL_PATH=runs/quick/model/champion.joblib`.

Open <http://127.0.0.1:8000/planner/>. **Try the guided demo** loads eight synthetic customers. For your own data, choose **Download CSV template**, populate the required columns, then upload it. Interactive API schemas are at <http://127.0.0.1:8000/docs>.

## Plan customer contacts

1. Review row counts and schema errors after upload.
2. Set the contact fraction, spending cap, save rate, gross margin, and cooldown.
3. Inspect selected customers and reasons for skipping other records.
4. Adjust economic assumptions to inspect changes in the plan and scenario value.
5. Export the contact list, audit CSV, and evidence JSON.

The contact cap is `floor(fraction × customer count)`. A single-row input selects zero customers under the default 20% cap. Eligibility and days since last contact are inputs; use current operational records for real campaign planning.

Customer explanations describe contributions to predicted risk. What-if analysis rescores changed features; score differences are not measured intervention effects. Costs, save rate, and revenue are plan assumptions.

## Replay an export

```powershell
python -m telco_churn.replay --packet retention-draft-evidence.json --model runs/quick/model/champion.joblib
```

`MATCH` confirms that the same input and model bundle reproduce the decision fields. `MISMATCH` identifies differences requiring inspection. The packet contains input rows, assumptions, the model digest, and ranked decisions. Replay verifies a plan; it does not establish that the campaign was executed.

## Batch scoring and API

```powershell
python -m telco_churn.batch --help
```

The batch CLI accepts input, model, and output paths. For HTTP requests, use `/docs` to construct `POST /v2/campaigns/preview`. `/v2` returns `churn_risk_probability` with score scope `horizon_status: unvalidated`. The [migration guide](RISK_FIELD_MIGRATION_EN.md) describes `/v1` compatibility.

## Inspect reports

```powershell
python -m telco_churn.dashboard
```

Open <http://127.0.0.1:8050>. The Console reads saved artifacts and displays results and check status. Historical reports describe the run recorded in their manifest; write new runs to a separate directory to evaluate current code. See [deployment](DEPLOYMENT.md) for containers. Services bind to localhost by default.
