from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any
import logging
from datetime import datetime
from app.services.adt_service import adt_service
from app.models import DashboardResponse, DigitalTwin, TwinUpdate

logger = logging.getLogger(__name__)
router = APIRouter()

# -----------------------------------------------------------
# DASHBOARD TWINS
# -----------------------------------------------------------
@router.get("/twins", response_model=DashboardResponse)
async def get_dashboard_twins():
    try:
        twins_data = await adt_service.get_dashboard_twins()
        total_count = sum(len(twins) for twins in twins_data.values())
        return DashboardResponse(
            factories=twins_data.get("factories", []),
            shipments=twins_data.get("shipments", []),
            retailers=twins_data.get("retailers", []),
            total_count=total_count,
            last_updated=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Error retrieving dashboard twins: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------------------
# GET SINGLE TWIN
# -----------------------------------------------------------
@router.get("/twins/{twin_id}", response_model=DigitalTwin)
async def get_twin(twin_id: str):
    try:
        twin = await adt_service.get_twin(twin_id)
        if not twin:
            raise HTTPException(status_code=404, detail=f"Twin {twin_id} not found")
        return twin
    except Exception as e:
        logger.error(f"Error retrieving twin {twin_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------------------
# UPDATE TWIN + optional SignalR broadcast
# -----------------------------------------------------------
@router.post("/twins/{twin_id}/update")
async def update_twin_telemetry(
    twin_id: str,
    update_data: TwinUpdate,
    background_tasks: BackgroundTasks
):
    try:
        updated_twin = await adt_service.update_twin_properties(
            twin_id, update_data
        )

        # OPTIONAL — enable SignalR later
        background_tasks.add_task(
            broadcast_twin_update, twin_id, updated_twin.dict()
        )

        return {
            "status": "success",
            "message": f"Twin {twin_id} updated successfully",
            "twin": updated_twin
        }
    except Exception as e:
        logger.error(f"Error updating twin {twin_id}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


async def broadcast_twin_update(twin_id: str, twin_data: Dict[str, Any]):
    logger.info(f"Broadcast skipped (SignalR not integrated yet)")


# -----------------------------------------------------------
# METRICS SUMMARY
# -----------------------------------------------------------
@router.get("/metrics/summary")
async def get_dashboard_metrics():
    try:
        twins_data = await adt_service.get_dashboard_twins()
        total_factories = len(twins_data.get("factories", []))
        total_shipments = len(twins_data.get("shipments", []))
        total_retailers = len(twins_data.get("retailers", []))

        active_shipments = sum(
            1 for s in twins_data.get("shipments", [])
            if s.properties.get("status") == "in_transit"
        )

        efficiencies = [
            f.properties.get("efficiency", 0)
            for f in twins_data.get("factories", [])
        ]
        avg_factory_efficiency = round(sum(efficiencies) / len(efficiencies), 2) if efficiencies else 0

        return {
            "summary": {
                "total_factories": total_factories,
                "total_shipments": total_shipments,
                "total_retailers": total_retailers,
                "active_shipments": active_shipments,
                "avg_factory_efficiency": avg_factory_efficiency
            },
            "timestamp": datetime.utcnow()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------------------
# ADT COMPATIBLE ROUTES
# -----------------------------------------------------------
@router.get("/adt/twins/{twin_id}", response_model=DigitalTwin, tags=["adt"])
async def get_twin_compat(twin_id: str):
    twin = await adt_service.get_twin(twin_id)
    if not twin:
        raise HTTPException(status_code=404, detail=f"Twin {twin_id} not found")
    return twin


@router.get("/adt/query", tags=["adt"])
async def query_twins_get(model: str = "dtmi:supply:chain:asset;1"):
    twins_data = await adt_service.get_dashboard_twins()
    total = sum(len(v) for v in twins_data.values())
    return {
        "factories": twins_data.get("factories", []),
        "shipments": twins_data.get("shipments", []),
        "retailers": twins_data.get("retailers", []),
        "total_count": total,
        "last_updated": datetime.utcnow().isoformat() + "Z",
    }


@router.post("/adt/query", tags=["adt"])
async def query_twins_post(payload: Dict[str, Any]):
    query = payload.get("query", "")
    try:
        result = await adt_service.query_twins(query)
        return result
    except Exception as e:
        logger.error(f"ADT POST query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
