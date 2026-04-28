from fastapi import APIRouter

from ..services.cloud_status import get_cloud_status

router = APIRouter(prefix="/cloud", tags=["cloud"])


@router.get("/status")
def cloud_status():
    return get_cloud_status()
