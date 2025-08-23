import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_cnc_machine_sensor")


async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("CNC Machine data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_cnc_machine():
    """Simulate CNC machine with realistic spindle speed patterns"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    # CNC machine states
    operational_status = "idle"  # idle, running, maintenance
    base_speed = 0
    
    try:
        while True:
            # Simulate operational cycles
            current_time = datetime.now().hour
            
            # Work hours: 6 AM to 10 PM
            if 6 <= current_time <= 22:
                if random.random() < 0.8:  # 80% chance running during work hours
                    operational_status = "running"
                    # Normal operation: 1200-1800 RPM with small variations
                    base_speed = random.uniform(1200, 1800)
                    spindle_speed = base_speed + random.uniform(-50, 50)
                else:
                    operational_status = "idle"
                    spindle_speed = 0
            else:
                # Night hours - mostly idle with occasional maintenance
                if random.random() < 0.05:  # 5% chance maintenance
                    operational_status = "maintenance"
                    spindle_speed = random.uniform(200, 500)  # Low speed for maintenance
                else:
                    operational_status = "idle"
                    spindle_speed = 0
            
            data = {
                "device_id": "CNC_Machine_01",
                "asset_type": "cnc_machine",
                "telemetry": {
                    "SpindleSpeed": round(spindle_speed, 1),
                },
                "metadata": {
                    "operational_status": operational_status,
                    "edge_timestamp": datetime.now().isoformat(),
                    "machine_id": "CNC90322"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(10)  # Every 10 seconds
            
    except KeyboardInterrupt:
        print("CNC Machine simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_cnc_machine())
# This code simulates a CNC machine's spindle speed and sends telemetry data to Azure IoT Hub.