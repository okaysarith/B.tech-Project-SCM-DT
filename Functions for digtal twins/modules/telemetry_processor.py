import logging
import json
import base64

class TelemetryProcessor:
    def __init__(self):
        # Map both sensor device IDs and metadata IDs
        self.device_types = {
            # Sensor device IDs from your simulators
            'PackagingUnit_01': 'Packaging Unit',
            'QualityCheck_01': 'Quality Check Station',
            'CNC_Machine_01': 'CNC Machine',
            'Logistics_Vehicle_01': 'Logistics Transportation',
            'Conveyor_01': 'Conveyor System',
            'RawMaterial_Storage_01': 'Raw Material Storage',
            'RetailDistribution_01': 'Retail Distribution',
            'AfterSales_01': 'After Sales Service',
            'AssemblyPlant_01': 'Assembly Plant',
            'ConsumerDevice_01': 'Consumer Use Phase',
            
            # Physical unit IDs from metadata
            'PU90687': 'Packaging Unit',
            'QCS90447': 'Quality Check Station', 
            'CNC90322': 'CNC Machine',
            'LT44901-22': 'Logistics Transportation',
            'CV90372': 'Conveyor System',
            'RMS90636': 'Raw Material Storage',
            'RD4465879': 'Retail Distribution',
            'ASRL44600-01': 'After Sales Service',
            'AP89125-17': 'Assembly Plant',
            'CUP44500-01': 'Consumer Use Phase'
        }
    
    def process_simple(self, device_id, telemetry_data):
        """Enhanced processing that handles both device IDs and extracts physical unit IDs"""
        try:
            # First, try to get physical unit ID from metadata if available
            physical_device_id = device_id
            if isinstance(telemetry_data, dict) and 'metadata' in telemetry_data:
                metadata = telemetry_data['metadata']
                
                # Try different metadata field names for physical device ID
                for field in ['unit_id', 'facility_id', 'station_id', 'machine_id', 
                             'vehicle_id', 'conveyor_id', 'storage_id', 'store_id', 
                             'plant_id', 'device_id']:
                    if field in metadata:
                        physical_device_id = metadata[field]
                        logging.info(f'Found physical device ID: {physical_device_id} from {field}')
                        break
            
            # Check both the original device ID and physical device ID
            target_device_id = physical_device_id if physical_device_id in self.device_types else device_id
            
            if target_device_id in self.device_types:
                processed = {
                    "device_id": target_device_id,
                    "original_device_id": device_id,
                    "device_type": self.device_types[target_device_id],
                    "telemetry": telemetry_data.get('telemetry', {}) if isinstance(telemetry_data, dict) else telemetry_data,
                    "metadata": telemetry_data.get('metadata', {}) if isinstance(telemetry_data, dict) else {},
                    "status": "processed"
                }
                
                logging.info(f'Processed telemetry for {target_device_id} ({self.device_types[target_device_id]})')
                return processed
            else:
                logging.warning(f'Unknown device: {device_id} (physical: {physical_device_id})')
                return {
                    "device_id": device_id,
                    "physical_device_id": physical_device_id,
                    "device_type": "unknown", 
                    "status": "unknown_device",
                    "available_devices": list(self.device_types.keys())[:5]  # Show first 5 for debugging
                }
                
        except Exception as e:
            logging.error(f'Error processing telemetry: {str(e)}')
            return {
                "device_id": device_id,
                "status": "error",
                "error": str(e)
            }
