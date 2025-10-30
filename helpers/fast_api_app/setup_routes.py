from fastapi import FastAPI
from APIs.root import root_router


def setup_routers(app: FastAPI) -> None:
    """
    Configure and include all API routers in the FastAPI application.

    Parameters
    ----------
    app : FastAPI
        The FastAPI application instance where routers will be included.

    Returns
    -------
    None
    """

    app.include_router(root_router)