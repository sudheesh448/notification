from fastapi import APIRouter
from fastapi.openapi.docs import (
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
    get_redoc_html,
)
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

router = APIRouter()


def setup_open_api(app: FastAPI) -> None:
    """
    Configure custom Swagger and ReDoc documentation endpoints.
    """
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/docs/swagger", include_in_schema=False)
    async def custom_swagger_ui_html() -> HTMLResponse:
        """
        Serve the Swagger UI at /docs/swagger with custom JS and CSS paths.
        """
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - Swagger UI",
            oauth2_redirect_url=app.swagger_ui_oauth2_redirect_url,
            swagger_js_url="/static/swagger-ui-bundle.js",
            swagger_css_url="/static/swagger-ui.css",
        )
    
    @app.get(app.swagger_ui_oauth2_redirect_url, include_in_schema=False)
    async def swagger_ui_redirect() -> HTMLResponse:
        """
        Serve the Swagger OAuth2 redirect page.
        """
        return get_swagger_ui_oauth2_redirect_html()
    
    @app.get("/docs/redoc", include_in_schema=False)
    async def redoc_html() -> HTMLResponse:
        """
        Serve the ReDoc UI at /docs/redoc with a custom JS path.
        """
        return get_redoc_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - ReDoc",
            redoc_js_url="/static/redoc.standalone.js",
        )