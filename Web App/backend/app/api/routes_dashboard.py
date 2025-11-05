from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from typing import List, Dict, Any
import logging
from datetime import datetime

from app.services.adt_service import adt_service
from app.models import DashboardResponse, DigitalTwin, TwinUpdate

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/twins", response_model=DashboardResponse)
async def get_dashboard_twins():
    """
    Retrieve all supply chain entities for dashboard display.
    
    Returns organized data for factories, shipments, and retailers
    with telemetry information and current status.
    """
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
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve dashboard data: {str(e)}"
        )

@router.get("/twins/{twin_id}", response_model=DigitalTwin)
async def get_twin(twin_id: str):
    """Retrieve a specific digital twin by ID."""
    try:
        twin = await adt_service.get_twin(twin_id)
        if not twin:
            raise HTTPException(
                status_code=404,
                detail=f"Digital twin {twin_id} not found"
            )
        return twin
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving twin {twin_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve twin: {str(e)}"
        )

@router.post("/twins/{twin_id}/update")
async def update_twin_telemetry(
    twin_id: str,
    update_data: TwinUpdate,
    background_tasks: BackgroundTasks
):
    """
    Update twin telemetry data and properties.
    
    This endpoint updates the digital twin and triggers
    real-time notifications to connected clients.
    """
    try:
        updated_twin = await adt_service.update_twin_properties(
            twin_id, 
            update_data
        )
        
        # Add background task for real-time notifications
        background_tasks.add_task(
            broadcast_twin_update,
            twin_id,
            updated_twin.dict()
        )
        
        return {
            "status": "success",
            "message": f"Twin {twin_id} updated successfully",
            "twin": updated_twin
        }
    except Exception as e:
        logger.error(f"Error updating twin {twin_id}: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Failed to update twin: {str(e)}"
        )

@router.get("/metrics/summary")
async def get_dashboard_metrics():
    """Get aggregated metrics for the dashboard overview."""
    try:
        twins_data = await adt_service.get_dashboard_twins()
        
        # Calculate summary metrics
        total_factories = len(twins_data.get("factories", []))
        total_shipments = len(twins_data.get("shipments", []))
        total_retailers = len(twins_data.get("retailers", []))
        
        # Calculate operational metrics
        active_shipments = sum(
            1 for shipment in twins_data.get("shipments", [])
            if shipment.properties.get("status") == "in_transit"
        )
        
        avg_factory_efficiency = 0
        if twins_data.get("factories"):
            efficiencies = [
                f.properties.get("efficiency", 0) 
                for f in twins_data.get("factories", [])
            ]
            avg_factory_efficiency = sum(efficiencies) / len(efficiencies)
        
        return {
            "summary": {
                "total_factories": total_factories,
                "total_shipments": total_shipments,
                "total_retailers": total_retailers,
                "active_shipments": active_shipments,
                "avg_factory_efficiency": round(avg_factory_efficiency, 2)
            },
            "timestamp": datetime.utcnow()
        }
    except Exception as e:
        logger.error(f"Error calculating dashboard metrics: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to calculate metrics: {str(e)}"
        )

async def broadcast_twin_update(twin_id: str, twin_data: Dict[str, Any]):
    """Background task to broadcast twin updates via SignalR."""
    try:
        from app.services.signalr_service import signalr_service
        await signalr_service.broadcast_twin_update(twin_id, twin_data)
        logger.info(f"Broadcasted update for twin {twin_id}")
    except Exception as e:
        logger.error(f"Failed to broadcast twin update: {str(e)}")