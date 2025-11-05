import logging
from azure.digitaltwins.core import DigitalTwinsClient
from azure.identity import DefaultAzureCredential
import json
import os
from datetime import datetime

class DigitalTwinUpdater:
    def __init__(self):
        self.adt_url = os.getenv('ADT_SERVICE_URL', 'https://supplychaindt.api.sea.digitaltwins.azure.net')
        self.client = None
        try:
            credential = DefaultAzureCredential()
            self.client = DigitalTwinsClient(self.adt_url, credential)
            logging.info(f"Connected to Digital Twins: {self.adt_url}")
        except Exception as e:
            logging.error(f"Failed to connect to Digital Twins: {str(e)}")
    
    def update_twin_telemetry(self, twin_id, telemetry_data, metadata=None):
        """Update both telemetry events (with T suffix) AND twin properties (without T suffix)"""
        if not self.client:
            logging.error("Digital Twins client not connected")
            return False
        
        try:
            # 1. Publish telemetry event with "T" suffix names
            telemetry_payload = self._create_telemetry_payload(twin_id, telemetry_data)
            if telemetry_payload:
                self.client.publish_telemetry(twin_id, telemetry_payload)
                logging.info(f"Published telemetry event for twin {twin_id}")
            
            # 2. Update twin properties (without T suffix)
            patch_operations = self._create_property_patch(twin_id, telemetry_data, metadata)
            if patch_operations:
                self.client.update_digital_twin(twin_id, patch_operations)
                logging.info(f"Updated twin properties for {twin_id}: {len(patch_operations)} properties")
            
            return True
        except Exception as e:
            logging.error(f"Failed to update twin {twin_id}: {str(e)}")
            return False
    
    def _create_telemetry_payload(self, twin_id, telemetry_data):
        """Create telemetry payload with 'T' suffix names for DTDL telemetry"""
        telemetry_payload = {}
        
        if twin_id == "CNC90322":  # CNC Machine
            if "SpindleSpeed" in telemetry_data:
                telemetry_payload["SpindleSpeedT"] = telemetry_data["SpindleSpeed"]
        
        elif twin_id == "AP89125-17":  # Assembly Plant
            if "AssemblyRate" in telemetry_data:
                telemetry_payload["AssemblyRateT"] = telemetry_data["AssemblyRate"]
        
        elif twin_id == "CV90372":  # Conveyor
            if "BeltSpeed" in telemetry_data:
                telemetry_payload["BeltSpeedT"] = telemetry_data["BeltSpeed"]
        
        elif twin_id == "CUP44500-01":  # Consumer Device
            if "Battery_Drain_Rate" in telemetry_data:
                telemetry_payload["Battery_Drain_RateT"] = telemetry_data["Battery_Drain_Rate"]
            if "Device_Temperature" in telemetry_data:
                telemetry_payload["Device_TemperatureT"] = telemetry_data["Device_Temperature"]
        
        elif twin_id == "QCS90447":  # Quality Check Station
            if "DefectCount" in telemetry_data:
                telemetry_payload["DefectCountT"] = telemetry_data["DefectCount"]
            if "QualityScore" in telemetry_data:
                telemetry_payload["QualityScoreT"] = telemetry_data["QualityScore"]
        
        elif twin_id == "RMS90636":  # Raw Material Storage
            if "Ambient_Temperature" in telemetry_data:
                telemetry_payload["Ambient_TemperatureT"] = telemetry_data["Ambient_Temperature"]
            if "Humidity_Level" in telemetry_data:
                telemetry_payload["Humidity_LevelT"] = telemetry_data["Humidity_Level"]
        
        elif twin_id == "RD4465879":  # Retail Distribution
            if "Stock_Level" in telemetry_data:
                telemetry_payload["Stock_Levelt"] = telemetry_data["Stock_Level"]  # Note: your DTDL has "Stock_Levelt"
        
        elif twin_id == "ASRL44600-01":  # After Sales
            if "Active_Repairs" in telemetry_data:
                telemetry_payload["Active_RepairsT"] = telemetry_data["Active_Repairs"]
        
        elif twin_id.startswith("LT"):  # Logistics vehicles
            if "Location" in telemetry_data:
                telemetry_payload["LocationT"] = telemetry_data["Location"]
            if "Temperature" in telemetry_data:
                telemetry_payload["TemperatureT"] = telemetry_data["Temperature"]
            if "Shock_Level" in telemetry_data:
                telemetry_payload["Shock_LevelT"] = telemetry_data["Shock_Level"]
            if "Fuel_Level" in telemetry_data:
                telemetry_payload["Fuel_LevelT"] = telemetry_data["Fuel_Level"]
            if "Humidity" in telemetry_data:
                telemetry_payload["HumidityT"] = telemetry_data["Humidity"]
        
        # Storage Room and Packaging Unit
        elif twin_id == "SR90200":  # Storage Room
            if "Humidity_Level" in telemetry_data:
                telemetry_payload["Humidity_LevelT"] = telemetry_data["Humidity_Level"]
        
        elif twin_id == "PU90687":  # Packaging Unit
            if "PackagingSpeed" in telemetry_data:
                telemetry_payload["PackagingSpeedT"] = telemetry_data["PackagingSpeed"]
            if "PackageCount" in telemetry_data:
                telemetry_payload["PackageCountT"] = telemetry_data["PackageCount"]
        
        return telemetry_payload
    
    def _create_property_patch(self, twin_id, telemetry_data, metadata=None):
        """Create JSON patch operations for properties (without T suffix)"""
        patch_ops = []
        
        # replace timestamp for all updates
        patch_ops.append({
            "op": "replace",
            "path": "/LastTelemetryUpdate",
            "value": datetime.utcnow().isoformat() + "Z"
        })
        
        # Device-specific property mappings (property names WITHOUT T suffix)
        if twin_id == "CNC90321" or twin_id == "CNC90322" or twin_id == "CNC90323" or twin_id == "CNC90324":  # CNC Machine
            if "SpindleSpeed" in telemetry_data:
                patch_ops.append({
                    "op": "replace", 
                    "path": "/SpindleSpeed",
                    "value": telemetry_data.get("SpindleSpeed",0)
                })
            
            if metadata and "operational_status" in metadata:
                patch_ops.append({
                    "op": "replace",
                    "path": "/OperationalStatus", 
                    "value": metadata["operational_status"]
                })
        
        elif twin_id == "PU90687":  # Packaging Unit
            if "PackagingSpeed" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/PackagingSpeed",
                    "value": telemetry_data.get("PackagingSpeed",0)
                })
            if "PackageCount" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/PackageCount",
                    "value": telemetry_data.get("PackageCount",0)
                })
        
        elif twin_id.startswith("LT"):  # Logistics vehicles
            if "Location" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/CurrentLocation",
                    "value": telemetry_data.get("Location")
                })
            if "Fuel_Level" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Fuel_Level",
                    "value": telemetry_data.get("Fuel_Level",0)
                })
            if "Temperature" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Temperature",
                    "value": telemetry_data.get("Temperature",0)
                })
            if "Humidity" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Humidity",
                    "value": telemetry_data.get("Humidity",0)
                })
            if "Shock_Level" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Shock_Level",
                    "value": telemetry_data.get("Shock_Level",0)
                })
            
            if metadata and "vehicle_status" in metadata:
                patch_ops.append({
                    "op": "replace",
                    "path": "/VehicleStatus",
                    "value": metadata["vehicle_status"]
                })
        
        elif twin_id == "CV90372":  # Conveyor
            if "BeltSpeed" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/BeltSpeed",
                    "value": telemetry_data.get("BeltSpeed",0)
                })
            
            if metadata and "belt_status" in metadata:
                patch_ops.append({
                    "op": "replace",
                    "path": "/BeltStatus",
                    "value": metadata["belt_status"]
                })
        
        elif twin_id == "RMS90636":  # Raw Material Storage
            if "Ambient_Temperature" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Ambient_Temperature",
                    "value": telemetry_data.get("Ambient_Temperature",0)
                })
            if "Humidity_Level" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Humidity_Level",
                    "value": telemetry_data.get("Humidity_Level",0)
                })
        
        elif twin_id == "QCS90447":  # Quality Check Station
            if "DefectCount" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/DefectCount",
                    "value": telemetry_data.get("DefectCount",0)
                })
            if "QualityScore" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/QualityScore",
                    "value": telemetry_data.get("QualityScore")
                })
            
            if metadata and "items_processed" in metadata:
                patch_ops.append({
                    "op": "replace",
                    "path": "/ItemsProcessed",
                    "value": metadata["items_processed"]
                })
        
        elif twin_id == "AP89125-17":  # Assembly Plant
            if "AssemblyRate" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/AssemblyRate",
                    "value": telemetry_data.get("AssemblyRate",0)
                })
        
        elif twin_id == "RD4465879":  # Retail Distribution
            if "Stock_Level" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Stock_Level",
                    "value": telemetry_data.get("Stock_Level",0)
                })
        
        elif twin_id == "CUP44500-01":  # Consumer Device
            if "Battery_Drain_Rate" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Battery_Drain_Rate",
                    "value": telemetry_data.get("Battery_Drain_Rate",0)
                })
            if "Device_Temperature" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Device_Temperature",
                    "value": telemetry_data.get("Device_Temperature",0)
                })
        
        elif twin_id == "ASRL44600-01":  # After Sales
            if "Active_Repairs" in telemetry_data:
                patch_ops.append({
                    "op": "replace",
                    "path": "/Active_Repairs",
                    "value": telemetry_data.get("Active_Repairs",0)
                })
        
        logging.info(f"Created {len(patch_ops)} property patches for {twin_id}")
        return patch_ops
