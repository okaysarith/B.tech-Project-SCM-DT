import azure.functions as func
import json
import logging

from modules.telemetry_processor import TelemetryProcessor
from modules.digital_twin_client import DigitalTwinUpdater

def process_supply_chain_eventgrid_handler(event: func.EventGridEvent) -> None:
    """Main Event Grid function for IoT telemetry."""
    try:
        event_data = event.get_json()
        device_id = 'unknown'
        if 'systemProperties' in event_data:
            device_id = event_data['systemProperties'].get('iothub-connection-device-id', 'unknown')
        telemetry_data = {}
        if 'body' in event_data:
            import base64
            try:
                body_bytes = base64.b64decode(event_data['body'])
                body_str = body_bytes.decode('utf-8')
                telemetry_json = json.loads(body_str)
                telemetry_data = telemetry_json
            except Exception:
                pass
        processor = TelemetryProcessor()
        result = processor.process_simple(device_id, telemetry_data)
        if result['status'] == 'processed':
            updater = DigitalTwinUpdater()
            twin_id = result['device_id']
            telemetry_payload = result['telemetry']
            metadata = result.get('metadata', {})
            updater.update_twin_telemetry(twin_id, telemetry_payload, metadata)
    except Exception as e:
        logging.error(f'Error processing supply chain telemetry: {str(e)}')
        raise