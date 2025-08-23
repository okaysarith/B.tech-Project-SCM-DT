import json
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any
from azure.digitaltwins.core import DigitalTwinsClient, JsonPatchDocument
from azure.identity import DefaultAzureCredential
from azure.core.exceptions import ResourceNotFoundError
from .telemetry_processor import SupplyChainTelemetryResult
from .config import SupplyChainConfig

class SupplyChainDigitalTwinClient:
    """Digital Twins client specifically for supply chain operations"""
    
    def __init__(self, config: SupplyChainConfig):
        self.config = config
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Digital Twins client with managed identity"""
        try:
            credential = DefaultAzureCredential()
            self.client = DigitalTwinsClient(self.config.adt_service_url, credential)
            logging.info("Supply Chain Digital Twins client initialized successfully")
        except Exception as e:
            logging.error(f"Failed to initialize Digital Twins client: {str(e)}")
            raise
    
    async def update_supply_chain_twin(self, telemetry_result: SupplyChainTelemetryResult) -> bool:
        """Update supply chain digital twin with telemetry data"""
        try:
            # Publish real-time telemetry
            telemetry_success = await self._publish_telemetry(telemetry_result)
            
            # Update twin properties if any
            property_success = True
            if telemetry_result.properties_to_update:
                property_success = await self._update_twin_properties(telemetry_result)
            
            return telemetry_success and property_success
            
        except Exception as e:
            logging.error(f"Error updating supply chain twin {telemetry_result.twin_id}: {str(e)}")
            return False
    
    async def _publish_telemetry(self, telemetry_result: SupplyChainTelemetryResult) -> bool:
        """Publish telemetry data to digital twin"""
        try:
            self.client.publish_telemetry(
                telemetry_result.twin_id,
                telemetry_result.telemetry_data
            )
            
            logging.info(f"Published telemetry to {telemetry_result.twin_id}: {list(telemetry_result.telemetry_data.keys())}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to publish telemetry to {telemetry_result.twin_id}: {str(e)}")
            return False
    
    async def _update_twin_properties(self, telemetry_result: SupplyChainTelemetryResult) -> bool:
        """Update twin properties"""
        try:
            property_patch = JsonPatchDocument()
            
            for prop_name, prop_value in telemetry_result.properties_to_update.items():
                property_patch.append_replace(f"/{prop_name}", prop_value)
            
            # Always update last telemetry time
            property_patch.append_replace("/lastTelemetryTime", telemetry_result.timestamp)
            
            self.client.update_digital_twin(telemetry_result.twin_id, property_patch)
            
            logging.info(f"Updated properties for {telemetry_result.twin_id}: {list(telemetry_result.properties_to_update.keys())}")
            return True
            
        except ResourceNotFoundError:
            logging.warning(f"Twin {telemetry_result.twin_id} not found - may need to be created")
            return False
        except Exception as e:
            logging.error(f"Failed to update properties for {telemetry_result.twin_id}: {str(e)}")
            return False
    
    async def test_connection(self) -> bool:
        """Test Digital Twins connection"""
        try:
            models = list(self.client.list_models())
            logging.info(f"Digital Twins connection test successful - found {len(models)} models")
            return True
        except Exception as e:
            logging.error(f"Digital Twins connection test failed: {str(e)}")
            return False
    
    async def validate_supply_chain(self) -> bool:
        """Validate that key supply chain twins exist"""
        try:
            key_twins = ["CM44210", "RMS90636", "CNC90321", "AP89125-17", "ASRL44600-01"]
            
            for twin_id in key_twins:
                try:
                    twin_data = self.client.get_digital_twin(twin_id)
                    logging.debug(f"Validated twin exists: {twin_id}")
                except ResourceNotFoundError:
                    logging.warning(f"Key twin missing from supply chain: {twin_id}")
                    return False
            
            logging.info("Supply chain validation successful - all key twins exist")
            return True
            
        except Exception as e:
            logging.error(f"Supply chain validation failed: {str(e)}")
            return False
    
    async def get_chain_status(self) -> Dict[str, Any]:
        """Get current status of entire supply chain"""
        try:
            chain_status = {
                "timestamp": self.get_current_timestamp(),
                "twins": [],
                "total_twins": 0,
                "healthy_twins": 0
            }
            
            for mapping in self.config.get_supply_chain_mappings():
                twin_id = mapping["twin_id"]
                
                try:
                    twin_data = self.client.get_digital_twin(twin_id)
                    twin_info = json.loads(twin_data)
                    
                    chain_status["twins"].append({
                        "twin_id": twin_id,
                        "model": twin_info.get("$metadata", {}).get("$model"),
                        "last_update": twin_info.get("$metadata", {}).get("$lastUpdateTime"),
                        "chain_position": mapping["chain_position"],
                        "status": "healthy"
                    })
                    
                    chain_status["healthy_twins"] += 1
                    
                except ResourceNotFoundError:
                    chain_status["twins"].append({
                        "twin_id": twin_id,
                        "model": mapping["model_id"],
                        "chain_position": mapping["chain_position"], 
                        "status": "missing"
                    })
                
                chain_status["total_twins"] += 1
            
            # Sort by chain position
            chain_status["twins"].sort(key=lambda x: x["chain_position"])
            
            return chain_status
            
        except Exception as e:
            logging.error(f"Error getting chain status: {str(e)}")
            return {"error": str(e)}
    
    def get_current_timestamp(self) -> str:
        """Get current timestamp in ISO format"""
        return datetime.now().isoformat()
