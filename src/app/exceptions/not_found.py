from starlette.responses import JSONResponse

from app.exceptions.base import CustomHTTPException
from app.exceptions.error_codes import NotFoundErrorCodes


class HttpNotFoundException(CustomHTTPException):
    """
    A custom HTTP exception class for conflicts.

    Attributes:
        message (str): The message to display in the error message.
        error_code (NotFoundErrorCodes): The error code to display in the error message.
    """

    def __init__(self, error_code: NotFoundErrorCodes):
        self.message = "The selected resource could not be found."
        self.error_code = error_code

        super().__init__(self.message)

    def to_json_response(self) -> JSONResponse:
        """
        Convert the http exception into a serializable JSON response.

        Returns:
            JSONResponse: The resulting JSON response object.
        """

        return JSONResponse(
            status_code=404,
            content={
                "message": self.message,
                "error_code": self.error_code.value,
            },
        )
