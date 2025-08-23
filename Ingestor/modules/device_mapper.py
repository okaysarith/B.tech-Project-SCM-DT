import logging
from typing import Optional
from .config import SupplyChainConfig

class DeviceMapper:
    """Handle device ID to Digital Twin ID mapping for supply chain"""
    
    def __init__(self, config: SupplyChainConfig):
        self.config = config
    
    def get_twin_id_from_device(self, device_id: str) -> Optional[str]:
        """Map IoT device ID to Digital Twin instance ID"""
        mapping = self.config.get_mapping_by_device_id(device_id)
        
        if mapping:
            logging.info(f"Mapped device {device_id} to twin {mapping['twin_id']}")
            return mapping["twin_id"]
        
        # Fallback logic for unmapped devices
        logging.warning(f"No mapping found for device {device_id}, using fallback")
        return self._generate_fallback_twin_id(device_id)
    
    def get_device_mapping_info(self, device_id: str) -> Optional[dict]:
        """Get complete mapping information for a device"""
        return self.config.get_mapping_by_device_id(device_id)
    
    def _generate_fallback_twin_id(self, device_id: str) -> str:
        """Generate fallback twin ID if no mapping exists"""
        # Supply chain device patterns
        device_mappings = {
            "CNC_Machine_01": "CNC90321",
            "AssemblyPlant_01": "AP89125-17",
            "RawMaterial_Storage_01": "RMS90636",
            "Logistics_Vehicle_01": "LT44901-22",
            "Conveyor_01": "CV90372",
            "PackagingUnit_01": "PU90687",
            "RetailDistribution_01": "RD4465879",
            "StorageRoom_01": "SR90200",
            "ConsumerDevice_01": "CUP44500-01",
            "AfterSales_01": "ASRL44600-01"
        }
        
        if device_id in device_mappings:
            return device_mappings[device_id]
        
        # Generic fallback
        return device_id.upper().replace("_", "")
    
    def validate_twin_exists(self, twin_id: str) -> bool:
        """Check if twin ID exists in our mappings"""
        return self.config.get_mapping_by_twin_id(twin_id) is not None
