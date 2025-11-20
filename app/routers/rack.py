from __future__ import annotations

from typing import Union

from fastapi import APIRouter, Depends

from app.core.firebase import get_current_user_id
from app.models.crm import RowConfigBase
from app.models.rack import CalculationResponse, RackCalculationResponse, RackSpecificationModel, RowOrder
from app.services.rack_calculator import (
    build_calculation_response,
    generate_rack_spec,
    row_config_to_order,
    spec_to_dict,
)

router = APIRouter(prefix="/rack", tags=["rack-calculation"])

RequestPayload = Union[RowOrder, RowConfigBase]


@router.post("/calculate/", response_model=RackCalculationResponse)
def calculate_rack(
    payload: RequestPayload,
    user_id: str = Depends(get_current_user_id),
) -> RackCalculationResponse:
    order = payload if isinstance(payload, RowOrder) else row_config_to_order(payload)
    spec, _, summary = generate_rack_spec(order, excel_path=f"data/out/{user_id}_spec.xlsx")
    spec_model = RackSpecificationModel(**spec_to_dict(spec))
    return RackCalculationResponse(spec=spec_model, summary_text=summary)


@router.post("/calculate/full/", response_model=CalculationResponse)
def calculate_rack_full(
    payload: RequestPayload,
    user_id: str = Depends(get_current_user_id),
) -> CalculationResponse:
    order = payload if isinstance(payload, RowOrder) else row_config_to_order(payload)
    response, _ = build_calculation_response(
        row=order,
        excel_path=f"data/out/{user_id}_spec.xlsx",
    )
    return response

