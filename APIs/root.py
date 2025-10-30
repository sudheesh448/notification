from fastapi import (
    APIRouter
)
from fastapi import status as fa_status

root_router = APIRouter()


@root_router.get("/", tags=["Root"],status_code=fa_status.HTTP_200_OK)
def root_endpoint() -> dict:
    """This function will serve as the root API endpoint for the service, providing
    information about the different API endpoints exposed by the service.
    """
    return {
        "ok": True,
        "message": "Log manager service is online.",
        "details": {
            "public": {
                "root": "/",
                "Log manager service is online.": {
                }
            }
        }
    }