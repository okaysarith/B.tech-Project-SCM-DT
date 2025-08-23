import os
import json
import logging
from typing import Dict, List, Optional

class SupplyChainConfig:
    """Supply chain specific configuration management"""
    
    def __init__(self):
        self.adt_service_url = os.getenv("ADT_SERVICE_URL")
        self.iot_hub_name = os.getenv("IOT_HUB_NAME", "IoTManager")
        self.chain_root_id = os.getenv("CHAIN_ROOT_ID", "CM44210")
        # Path to DTDL models - adjust for your structure
        self.models_path = os.getenv("DT models")
        self._supply_chain_mappings = None
        self._chain_relationships = None

    def get_model_files(self) -> List[str]:
        """Get list of DTDL model files"""
        try:
            if os.path.exists(self.models_path):
                return [f for f in os.listdir(self.models_path) if f.endswith('.json')]
            else:
                logging.warning(f"Models path not found: {self.models_path}")
                return []
        except Exception as e:
            logging.error(f"Error reading model files: {str(e)}")
            return []
    
    def is_valid(self) -> bool:
        """Validate required configuration"""
        if not self.adt_service_url:
            logging.error("ADT_SERVICE_URL environment variable not set")
            return False
        return True
    
    def get_supply_chain_mappings(self) -> List[Dict]:
        """Get complete supply chain device-to-twin mappings"""
        if self._supply_chain_mappings is None:
            self._load_supply_chain_mappings()
        return self._supply_chain_mappings
    
    def get_chain_relationships(self) -> List[Dict]:
        """Get supply chain relationship structure"""
        if self._chain_relationships is None:
            self._load_chain_relationships()
        return self._chain_relationships
    
    def _load_supply_chain_mappings(self):
        """Load supply chain mappings based on your sensors and twins"""
        try:
            with open('data/supply_chain_mappings.json', 'r') as f:
                self._supply_chain_mappings = json.load(f)
        except FileNotFoundError:
            # Fallback to your exact supply chain configuration
            self._supply_chain_mappings = [
                {
                    "twin_id": "RMS90636",
                    "device_id": "RawMaterial_Storage_01", 
                    "model_id": "dtmi:demo:adtga:rawmaterialstorage;1",
                    "parent_id": "CM44210",
                    "relationship": "containsRawMaterialStorage",
                    "telemetry_fields": ["Ambient_Temperature", "Humidity_Level"],
                    "chain_position": 1
                },
                {
                    "twin_id": "CNC90321",
                    "device_id": "CNC_Machine_01",
                    "model_id": "dtmi:demo:adtga:cncmachine;1", 
                    "parent_id": "CM44210",
                    "relationship": "containCNCmachine",
                    "telemetry_fields": ["SpindleSpeed"],
                    "chain_position": 1
                },
                {
                    "twin_id": "CM44210",
                    "device_id": None,  # No direct sensor
                    "model_id": "dtmi:demo:adtga:component_manufacturing;1",
                    "parent_id": None,
                    "relationship": None,
                    "telemetry_fields": [],
                    "chain_position": 0
                },
                {
                    "twin_id": "LT44901-22",
                    "device_id": "Logistics_Vehicle_01",
                    "model_id": "dtmi:demo:adtga:Logistics_and_Transportation;1",
                    "parent_id": "CM44210", 
                    "relationship": "deliversOrdersToLogistics",
                    "telemetry_fields": ["Location", "Temperature", "Shock_Level", "Fuel_Level", "Humidity"],
                    "chain_position": 2
                },
                {
                    "twin_id": "AP89125-17",
                    "device_id": "AssemblyPlant_01",
                    "model_id": "dtmi:demo:adtga:assembly_plant;1",
                    "parent_id": "LT44901-22",
                    "relationship": "deliversOrdersToAssemblyPlant", 
                    "telemetry_fields": ["AssemblyRate"],
                    "chain_position": 3
                },
                {
                    "twin_id": "CV90372",
                    "device_id": "Conveyor_01",
                    "model_id": "dtmi:demo:adtga:conveyor;1",
                    "parent_id": "AP89125-17",
                    "relationship": "containConveyor",
                    "telemetry_fields": ["BeltSpeed"],
                    "chain_position": 3
                },
                {
                    "twin_id": "PU90687",
                    "device_id": "PackagingUnit_01", 
                    "model_id": "dtmi:demo:adtga:packagingunit;1",
                    "parent_id": "AP89125-17",
                    "relationship": "containsPackagingUnit",
                    "telemetry_fields": ["PackagingSpeed", "PackageCount"],
                    "chain_position": 3
                },
                {
                    "twin_id": "LT44901-27",
                    "device_id": None,  # Uses same logistics sensor as LT44901-22
                    "model_id": "dtmi:demo:adtga:Logistics_and_Transportation;1",
                    "parent_id": "PU90687",
                    "relationship": "deliversOrdersToLogistics",
                    "telemetry_fields": [],
                    "chain_position": 4
                },
                {
                    "twin_id": "RD4465879",
                    "device_id": "RetailDistribution_01",
                    "model_id": "dtmi:demo:adtga:Retail_and_Distribution;1", 
                    "parent_id": "LT44901-27",
                    "relationship": "deliversOrdersToRetailAndDistribution",
                    "telemetry_fields": ["Stock_Level"],
                    "chain_position": 5
                },
                {
                    "twin_id": "SR90200",
                    "device_id": "StorageRoom_01",
                    "model_id": "dtmi:demo:adtga:storeroom;1",
                    "parent_id": "RD4465879", 
                    "relationship": "connectedToStorageRoom",
                    "telemetry_fields": ["Humidity_Level"],
                    "chain_position": 5
                },
                {
                    "twin_id": "LT44902-01",
                    "device_id": None,  # Another logistics twin
                    "model_id": "dtmi:demo:adtga:Logistics_and_Transportation;1",
                    "parent_id": "RD4465879",
                    "relationship": "deliversOrdersToLogistics", 
                    "telemetry_fields": [],
                    "chain_position": 6
                },
                {
                    "twin_id": "CUP44500-01",
                    "device_id": "ConsumerDevice_01",
                    "model_id": "dtmi:demo:adtga:Consumer_Use_Phase;1",
                    "parent_id": "LT44902-01",
                    "relationship": "deliversOrdersToConsumerUsePhase",
                    "telemetry_fields": ["Battery_Drain_Rate", "Device_Temperature"],
                    "chain_position": 7
                },
                {
                    "twin_id": "ASRL44600-01", 
                    "device_id": "AfterSales_01",
                    "model_id": "dtmi:demo:adtga:after_sales_and_reverse_logistics;1",
                    "parent_id": "CUP44500-01",
                    "relationship": "deliversOrdersToAfterSalesAndReverseLogistics",
                    "telemetry_fields": ["Active_Repairs"],
                    "chain_position": 8
                },
                {
                    "twin_id": "LT44903-01",
                    "device_id": None,  # Final logistics twin
                    "model_id": "dtmi:demo:adtga:Logistics_and_Transportation;1", 
                    "parent_id": "ASRL44600-01",
                    "relationship": "deliversOrdersToLogistics",
                    "telemetry_fields": [],
                    "chain_position": 9
                }
            ]
            
        logging.info(f"Loaded {len(self._supply_chain_mappings)} supply chain twin mappings")
    
    def get_mapping_by_device_id(self, device_id: str) -> Optional[Dict]:
        """Get twin mapping by device ID"""
        mappings = self.get_supply_chain_mappings()
        return next((m for m in mappings if m.get("device_id") == device_id), None)
    
    def get_mapping_by_twin_id(self, twin_id: str) -> Optional[Dict]:
        """Get mapping by twin ID"""
        mappings = self.get_supply_chain_mappings()
        return next((m for m in mappings if m["twin_id"] == twin_id), None)
    
    def get_key_twin_ids(self) -> List[str]:
        """Get list of key twin IDs in the supply chain"""
        return [m["twin_id"] for m in self.get_supply_chain_mappings()]
    
    def _load_chain_relationships(self):
        """Load chain relationship structure from Excel data"""
        self._chain_relationships = [
            {"source": "CM44210", "target": "RMS90636", "relationship": "containsRawMaterialStorage"},
            {"source": "CM44210", "target": "CNC90321", "relationship": "containCNCmachine"},
            {"source": "CM44210", "target": "LT44901-22", "relationship": "deliversOrdersToLogistics"},
            {"source": "LT44901-22", "target": "AP89125-17", "relationship": "deliversOrdersToAssemblyPlant"},
            {"source": "AP89125-17", "target": "CV90372", "relationship": "containConveyor"},
            {"source": "AP89125-17", "target": "PU90687", "relationship": "containsPackagingUnit"},
            {"source": "PU90687", "target": "LT44901-27", "relationship": "deliversOrdersToLogistics"},
            {"source": "LT44901-27", "target": "RD4465879", "relationship": "deliversOrdersToRetailAndDistribution"},
            {"source": "RD4465879", "target": "SR90200", "relationship": "connectedToStorageRoom"},
            {"source": "RD4465879", "target": "LT44902-01", "relationship": "deliversOrdersToLogistics"},
            {"source": "LT44902-01", "target": "CUP44500-01", "relationship": "deliversOrdersToConsumerUsePhase"},
            {"source": "CUP44500-01", "target": "ASRL44600-01", "relationship": "deliversOrdersToAfterSalesAndReverseLogistics"},
            {"source": "ASRL44600-01", "target": "LT44903-01", "relationship": "deliversOrdersToLogistics"}
        ]
