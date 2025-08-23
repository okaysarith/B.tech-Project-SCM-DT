import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_consumer_use_sensor")



async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Consumer Device data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_consumer_device():
    """Simulate consumer device with battery and temperature monitoring"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    try:
        while True:
            current_hour = datetime.now().hour
            
            # Usage patterns affect battery drain and temperature
            if 6 <= current_hour <= 9 or 17 <= current_hour <= 23:  # Peak usage times
                battery_drain_rate = random.uniform(2.0, 3.5)  # Higher drain during active use
                device_temperature = random.uniform(38, 45)     # Higher temp when active
            else:  # Off-peak usage
                battery_drain_rate = random.uniform(0.8, 1.5)  # Lower drain
                device_temperature = random.uniform(25, 35)     # Lower temp when idle
            
            data = {
                "device_id": "ConsumerDevice_01",
                "telemetry": {
                    "Battery_Drain_Rate": round(battery_drain_rate, 2),
                    "Device_Temperature": round(device_temperature, 1)
                },
                "metadata": {
                    "edge_timestamp": datetime.now().isoformat(),
                    "device_id": "CUP44500-01"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(90)  # Every 90 seconds
            
    except KeyboardInterrupt:
        print("Consumer Device simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_consumer_device())

