import datetime
import uuid


class Barcode:
    """
    A domain object representing a barcode.

    Attributes:
        id (uuid.UUID): The ID of the barcode.
        code (str): The barcode code.
        type (str): The barcode type.
        notes (str): The barcode notes.
        created_at (datetime.datetime): The date and time when the barcode was created.
    """

    def __init__(
        self,
        id_: uuid.UUID = None,
        code: str = None,
        type_: str = None,
        notes: str = None,
        created_at: datetime.datetime = None,
    ):
        self.id = id_
        self.code = code
        self.type = type_
        self.notes = notes
        self.created_at = created_at
