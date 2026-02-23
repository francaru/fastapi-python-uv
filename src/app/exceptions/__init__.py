from app.exceptions.bad_request import HttpBadRequestException
from app.exceptions.conflict import HttpConflictException
from app.exceptions.internal_server_error import HttpInternalServerErrorException
from app.exceptions.not_found import HttpNotFoundException

ALL_EXCEPTION_TYPES = [
    HttpNotFoundException,
    HttpBadRequestException,
    HttpConflictException,
    HttpInternalServerErrorException,
]
