import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_raw_material_sensor")



async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Raw Material Storage data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_raw_material_storage():
    """Simulate raw material storage with stable environmental conditions"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    base_temp = 22.0
    base_humidity = 45.0
    
    try:
        while True:
            # Very stable conditions with small fluctuations
            ambient_temperature = base_temp + random.uniform(-1.0, 1.0)
            humidity_level = base_humidity + random.uniform(-3.0, 3.0)
            
            # Occasional HVAC cycles
            if random.random() < 0.1:  # 10% chance of HVAC effect
                ambient_temperature += random.uniform(-2.0, 2.0)
                humidity_level += random.uniform(-5.0, 5.0)
            
            data = {
                "device_id": "RawMaterial_Storage_01",
                "asset_type": "raw_material_storage",
                "telemetry": {
                    "Ambient_Temperature": round(ambient_temperature, 2),
                    "Humidity_Level": round(humidity_level, 1)
                },
                "metadata": {
                    "edge_timestamp": datetime.now().isoformat(),
                    "storage_id": "RMS90636"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(60)  # Every minute
            
    except KeyboardInterrupt:
        print("Raw Material Storage simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_raw_material_storage())

