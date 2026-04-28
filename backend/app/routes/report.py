from fastapi import APIRouter, HTTPException

from ..services import report_generator

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("/{asset_id}")
def report(asset_id: str):
    try:
        return report_generator.generate_report(asset_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Asset not found")
