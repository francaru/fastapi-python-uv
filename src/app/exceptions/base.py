from abc import ABC, abstractmethod

from fastapi.responses import JSONResponse


class CustomHTTPException(Exception, ABC):
    """A custom HTTP exception class."""

    @abstractmethod
    def to_json_response(self) -> JSONResponse:
        """
        Convert the http exception into a serializable JSON response.

        Returns:
            JSONResponse: The resulting JSON response object.
        """
