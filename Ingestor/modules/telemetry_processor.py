import logging
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass
from .iot_message_processor import IoTMessage
from .config import SupplyChainConfig

@dataclass
class SupplyChainTelemetryResult:
    """Supply chain telemetry processing result"""
    twin_id: str
    device_id: str
    model_id: str
    telemetry_data: Dict[str, Any]
    properties_to_update: Dict[str, Any]
    timestamp: str
    chain_position: int
    
class TelemetryProcessor:
    """Process telemetry based on supply chain device types"""
    
    def __init__(self, config: SupplyChainConfig):
        self.config = config
    
    def process_device_telemetry(self, iot_message: IoTMessage) -> Optional[SupplyChainTelemetryResult]:
        """Process telemetry based on device type in supply chain"""
        try:
            # Get device mapping
            mapping = self.config.get_mapping_by_device_id(iot_message.device_id)
            if not mapping:
                logging.warning(f"No mapping found for device {iot_message.device_id}")
                return None
            
            # Route to specific processor based on model type
            model_type = mapping["model_id"].split(":")[-1].split(";")[0]
            
            processor_map = {
                "rawmaterialstorage": self._process_raw_material_storage,
                "cncmachine": self._process_cnc_machine, 
                "assembly_plant": self._process_assembly_plant,
                "conveyor": self._process_conveyor,
                "packagingunit": self._process_packaging_unit,
                "Logistics_and_Transportation": self._process_logistics,
                "Retail_and_Distribution": self._process_retail_distribution,
                "storeroom": self._process_storage_room,
                "Consumer_Use_Phase": self._process_consumer_device,
                "after_sales_and_reverse_logistics": self._process_after_sales
            }
            
            processor = processor_map.get(model_type)
            if not processor:
                logging.error(f"No processor found for model type: {model_type}")
                return None
            
            return processor(iot_message, mapping)
            
        except Exception as e:
            logging.error(f"Error processing telemetry for {iot_message.device_id}: {str(e)}")
            return None
    
    def _process_raw_material_storage(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Raw Material Storage telemetry"""
        telemetry_data = {
            "Ambient_Temperature": float(iot_message.telemetry["Ambient_Temperature"]),
            "Humidity_Level": float(iot_message.telemetry["Humidity_Level"])
        }
        
        # Update properties based on temperature conditions
        properties = {}
        if telemetry_data["Ambient_Temperature"] > 25 or telemetry_data["Ambient_Temperature"] < 18:
            properties["temperatureAlert"] = True
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_cnc_machine(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process CNC Machine telemetry"""
        telemetry_data = {
            "SpindleSpeed": float(iot_message.telemetry["SpindleSpeed"])
        }
        
        # Update operational status from metadata
        properties = {}
        if "operational_status" in iot_message.metadata:
            properties["operationalStatus"] = iot_message.metadata["operational_status"]
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id, 
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_assembly_plant(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Assembly Plant telemetry"""
        telemetry_data = {
            "AssemblyRate": float(iot_message.telemetry["AssemblyRate"])
        }
        
        properties = {}
        if iot_message.metadata.get("plant_id"):
            properties["lastTelemetryTime"] = iot_message.timestamp
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_conveyor(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Conveyor telemetry"""
        telemetry_data = {
            "BeltSpeed": float(iot_message.telemetry["BeltSpeed"])
        }
        
        properties = {}
        if "belt_status" in iot_message.metadata:
            properties["operationalStatus"] = iot_message.metadata["belt_status"]
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"], 
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_packaging_unit(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Packaging Unit telemetry"""
        telemetry_data = {
            "PackagingSpeed": float(iot_message.telemetry["PackagingSpeed"]),
            "PackageCount": int(iot_message.telemetry["PackageCount"])
        }
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update={},
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_logistics(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Logistics Vehicle telemetry"""
        telemetry_data = {
            "Location": iot_message.telemetry["Location"],
            "Temperature": float(iot_message.telemetry["Temperature"]),
            "Shock_Level": float(iot_message.telemetry["Shock_Level"]),
            "Fuel_Level": float(iot_message.telemetry["Fuel_Level"]),
            "Humidity": float(iot_message.telemetry["Humidity"])
        }
        
        properties = {}
        if "vehicle_status" in iot_message.metadata:
            properties["vehicleStatus"] = iot_message.metadata["vehicle_status"]
        if "estimated_arrival" in iot_message.metadata:
            properties["EstimatedTimeOfArrival"] = iot_message.metadata["estimated_arrival"]
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_retail_distribution(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Retail Distribution telemetry"""
        telemetry_data = {
            "Stock_Level": float(iot_message.telemetry["Stock_Level"])
        }
        
        properties = {}
        # Update restock alert if stock is low
        if telemetry_data["Stock_Level"] < 20:
            properties["lowStockAlert"] = True
        elif telemetry_data["Stock_Level"] > 80:
            properties["LastRestockDate"] = iot_message.timestamp
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_storage_room(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Storage Room telemetry"""
        telemetry_data = {
            "Humidity_Level": float(iot_message.telemetry["Humidity_Level"])
        }
        
        properties = {}
        if telemetry_data["Humidity_Level"] > 55 or telemetry_data["Humidity_Level"] < 35:
            properties["humidityAlert"] = True
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_consumer_device(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process Consumer Device telemetry"""
        telemetry_data = {
            "Battery_Drain_Rate": float(iot_message.telemetry["Battery_Drain_Rate"]),
            "Device_Temperature": float(iot_message.telemetry["Device_Temperature"])
        }
        
        properties = {}
        # Check temperature threshold (from your DTDL model)
        if telemetry_data["Device_Temperature"] > 55.0:  # High_Temperature_Alert_Threshold
            properties["highTemperatureAlert"] = True
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
    
    def _process_after_sales(self, iot_message: IoTMessage, mapping: Dict) -> SupplyChainTelemetryResult:
        """Process After Sales telemetry"""
        telemetry_data = {
            "Active_Repairs": int(iot_message.telemetry["Active_Repairs"])
        }
        
        properties = {}
        # Check against max capacity (from your model: Max_Repair_Capacity = 50)
        if telemetry_data["Active_Repairs"] >= 45:  # Near capacity
            properties["capacityAlert"] = True
        
        return SupplyChainTelemetryResult(
            twin_id=mapping["twin_id"],
            device_id=iot_message.device_id,
            model_id=mapping["model_id"],
            telemetry_data=telemetry_data,
            properties_to_update=properties,
            timestamp=iot_message.timestamp,
            chain_position=mapping["chain_position"]
        )
