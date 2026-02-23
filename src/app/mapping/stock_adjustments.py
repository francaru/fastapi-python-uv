import datetime
from typing import List

from app.api import dtos
from app.mapping import pagination
from app.services.biz_objects import StockAdjustment


def from_create_dto(stock_adjustment: dtos.StockAdjustmentCreate) -> StockAdjustment:
    """
    Creates a new stock adjustment domain object from the given stock adjustment creation DTO.

    Args:
        stock_adjustment (dtos.StockAdjustmentCreate): The stock adjustment creation DTO.

    Returns:
        StockAdjustment: The created stock adjustment domain object.
    """

    now = datetime.datetime.now().astimezone(datetime.timezone.utc)

    return StockAdjustment(
        delta=stock_adjustment.delta,
        reason=stock_adjustment.reason,
        created_at=now,
    )


def to_dto(stock_adjustment: StockAdjustment) -> dtos.StockAdjustment:
    """
    Creates a new stock adjustment DTO from a given stock adjustment domain object.

    Args:
        stock_adjustment (StockAdjustment): The stock adjustment domain object.

    Returns:
        dtos.StockAdjustment: The created stock adjustment DTO.
    """

    return dtos.StockAdjustment(
        id=str(stock_adjustment.id),
        product_sku=stock_adjustment.product_sku,
        delta=stock_adjustment.delta,
        reason=stock_adjustment.reason,
        created_at=stock_adjustment.created_at.astimezone(datetime.timezone.utc),
    )


def to_list_dto(
    stock_adjustments: List[StockAdjustment], page: int, size: int, total: int
) -> dtos.StockAdjustmentList:
    return dtos.StockAdjustmentList(
        data=[to_dto(stock_adjustment) for stock_adjustment in stock_adjustments],
        pagination=pagination.to_dto(page, size, total),
    )
