import azure.functions as func
import json
import logging

logger = logging.getLogger(__name__)

# Event type mappings
EVENT_MAPPINGS = {
    "microsoft.iot.telemetry": "telemetry",
    "microsoft.digitaltwins.twin.update": "twin-update"
}


def broadcast_handler(event: func.EventGridEvent, signalRMessages: func.Out[str]) -> None:
    
    try:
        event_type = (event.event_type or "").lower()
        twin_id = event.subject
        
        # Get target name from mapping
        target = EVENT_MAPPINGS.get(event_type, "unknown-event")
        
        # Parse event data
        data = event.get_json()
        if isinstance(data, str):
            data = json.loads(data)
        
        # Create SignalR message
        message = {
            "target": target,
            "arguments": [{
                "twinId": twin_id,
                "eventType": event_type,
                "data": data,
                "timestamp": event.event_time.isoformat() if hasattr(event, "event_time") else None
            }]
        }
        
        # Send to SignalR
        signalRMessages.set(json.dumps(message))
        logger.info(f"Broadcast sent: twinId={twin_id}, eventType={event_type}")
        
    except Exception as e:
        logger.error(f"Broadcast error: {e}", exc_info=True)