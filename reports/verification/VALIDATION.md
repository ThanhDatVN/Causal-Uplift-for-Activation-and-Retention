# Validation: 23 December 2026

| Check | Result |
|---|---|
| Ruff lint and formatting | PASS |
| Relative Markdown links | PASS |
| Dependency consistency (`pip check`) | PASS |
| Test results, latest result per unique case | 663 passed; 0 unresolved failures |
| Chrome desktop/mobile on newly reproduced model | 10 checks passed; no JavaScript page errors |
| IBM quick reproduction | Completed; Logistic champion; smoke search budget |
| Sensitivity source/output hashes against staged Git blobs | Match |

The full test run passed 660 cases and exposed one service-dependency error in the explanation API. After correction, 39 regression cases passed, including the failing API case and new regression coverage. Later results replace earlier results for the same case; this table aggregates unique cases across those runs. The historical `locked_environment` check is excluded from this normal dependency-range installation.

The quick IBM run verifies the smaller smoke protocol. The archived full benchmark remains the quantitative comparator in [the full reproduction comparison](FULL_BENCHMARK_COMPARISON.md). Chrome checks used the bundle from the new quick run, including export and deterministic replay.

[Machine-readable validation](VALIDATION.json) records versions, run counts, quick metrics and model/input digests. [Browser result](BROWSER_RESULT.json) lists the ten checks. [Sensitivity manifest](../decision_sensitivity/RUN_MANIFEST.json) identifies the experiment source, protocol and outputs.
