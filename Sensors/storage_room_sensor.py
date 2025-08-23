import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_storage_room_sensor")


async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Storage Room data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_storage_room():
    """Simulate storage room with humidity monitoring"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    base_humidity = 40.0
    
    try:
        while True:
            # Stable humidity with small variations
            humidity_level = base_humidity + random.uniform(-3.0, 3.0)
            
            # Seasonal/weather effects
            current_hour = datetime.now().hour
            if 12 <= current_hour <= 16:  # Afternoon - slightly higher humidity
                humidity_level += random.uniform(0, 5)
            
            # Ensure reasonable bounds
            humidity_level = max(30, min(60, humidity_level))
            
            data = {
                "device_id": "StorageRoom_01",
                "telemetry": {
                    "Humidity_Level": round(humidity_level, 2)
                },
                "metadata": {
                    "edge_timestamp": datetime.now().isoformat(),
                    "room_id": "SR90200"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(120)  # Every 2 minutes
            
    except KeyboardInterrupt:
        print("Storage Room simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_storage_room())
