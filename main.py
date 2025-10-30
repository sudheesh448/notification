from fastapi import FastAPI
from log_config import setup_logging

from helpers.fast_api_app.exception_handlers import setup_exception_handlers
from helpers.fast_api_app.open_api_conf import setup_open_api
from helpers.fast_api_app.setup_middleware import setup_middlewares
from helpers.fast_api_app.setup_routes import setup_routers
from helpers.fast_api_app.setup_life_cycle import setup_lifecycle_events
from helpers.middlewares.auth_middleware import AuthMiddleware


app = FastAPI(docs_url=None, redoc_url=None, title="Log Manager Service")

setup_logging()
setup_exception_handlers(app)
setup_open_api(app)
setup_middlewares(app)
AuthMiddleware(app)
setup_routers(app)
setup_lifecycle_events(app)
