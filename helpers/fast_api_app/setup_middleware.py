from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware



def setup_middlewares(app: FastAPI) -> None:
    """
    Configure authentication and CORS middlewares for the FastAPI app.

    Parameters
    ----------
    app : FastAPI
        The FastAPI application instance where middlewares will be added.
    auth_middleware : Callable
        A custom authentication middleware function.

    Returns
    -------
    None
    """
    origins = ["*"]
    # Register CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )