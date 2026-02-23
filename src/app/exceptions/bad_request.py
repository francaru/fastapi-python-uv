from typing import Any, Dict, List

from starlette.responses import JSONResponse

from app.exceptions.base import CustomHTTPException


class HttpBadRequestException(CustomHTTPException):
    """
    A custom HTTP exception class for bad requests.

    Attributes:
        message (str): The message to display in the error message.
        errors (List[Dict[str, Any]]): The list of errors to display in the error message.
    """

    def __init__(self, errors: List[Dict[str, Any]]):
        self.message = "The request is invalid."
        self.errors = errors

        super().__init__(self.message)

    def to_json_response(self) -> JSONResponse:
        """
        Convert the http exception into a serializable JSON response.

        Returns:
            JSONResponse: The resulting JSON response object.
        """

        return JSONResponse(
            status_code=400,
            content={
                "message": self.message,
                "errors": self.errors,
            },
        )
