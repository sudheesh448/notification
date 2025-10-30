import asyncio
from fastapi import FastAPI
from helpers.pub_sub.consume_messages import consume_messages

# Global task holder
consume_stream_task = None


def setup_lifecycle_events(app: FastAPI) -> None:
    """
    Configure startup and shutdown event handlers for the FastAPI app.

    Parameters
    ----------
    app : FastAPI
        The FastAPI application instance.
    tasks_to_call_on_startup : Callable
        A function to be executed when the app starts.
    consume_messages : Callable
        An async function to run in the background for event consumption.

    Returns
    -------
    None
    """

    @app.on_event("startup")
    async def startup_event() -> None:
        """
        Run startup tasks and start the LXD event listener.
        """
        global consume_stream_task
        consume_stream_task = asyncio.create_task(consume_messages())

    @app.on_event("shutdown")
    async def shutdown_event() -> None:
        """
        Cancel background tasks on application shutdown.
        """
        global consume_stream_task
        if consume_stream_task:
            consume_stream_task.cancel()
