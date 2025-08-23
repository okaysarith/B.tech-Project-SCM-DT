import json
import logging
import azure.functions as func
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass
from .config import SupplyChainConfig

@dataclass
class IoTMessage:
    """IoT Hub message structure"""
    device_id: str
    telemetry: Dict[str, Any]
    metadata: Dict[str, Any]
    timestamp: str
    raw_data: Dict[str, Any]

class IoTMessageProcessor:
    """Process and validate IoT Hub messages for supply chain devices"""
    
    def __init__(self, config: SupplyChainConfig):
        self.config = config
    
    def parse_event_grid_message(self, event: func.EventGridEvent) -> Optional[IoTMessage]:
        """Parse EventGrid message from IoT Hub"""
        try:
            event_data = event.get_json()
            logging.debug(f"Raw event data: {json.dumps(event_data, indent=2)}")
            
            # Extract device ID from system properties
            device_id = self._extract_device_id(event_data)
            if not device_id:
                logging.error("Could not extract device ID from message")
                return None
            
            # Extract message body
            body = event_data.get("body", {})
            if not isinstance(body, dict):
                logging.error(f"Invalid body format for device {device_id}")
                return None
            
            # Parse telemetry and metadata based on your sensor structure
            telemetry = body.get("telemetry", {})
            metadata = body.get("metadata", {})
            
            # Validate telemetry data
            if not self._validate_supply_chain_telemetry(device_id, telemetry):
                logging.error(f"Invalid telemetry data for device {device_id}")
                return None
            
            return IoTMessage(
                device_id=device_id,
                telemetry=telemetry,
                metadata=metadata,
                timestamp=metadata.get("edge_timestamp", datetime.now().isoformat()),
                raw_data=event_data
            )
            
        except Exception as e:
            logging.error(f"Error parsing EventGrid message: {str(e)}")
            return None
    
    def _extract_device_id(self, event_data: Dict) -> Optional[str]:
        """Extract device ID from EventGrid data"""
        try:
            # From system properties
            system_props = event_data.get("systemProperties", {})
            device_id = system_props.get("iothub-connection-device-id")
            
            if device_id:
                return device_id
            
            # Fallback: from body
            body = event_data.get("body", {})
            return body.get("device_id")
            
        except Exception as e:
            logging.error(f"Error extracting device ID: {str(e)}")
            return None
    
    def _validate_supply_chain_telemetry(self, device_id: str, telemetry: Dict) -> bool:
        """Validate telemetry data based on device type"""
        try:
            # Get device mapping to understand expected telemetry
            mapping = self.config.get_mapping_by_device_id(device_id)
            if not mapping:
                logging.warning(f"No mapping found for device {device_id}, allowing generic validation")
                return len(telemetry) > 0  # At least some telemetry data
            
            expected_fields = mapping.get("telemetry_fields", [])
            if not expected_fields:
                return True  # No specific validation required
            
            # Check that at least one expected field is present
            found_fields = [field for field in expected_fields if field in telemetry]
            
            if not found_fields:
                logging.error(f"None of expected telemetry fields {expected_fields} found for device {device_id}")
                return False
            
            # Validate data types and ranges based on device type
            return self._validate_telemetry_values(device_id, telemetry, mapping)
            
        except Exception as e:
            logging.error(f"Error validating telemetry for {device_id}: {str(e)}")
            return False
    
    def _validate_telemetry_values(self, device_id: str, telemetry: Dict, mapping: Dict) -> bool:
        """Validate telemetry values based on device type"""
        try:
            model_type = mapping["model_id"].split(":")[-1].split(";")[0]
            
            # Device-specific validations
            if model_type == "cncmachine":
                spindle_speed = telemetry.get("SpindleSpeed")
                if spindle_speed is not None:
                    speed_value = float(spindle_speed)
                    if not (0 <= speed_value <= 3000):
                        logging.warning(f"CNC SpindleSpeed out of range: {speed_value}")
                        return False
            
            elif model_type == "assembly_plant":
                assembly_rate = telemetry.get("AssemblyRate")
                if assembly_rate is not None:
                    rate_value = float(assembly_rate)
                    if not (0 <= rate_value <= 200):  # Reasonable assembly rate
                        logging.warning(f"Assembly rate out of range: {rate_value}")
                        return False
            
            elif model_type == "rawmaterialstorage":
                temp = telemetry.get("Ambient_Temperature")
                humidity = telemetry.get("Humidity_Level")
                if temp is not None:
                    temp_value = float(temp)
                    if not (-10 <= temp_value <= 50):  # Reasonable temperature range
                        logging.warning(f"Temperature out of range: {temp_value}")
                        return False
                if humidity is not None:
                    humidity_value = float(humidity)
                    if not (0 <= humidity_value <= 100):
                        logging.warning(f"Humidity out of range: {humidity_value}")
                        return False
            
            return True
            
        except (ValueError, TypeError) as e:
            logging.error(f"Data type validation failed for {device_id}: {str(e)}")
            return False
        except Exception as e:
            logging.error(f"Validation error for {device_id}: {str(e)}")
            return False
