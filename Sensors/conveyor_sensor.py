import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_conveyor_sensor")



async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Conveyor sensor data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_conveyor():
    """Simulate conveyor with start/stop cycles"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    belt_running = False
    normal_speed = 2.3  # meters per second
    
    try:
        while True:
            current_time = datetime.now().hour
            
            # Work hours pattern
            if 6 <= current_time <= 22:
                # Random start/stop cycles during work
                if not belt_running and random.random() < 0.7:
                    belt_running = True
                elif belt_running and random.random() < 0.3:
                    belt_running = False
            else:
                belt_running = False  # Stop at night
            
            if belt_running:
                belt_speed = normal_speed + random.uniform(-0.2, 0.2)
            else:
                belt_speed = 0.0
            
            data = {
                "device_id": "Conveyor_01",
                "asset_type": "conveyor",
                "telemetry": {
                    "BeltSpeed": round(belt_speed, 2)
                },
                "metadata": {
                    "belt_status": "running" if belt_running else "stopped",
                    "edge_timestamp": datetime.now().isoformat(),
                    "conveyor_id": "CV90372"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(15)  # Every 15 seconds
            
    except KeyboardInterrupt:
        print("Conveyor simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_conveyor())
