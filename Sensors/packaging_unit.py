import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_packaging_sensor")



async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Packaging Unit data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_packaging_unit():
    """Simulate packaging unit with speed and count tracking"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    daily_package_count = 0
    
    try:
        while True:
            current_time = datetime.now().hour
            
            # Reset counter at midnight
            if current_time == 0:
                daily_package_count = 0
            
            # Active during work hours
            if 6 <= current_time <= 22:
                # Packaging speed (packages per minute)
                packaging_speed = random.uniform(100, 130)
                
                # Increment package count (simulate packages being processed)
                packages_this_cycle = random.randint(8, 12)  # 8-12 packages per 30 seconds
                daily_package_count += packages_this_cycle
            else:
                packaging_speed = 0
                packages_this_cycle = 0
            
            data = {
                "device_id": "PackagingUnit_01",
                "telemetry": {
                    "PackagingSpeed": round(packaging_speed, 1),
                    "PackageCount": daily_package_count
                },
                "metadata": {
                    "edge_timestamp": datetime.now().isoformat(),
                    "unit_id": "PU90687"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(30)  # Every 30 seconds
            
    except KeyboardInterrupt:
        print("Packaging Unit simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_packaging_unit())
