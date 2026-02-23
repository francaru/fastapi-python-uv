import uuid

from starlette.responses import JSONResponse

from app.exceptions.base import CustomHTTPException


class HttpInternalServerErrorException(CustomHTTPException):
    """
    A custom HTTP exception class for conflicts.

    Attributes:
        message (str): The message to display in the error message.
        error_reference (str): The error reference to display in the error message.
    """

    def __init__(self, error_reference: uuid.UUID):
        self.message = "An error occurred on the server side."
        self.error_reference = error_reference

        super().__init__(self.message)

    def to_json_response(self) -> JSONResponse:
        """
        Convert the http exception into a serializable JSON response.

        Returns:
            JSONResponse: The resulting JSON response object.
        """

        return JSONResponse(
            status_code=500,
            content={
                "message": self.message,
                "error_reference": str(self.error_reference),
            },
        )
