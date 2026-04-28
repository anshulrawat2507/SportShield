from fastapi import APIRouter, HTTPException

from ..services import database_service

router = APIRouter(prefix="/graph", tags=["graph"])


@router.get("/{asset_id}")
def graph(asset_id: str):
    asset = database_service.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    detections = [d for d in database_service.list_detections() if d["asset_id"] == asset_id]
    nodes = [
        {
            "id": asset_id,
            "type": "asset",
            "data": {"label": asset["name"], "status": "Official Source"},
            "position": {"x": 80, "y": 120},
        }
    ]
    edges = []
    x = 360
    y = 40
    for idx, detection in enumerate(detections):
        node_id = detection["post_id"]
        nodes.append(
            {
                "id": node_id,
                "type": "post",
                "data": {
                    "label": f"{detection['platform']} / {detection['username']}",
                    "status": detection["authorization_status"],
                    "risk": detection["risk_category"],
                    "confidence": detection["final_confidence"],
                    "result_id": detection["result_id"],
                },
                "position": {"x": x + (idx % 3) * 260, "y": y + (idx // 3) * 140},
            }
        )
        edges.append(
            {
                "id": f"{asset_id}-{node_id}",
                "source": asset_id,
                "target": node_id,
                "label": detection["match_type"],
                "data": {"confidence": detection["final_confidence"]},
            }
        )
    return {"nodes": nodes, "edges": edges}
