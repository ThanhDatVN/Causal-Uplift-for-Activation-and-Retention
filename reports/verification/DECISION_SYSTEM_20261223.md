# Decision-system verification

- Full local suite: **689 passed**, one historical environment-lock check excluded, 448.46 seconds. The check uses `pytest -m "not locked_environment"` on Python 3.12.16.
- Latest focused regressions: **23 passed** across dashboard, heterogeneous-cost allocation and published model replay.
- Ruff lint/format and Markdown/source document-reference checks passed.
- Headless Chrome rendered both frozen Criteo studies and all eight development recipes, with no JavaScript or section errors. The same console check is included in the Chromium CI job alongside the existing Campaign Planner smoke test.
- Both confirmation report manifests matched their artifact bytes. CPU replay of both published bundles preserved leading-zero IDs and retained the reference under `NO_PROMOTION`.

The [allocation example](value_allocation_example.csv) spends exactly 5,000 minor units and selects 0002/0003, with estimated net 17,000 and solver gap zero. [Metadata](value_allocation_example.json) records input, output and source digests. These are constructed inputs for functional verification, not campaign outcomes.

Synthetic capacity checks at 1,000 and 5,000 rows returned feasible, solver-reported optimal plans with zero gap. Observed times were 0.33 and 3.77 seconds in the recorded local environment; these are not general latency guarantees.

[Machine-readable verification](DECISION_SYSTEM_20261223.json) records versions, source hashes and scale-fixture parameters. Scientific results and assumptions remain in the separate [initial](../criteo_cost_aware/REPORT.md) and [expanded](../criteo_expanded/REPORT.md) Criteo reports; both retain `NO_PROMOTION`.
