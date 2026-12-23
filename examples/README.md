# Example inputs

`criteo_snapshot.csv` contains 200 anonymized, pre-treatment feature rows from the pinned Criteo validation role, with new demonstration identifiers. Outcome, assignment and exposure columns are excluded. The identifiers contain leading zeros to demonstrate preservation during CSV scoring.

Source: [Criteo Uplift v2.1](https://huggingface.co/datasets/criteo/criteo-uplift), Diemert et al., *A Large Scale Benchmark for Uplift Modeling*, AdKDD 2018. This derived snapshot is distributed under [CC-BY-NC-SA-4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Use the [matching model and decision](../artifacts/benchmarks/criteo_cost_aware_v1/MODEL_CARD.md). It has an anonymized schema distinct from the IBM Campaign Planner.

`value_allocation.csv` and `value_allocation_request.json` are a three-customer illustrative scenario for [heterogeneous-cost allocation](../docs/ALLOCATION_METHODS.md). Their effects and economic values are constructed inputs, separate from the Criteo data.
