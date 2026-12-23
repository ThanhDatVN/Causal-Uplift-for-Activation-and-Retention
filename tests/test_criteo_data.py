import numpy as np
import pandas as pd
import pytest

from telco_churn.criteo_data import FEATURES, feature_roles


def test_feature_group_roles_survive_order_and_chunk_boundaries():
    frame = pd.DataFrame(np.random.default_rng(17).normal(size=(1000, 12)), columns=FEATURES)
    roles, groups = feature_roles(frame)
    repeated = pd.concat([frame.iloc[700:], frame.iloc[:700], frame.iloc[700:]])
    repeated_roles, repeated_groups = feature_roles(repeated)
    lookup = dict(zip(groups, roles, strict=True))
    assert repeated_roles.tolist() == [lookup[g] for g in repeated_groups]
    assert set(roles) == {"train", "validation", "confirmation", "excluded"}


def test_signed_zero_is_same_group_and_labels_cannot_enter_hash():
    frame = pd.DataFrame(np.zeros((2, 12)), columns=FEATURES)
    frame.iloc[1, 0] = -0.0
    roles, groups = feature_roles(frame)
    assert groups[0] == groups[1]
    assert roles[0] == roles[1]
    with pytest.raises(ValueError, match="exactly"):
        feature_roles(frame.assign(conversion=[0, 1]))
