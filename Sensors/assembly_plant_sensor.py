import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_assembly_plant_sensor")



async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Assembly Plant data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_assembly_plant():
    """Simulate assembly plant with realistic production rates"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    try:
        while True:
            current_time = datetime.now().hour
            
            # Work shift patterns
            if 6 <= current_time <= 14:  # Morning shift - high production
                base_rate = random.uniform(80, 95)
            elif 14 <= current_time <= 22:  # Evening shift - moderate production
                base_rate = random.uniform(70, 85)
            else:  # Night shift - maintenance/low production
                base_rate = random.uniform(0, 20)
            
            # Add small variations
            assembly_rate = base_rate + random.uniform(-5, 5)
            
            data = {
                "device_id": "AssemblyPlant_01",
                "telemetry": {
                    "AssemblyRate": round(assembly_rate, 2)
                },
                "metadata": {
                    "edge_timestamp": datetime.now().isoformat(),
                    "plant_id": "AP89125-17"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(45)  # Every 45 seconds
            
    except KeyboardInterrupt:
        print("Assembly Plant simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_assembly_plant())
