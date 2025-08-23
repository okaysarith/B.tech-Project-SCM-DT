import azure.functions as func
import json
import logging
from modules.config import SimpleConfig
from modules.telemetry_processor import TelemetryProcessor

app = func.FunctionApp()

@app.function_name(name="Health")
@app.route(route="health", methods=["GET"])
def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """Health check"""
    logging.info('Health check')
    
    return func.HttpResponse(
        json.dumps({
            "status": "healthy",
            "message": "Supply Chain Function App Running",
            "version": "simple"
        }),
        status_code=200,
        mimetype="application/json"
    )  # ✅ FIXED: Added missing closing parenthesis

@app.function_name(name="ProcessTelemetry")
@app.route(route="process", methods=["POST"])
def process_telemetry(req: func.HttpRequest) -> func.HttpResponse:
    """Process telemetry data"""
    logging.info('Processing telemetry')
    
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
        )  # ✅ FIXED: Added missing closing parenthesis
        
    except Exception as e:
        logging.error(f'Error: {str(e)}')
        return func.HttpResponse(
            json.dumps({"success": False, "error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )  # ✅ FIXED: Added missing closing parenthesis

@app.function_name(name="ProcessSupplyChainTelemetry")
@app.event_grid_trigger(arg_name="event")
def process_supply_chain_telemetry(event: func.EventGridEvent) -> None:
    """Main Event Grid function for IoT telemetry"""
    logging.info('Supply Chain telemetry received from IoT Hub')
    
    try:
        event_data = event.get_json()
        logging.info(f'Event Grid data: {event_data}')
        
        # Extract device ID from IoT Hub system properties
        device_id = 'unknown'
        if 'systemProperties' in event_data:
            device_id = event_data['systemProperties'].get('iothub-connection-device-id', 'unknown')
            logging.info(f'Device ID from IoT Hub: {device_id}')
        
        # Decode the message body
        telemetry_data = {}
        if 'body' in event_data:
            try:
                import base64
                body_bytes = base64.b64decode(event_data['body'])
                body_str = body_bytes.decode('utf-8')
                telemetry_json = json.loads(body_str)
                
                logging.info(f'Decoded telemetry: {telemetry_json}')
                telemetry_data = telemetry_json
                
            except Exception as decode_error:
                logging.error(f'Error decoding message body: {str(decode_error)}')
        
        # Process telemetry
        processor = TelemetryProcessor()
        result = processor.process_simple(device_id, telemetry_data)
        
        logging.info(f'Processing result: {result}')
        
        # ✅ ENHANCED: Update Digital Twin properties AND publish telemetry
        if result['status'] == 'processed':
            from modules.digital_twin_client import DigitalTwinUpdater
            
            updater = DigitalTwinUpdater()
            twin_id = result['device_id']  # Use the processed device ID
            telemetry_payload = result['telemetry']
            metadata = result.get('metadata', {})
            
            # Update both telemetry and properties
            success = updater.update_twin_telemetry(twin_id, telemetry_payload, metadata)
            
            if success:
                logging.info(f'Successfully updated Digital Twin {twin_id}')
            else:
                logging.error(f'Failed to update Digital Twin {twin_id}')
        
    except Exception as e:
        logging.error(f'Error processing supply chain telemetry: {str(e)}')
        raise
