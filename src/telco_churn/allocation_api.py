"""API for a single contact action with heterogeneous values and costs."""

from __future__ import annotations

from typing import Annotated

import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictBool

from .value_allocation import allocate_value

router = APIRouter(prefix="/v2/uplift", tags=["Uplift value allocation"])


class ValueRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    unit_id: Annotated[str, Field(min_length=1, max_length=128)]
    incremental_probability: Annotated[
        float,
        Field(
            ge=-1,
            le=1,
            description="Probability difference for the desired outcome: contact minus no contact.",
        ),
    ]
    outcome_value_minor: Annotated[int, Field(ge=0, le=10**9, strict=True)]
    contact_cost_minor: Annotated[int, Field(ge=0, le=10**9, strict=True)]
    eligible: StrictBool = True


class ValueAllocationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    records: Annotated[list[ValueRecord], Field(min_length=1, max_length=1000)]
    budget_minor: Annotated[int, Field(ge=0, le=10**12, strict=True)]
    max_contacts: Annotated[int, Field(ge=0, le=1000, strict=True)]
    effect_source: Annotated[str, Field(min_length=1, max_length=256)]


@router.post("/allocate", summary="Allocate supplied uplift estimates under money and contact caps")
def allocate(request: ValueAllocationRequest) -> dict:
    try:
        plan, summary = allocate_value(
            pd.DataFrame([r.model_dump() for r in request.records]),
            budget_minor=request.budget_minor,
            max_contacts=request.max_contacts,
            effect_source=request.effect_source,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {"summary": summary, "records": plan.to_dict(orient="records")}
