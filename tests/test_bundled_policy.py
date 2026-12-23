from pathlib import Path

import pandas as pd
import pytest

from telco_churn.criteo_scoring import score_snapshot

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("folder", ["criteo_cost_aware_v1", "criteo_expanded_v1"])
def test_published_bundle_replays_example_and_retains_reference(tmp_path, folder):
    output = tmp_path / "decisions.csv"
    metadata = score_snapshot(
        ROOT / "artifacts/benchmarks" / folder,
        ROOT
        / "reports"
        / ("criteo_expanded" if folder == "criteo_expanded_v1" else "criteo_cost_aware")
        / "RESULT.json",
        ROOT / "examples/criteo_snapshot.csv",
        output,
    )
    frame = pd.read_csv(output, dtype={"unit_id": str})
    assert metadata["policy_role"] == "reference"
    assert metadata["score_kind"] == "outcome_ranking"
    assert len(frame) == 200
    assert frame.unit_id.iloc[0] == "000000"
    assert frame.loc[frame.contact == 1, "unit_id"].tolist() == ["000036", "000075", "000089"]
