import logging
from fastapi import Request, status as fa_status,FastAPI
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

error_logger = logging.getLogger("error_logger")


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handle request validation errors and return a standardized JSON response.

    Parameters
    ----------
    request : Request
        The HTTP request that triggered the validation error.
    exc : RequestValidationError
        The validation error instance.

    Returns
    -------
    JSONResponse
        A JSON response containing validation error details.
    """
    error_details = []
    for error in exc.errors():
        error_detail = {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
        error_details.append(error_detail)

    return JSONResponse(
        content={
            "ok": False,
            "message": "The HTTP request has failed validation checks.",
            "details": {"errors": error_details},
        },
        status_code=fa_status.HTTP_400_BAD_REQUEST,
    )


async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """
    Handle HTTP exceptions raised inside the application and return a custom JSON response.

    Parameters
    ----------
    request : Request
        The HTTP request that triggered the exception.
    exc : StarletteHTTPException
        The HTTP exception instance.

    Returns
    -------
    JSONResponse
        A JSON response with the status code and details from the exception.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "ok": False,
            "message": "An HTTP error occurred.",
            "details": exc.detail if isinstance(exc.detail, dict) else {"error": exc.detail},
        },
    )



def setup_exception_handlers(app: FastAPI) -> None:
    """
    Register all custom exception handlers with the FastAPI application.

    Parameters
    ----------
    app : FastAPI
        The FastAPI application instance where exception handlers will be registered.

    Returns
    -------
    None
    """
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(StarletteHTTPException, handle_http_exception)