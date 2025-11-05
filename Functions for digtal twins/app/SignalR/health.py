import azure.functions as func
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def health_handler(req:func.HttpRequest) -> func.HttpResponse:
    logger.info('Health check requested')

    try:
        health_data = {
            "status": "healthy",
            "message": "Supply Chain Digital Twin Function App Running",
            "version": "2.0",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "services": {
                "iot_ingestion": "operational",
                "signalr": "operational",
                "digital_twins": "operational"
            }
        }

        return func.HttpResponse(
            json.dumps(health_data, indent=2),
            status_code=200,
            mimetype="application/json"
        )

    except Exception as e:
        logger.error(f'Health check failed: {str(e)}', exc_info=True)
        return func.HttpResponse(
            json.dumps({
                "status": "unhealthy",
                "error": str(e)
            }),
            status_code=500,
            mimetype="application/json"
        )

