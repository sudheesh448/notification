import os
import re
from fastapi import Request,FastAPI
from fastapi.responses import JSONResponse
from httpx import AsyncClient, HTTPError
from fastapi import status
from helpers.env_variables import AUTHENTICATION_IDENTITY_MANAGEMENT,X_APIKey,X_ServiceName
from helpers.middlewares.un_auth_end_points import skip_patterns
from helpers.debug.debug_print import debug_print

DEBUG =False


            
class AuthMiddleware:
    """
    Class-based authentication middleware for FastAPI.

    It verifies the request's Authorization token by calling
    the identity management service. It also skips paths defined
    in `skip_patterns`.
    """

    def __init__(self, app: FastAPI):
        self.app = app
        self.app.middleware("http")(self.middleware)
        self.print_log("AuthMiddleware initialized.", level="green", bold=True)

    async def middleware(self, request: Request, call_next):
        request_path = request.url.path.rstrip("/")
        self.print_log(f"Incoming request: {request_path}", level="cyan")

        if any(re.match(pattern, request_path) for pattern in skip_patterns):
            self.print_log(f"Skipping auth for path: {request_path}", level="magenta")
            return await call_next(request)
        
        if not self._is_route_found(request_path):
            self.print_log(f"Route not found: {request_path}", level="red", bold=True)
            return JSONResponse(
                content={"ok": False, "message": "Endpoint not found.", "details": None},
                status_code=status.HTTP_404_NOT_FOUND,
            )
        
        auth_header = request.headers.get("Authorization")
        self.print_log(f"Missing Authorization header for path: {request_path}", level="red", bold=True)
        if not auth_header:
            return JSONResponse(
                content={"ok": False, "message": "Authentication token is missing.", "details": None},
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        
        token = auth_header.split(" ")[-1]
        self.print_log(f"Authorization token found for path: {request_path}", level="yellow")
        return await self._verify_token(request, token, call_next)
        

    def _is_route_found(self, request_path: str) -> bool:
        """
        Check if request_path matches any registered route in the app.
        Supports dynamic route patterns.
        """
        for route in self.app.routes:
            route_path = route.path.rstrip("/")
            dynamic_pattern = re.sub(r'{(\w+)}', r'[\\w-]+', route_path)
            dynamic_pattern = f"^{dynamic_pattern}$"

            if re.match(dynamic_pattern, request_path) or route_path == request_path:
                self.print_log(f"Matched route: {route_path} for request: {request_path}", level="green")
                return True
        return False
    

    async def _verify_token(self, request: Request, token: str, call_next):
        """
        Call identity management service to verify the token.
        """
        self.print_log("Verifying token...", level="blue")
        headers = {
            "Content-Type": "application/json",
            "X-APIKey": X_APIKey,
            "X-ServiceName": X_ServiceName,
        }

        async with AsyncClient(verify=False) as client:
            try:
                response = await client.post(
                    AUTHENTICATION_IDENTITY_MANAGEMENT,
                    headers=headers,
                    json={"access_token": token},
                )
                self.print_log(f"Identity service responded with status: {response.status_code}", level="blue")
                if response.status_code != 200:
                    self.print_log("Token verification failed", level="red", bold=True)
                    return JSONResponse(
                        content={"ok": False, "message": "Failed to verify access token.", "details": None},
                        status_code=status.HTTP_401_UNAUTHORIZED,
                    )

                data = response.json()
                if not data.get("ok"):
                    self.print_log("Invalid identity service response", level="red", bold=True)
                    return JSONResponse(
                        content={"ok": False, "message": "Invalid response format: user_id or user_role missing", "details": None},
                        status_code=status.HTTP_401_UNAUTHORIZED,
                    )

                details = data.get("details", {})
                request.state.user_id = details.get("user_id")
                request.state.user_role = details.get("user_role")
                request.state.username = details.get("username")
                self.print_log(f"Token verified successfully for user: {request.state.username}", level="green", bold=True)

                return await call_next(request)

            except HTTPError:
                self.print_log("HTTPError occurred while verifying token", level="red", bold=True)
                return JSONResponse(
                    content={"ok": False, "message": "Something bad happened, please try again.", "details": None},
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            

    def print_log(self, message: str, level: str = "yellow", bold: bool = False) -> None:
        """Print debug logs if DEBUG is enabled."""
        if DEBUG:
            debug_print(message, color=level, bold=bold)