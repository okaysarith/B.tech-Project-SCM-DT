import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_after_sales")



async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("After Sales data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_after_sales():
    """Simulate repair facility with active repair tracking"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    active_repairs = 5  # Starting number of active repairs
    
    try:
        while True:
            current_hour = datetime.now().hour
            
            # Business hours - repair activity
            if 8 <= current_hour <= 18:
                # Repairs get completed or new ones arrive
                change = random.choice([-1, -1, 0, 1])  # Slight bias towards completing repairs
                active_repairs += change
                
                # Keep within realistic bounds
                active_repairs = max(0, min(50, active_repairs))
            
            data = {
                "device_id": "AfterSales_01",
                "telemetry": {
                    "Active_Repairs": active_repairs
                },
                "metadata": {
                    "edge_timestamp": datetime.now().isoformat(),
                    "facility_id": "ASRL44600-01"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(180)  # Every 3 minutes
            
    except KeyboardInterrupt:
        print("After Sales simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_after_sales())

