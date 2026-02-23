import datetime
from typing import List

from app.api import dtos
from app.mapping import barcodes, pagination
from app.services.biz_objects import Product


def from_create_dto(product: dtos.ProductCreate) -> Product:
    """
    Creates a new product domain object from the given product creation DTO.

    Args:
        product (dtos.ProductCreate): The product creation DTO.

    Returns:
        Product: The created product domain object.
    """

    now = datetime.datetime.now().astimezone(datetime.timezone.utc)

    return Product(
        external_ref=product.external_ref,
        sku=product.sku,
        name=product.name,
        created_at=now,
    )


def to_dto(product: Product, detailed: bool) -> dtos.Product | dtos.ProductDetail:
    """
    Creates a new product DTO from a given product domain object.

    Args:
        product (Product): The product domain object.
        detailed (bool): Whether to return a product detail DTO.

    Returns:
        Union[dtos.Product, dtos.ProductDetail]: The created product DTO.
    """

    common_args = dict(
        sku=product.sku,
        external_ref=product.external_ref,
        name=product.name,
        on_hand_stock=product.on_hand_stock,
        created_at=product.created_at.astimezone(datetime.timezone.utc),
    )

    return (
        dtos.Product(**common_args)
        if not detailed
        else dtos.ProductDetail(
            **common_args, barcodes=[barcodes.to_dto(barcode) for barcode in product.barcodes]
        )
    )


def to_list_dto(products: List[Product], page: int, size: int, total: int) -> dtos.ProductList:
    return dtos.ProductList(
        data=[to_dto(product, False) for product in products],
        pagination=pagination.to_dto(page, size, total),
    )
