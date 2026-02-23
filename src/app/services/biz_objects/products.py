import datetime
from typing import List

from app.services.biz_objects import Barcode


class Product:
    """
    A domain object representing a product.

    Attributes:
        external_ref (str): The external reference of the product.
        sku (str): The sku of the product.
        name (str): The name of the product.
        on_hand_stock (int): The amount of stock of the product.
        created_at (datetime.datetime): The date and time the product was created.
        barcodes (List[Barcode]): The list of barcodes associated with the product.
    """

    def __init__(
        self,
        external_ref: str = None,
        sku: str = None,
        name: str = None,
        on_hand_stock: int = None,
        created_at: datetime.datetime = None,
        barcodes: List[Barcode] = None,
    ):
        self.external_ref = external_ref
        self.sku = sku
        self.name = name
        self.on_hand_stock = on_hand_stock
        self.created_at = created_at
        self.barcodes = barcodes
