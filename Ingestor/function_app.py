import azure.functions as func
import json
import logging
from modules.config import SupplyChainConfig
from modules.iot_message_processor import IoTMessageProcessor
from modules.telemetry_processor import TelemetryProcessor
from modules.digital_twin_client import SupplyChainDigitalTwinClient

app = func.FunctionApp()

@app.function_name(name="ProcessSupplyChainTelemetry")
@app.event_grid_trigger(arg_name="event")
async def process_supply_chain_telemetry(event: func.EventGridEvent) -> None:
    """
    Main EventGrid trigger for processing supply chain telemetry
    Handles all devices in the RMS90636 → ... → ASRL44600-01 chain
    """
    logging.info('Processing Supply Chain telemetry from IoT Hub')
    
    try:
        # Initialize components
        config = SupplyChainConfig()
        if not config.is_valid():
            logging.error("Configuration validation failed")
            return

        message_processor = IoTMessageProcessor(config)
        telemetry_processor = TelemetryProcessor(config)
        dt_client = SupplyChainDigitalTwinClient(config)
        
        # Parse IoT Hub message
        iot_message = message_processor.parse_event_grid_message(event)
        if not iot_message:
            logging.warning("Failed to parse EventGrid message")
            return
        
        # Process telemetry based on device type
        telemetry_result = telemetry_processor.process_device_telemetry(iot_message)
        if not telemetry_result:
            logging.warning(f"No valid telemetry processing for device {iot_message.device_id}")
            return
        
        # Update Digital Twin
        success = await dt_client.update_supply_chain_twin(telemetry_result)
        
        if success:
            logging.info(f"Successfully processed telemetry for {telemetry_result.twin_id} in supply chain")
        else:
            logging.error(f"Failed to update twin {telemetry_result.twin_id}")
        
    except Exception as e:
        logging.error(f"Error processing supply chain telemetry: {str(e)}")
        raise

@app.function_name(name="SupplyChainHealthCheck")
@app.route(route="health", methods=["GET"])
async def supply_chain_health_check(req: func.HttpRequest) -> func.HttpResponse:
    """Health check for entire supply chain"""
    try:
        config = SupplyChainConfig()
        dt_client = SupplyChainDigitalTwinClient(config)
        
        # Test Digital Twins connection and check key twins
        connection_status = await dt_client.test_connection()
        chain_status = await dt_client.validate_supply_chain()
        
        return func.HttpResponse(
            json.dumps({
                "status": "healthy" if connection_status and chain_status else "degraded",
                "timestamp": dt_client.get_current_timestamp(),
                "supply_chain_twins": len(config.get_supply_chain_mappings()),
                "chain_validated": chain_status,
                "key_twins": config.get_key_twin_ids()
            }, indent=2),
            status_code=200 if connection_status else 503,
            mimetype="application/json"
        )  
    except Exception as e:
        return func.HttpResponse(
            json.dumps({"status": "error", "message": str(e)}),
            status_code=500,
            mimetype="application/json"
        ) 

@app.function_name(name="QuerySupplyChainStatus")
@app.route(route="chain-status", methods=["GET"])
async def query_supply_chain_status(req: func.HttpRequest) -> func.HttpResponse:
    """Get current status of the entire supply chain"""
    try:
        config = SupplyChainConfig()
        dt_client = SupplyChainDigitalTwinClient(config)
        
        # Query all twins in the supply chain
        chain_status = await dt_client.get_chain_status()
        
        return func.HttpResponse(
            json.dumps(chain_status, indent=2),
            mimetype="application/json"
        )  
    except Exception as e:
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )  
