import numpy as np
import pandas as pd
import pytest

from telco_churn import cost_aware_benchmark as benchmark
from telco_churn.cost_aware_benchmark import decisions, net_value, threshold_grid
from telco_churn.criteo_data import FEATURES, sha256


def test_frozen_threshold_preserves_ties_and_does_not_fill_a_quota():
    scores = np.array([0.1] * 80 + [0.9] * 20)
    rule = threshold_grid(scores)[-1]
    assert rule["target_share"] == 0.15
    assert decisions(scores, rule["threshold"]).sum() == 0
    assert decisions(np.array([0.91, 0.9, 0.89]), rule["threshold"]).tolist() == [1, 0, 0]
    assert decisions(scores, None).sum() == 0


def test_net_value_is_per_eligible_customer_and_includes_cost():
    a = np.array([1, 1, 0, 0])
    y = np.array([1, 1, 0, 1])
    policy = np.array([1, 0, 1, 0])
    assert net_value(a, y, policy, 0.1) == pytest.approx(0.45)


def test_train_freeze_confirm_and_reject_changed_bundle(tmp_path, monkeypatch):
    import json

    rng = np.random.default_rng(91)
    data = tmp_path / "data"
    data.mkdir()
    hashes = {}
    for i, (role, n) in enumerate((("train", 1500), ("validation", 500), ("confirmation", 500))):
        frame = pd.DataFrame(rng.normal(size=(n, 12)).astype("float32"), columns=FEATURES)
        frame["treatment"] = rng.binomial(1, 0.7, n)
        frame["conversion"] = rng.binomial(1, 0.2 + 0.1 * frame.treatment * (frame.f0 > 0), n)
        frame["unit_id"] = np.arange(n) + i * 10_000
        frame["feature_group"] = frame.unit_id
        frame.to_parquet(data / f"{role}.parquet", index=False)
        hashes[role] = sha256(data / f"{role}.parquet")
    (data / "MANIFEST.json").write_text(json.dumps({"role_file_sha256": hashes}))
    original_tree = benchmark.tree
    monkeypatch.setattr(benchmark, "SEEDS", (20261223,))
    monkeypatch.setattr(
        benchmark, "tree", lambda seed, device, iterations=400: original_tree(seed, device, 4)
    )
    read_parquet = pd.read_parquet
    opened = []

    def guarded_read(path, *args, **kwargs):
        opened.append(path.name)
        return read_parquet(path, *args, **kwargs)

    monkeypatch.setattr(pd, "read_parquet", guarded_read)
    selection = benchmark.train_select(data, tmp_path / "frozen")
    assert opened == ["train.parquet", "validation.parquet"]
    assert selection["confirmation_opened"] is False
    result = benchmark.confirm(data, tmp_path / "frozen", tmp_path / "confirmation")
    assert opened[-1] == "confirmation.parquet"
    assert result["confirmation_units"] == 500
    assert set(result["primary_contrasts"]) == {"reference", "no_contact"}
    with (tmp_path / "frozen/policy_bundle.joblib").open("ab") as stream:
        stream.write(b"changed")
    with pytest.raises(ValueError, match="model differs"):
        benchmark.confirm(data, tmp_path / "frozen", tmp_path / "changed")
