import azure.functions as func
import json
from modules.telemetry_processor import TelemetryProcessor

def process_telemetry_handler(req: func.HttpRequest) -> func.HttpResponse:
    """Process telemetry data endpoint."""
    try:
        data = req.get_json()
        device_id = data.get('device_id', 'CM44210')
        telemetry = data.get('telemetry', {})
        processor = TelemetryProcessor()
        result = processor.process_simple(device_id, telemetry)
        return func.HttpResponse(
            json.dumps({"success": True, "result": result}),
            status_code=200,
            mimetype="application/json"
        )
    except Exception as e:
        return func.HttpResponse(
            json.dumps({"success": False, "error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )