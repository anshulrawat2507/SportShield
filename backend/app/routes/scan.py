from fastapi import APIRouter, HTTPException

from ..models.schemas import ScanRequest
from ..services import database_service, scanner

router = APIRouter(prefix="/scan", tags=["scan"])


@router.post("/run")
def run_scan(request: ScanRequest = ScanRequest()):
    return scanner.run_simulated_scan(generate_seed=request.generate_seed)


@router.get("/results")
def results():
    return database_service.list_detections()


@router.get("/results/{result_id}")
def result_detail(result_id: str):
    result = database_service.get_detection(result_id)
    if not result:
        raise HTTPException(status_code=404, detail="Detection not found")
    return result
