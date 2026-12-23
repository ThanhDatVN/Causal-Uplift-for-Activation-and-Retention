import json

import numpy as np
import pandas as pd

from telco_churn import cost_aware_benchmark as base
from telco_churn import criteo_expanded as expanded
from telco_churn.criteo_data import FEATURES, sha256
from telco_churn.criteo_expanded_data import expanded_roles


def test_x_learner_weighting_favors_control_imputation_when_treatment_is_large():
    class Constant:
        def __init__(self, value):
            self.value = value

        def predict(self, frame):
            return np.full(len(frame), self.value)

    bundle = {
        "working_propensity": 0.8,
        "expanded_models": {"x_catboost": [{0: Constant(-0.2), 1: Constant(0.4)}]},
    }
    features = pd.DataFrame(np.zeros((3, 12), dtype="float32"), columns=FEATURES)
    scores = expanded.predict_scores(bundle, features, families=("x_catboost",))
    assert set(scores) == {"x_catboost"}
    np.testing.assert_allclose(scores["x_catboost"], -0.08, atol=1e-15)


def test_fresh_confirmation_excludes_every_previously_used_role():
    frame = pd.DataFrame(np.random.default_rng(61).normal(size=(10000, 12)), columns=FEATURES)
    roles, groups, original = expanded_roles(frame)
    assert set(roles) == {"train", "validation", "confirmation", "quarantined"}
    assert (original[roles == "confirmation"] == "excluded").all()
    assert (roles[original == "train"] == "train").all()
    assert (roles[original == "validation"] == "validation").all()
    assert (roles[original == "confirmation"] == "quarantined").all()
    shuffled = frame.sample(frac=1, random_state=9)
    other_roles, other_groups, _ = expanded_roles(shuffled)
    by_group = dict(zip(groups, roles, strict=True))
    assert other_roles.tolist() == [by_group[g] for g in other_groups]


def test_expanded_train_and_fresh_confirmation(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    rng = np.random.default_rng(16)
    hashes = {}
    for i, (role, n) in enumerate((("train", 900), ("validation", 300), ("confirmation", 300))):
        frame = pd.DataFrame(rng.normal(size=(n, 12)).astype("float32"), columns=FEATURES)
        frame["treatment"] = rng.binomial(1, 0.7, n)
        frame["conversion"] = rng.binomial(1, 0.2 + 0.1 * frame.treatment * (frame.f0 > 0), n)
        frame["visit"] = rng.binomial(1, 0.4, n)
        frame["unit_id"] = np.arange(n) + i * 10_000
        frame["feature_group"] = frame.unit_id
        frame.to_parquet(data / f"{role}.parquet", index=False)
        hashes[role] = sha256(data / f"{role}.parquet")
    (data / "MANIFEST.json").write_text(json.dumps({"role_file_sha256": hashes}))
    original_tree, original_classify, original_regress = (
        base.tree,
        expanded.classifier,
        expanded.regressor,
    )
    monkeypatch.setattr(base, "SEEDS", (20261223,))
    monkeypatch.setattr(
        base, "tree", lambda seed, device, iterations=400: original_tree(seed, device, 4)
    )

    def tiny_classifier(seed, device):
        model = original_classify(seed, device)
        return model.set_params(iterations=4)

    def tiny_regressor(seed, device):
        model = original_regress(seed, device)
        return model.set_params(iterations=4)

    monkeypatch.setattr(expanded, "classifier", tiny_classifier)
    monkeypatch.setattr(expanded, "regressor", tiny_regressor)
    read_parquet = pd.read_parquet
    reads = []

    def guarded(path, *args, **kwargs):
        reads.append(path.name)
        return read_parquet(path, *args, **kwargs)

    monkeypatch.setattr(pd, "read_parquet", guarded)
    selection = expanded.train_select(data, tmp_path / "frozen", "CPU")
    assert "confirmation.parquet" not in reads
    assert len(selection["validation_grid"]) == 54
    assert set(selection["dependency_sha256"]) == set(expanded.source_hashes())
    result = expanded.confirm(data, tmp_path / "frozen", tmp_path / "confirm")
    assert reads[-1] == "confirmation.parquet"
    assert result["confirmation_units"] == 300
    secondary = json.loads((tmp_path / "confirm/SECONDARY_VISIT.json").read_text())
    assert secondary["affects_primary_decision"] is False
