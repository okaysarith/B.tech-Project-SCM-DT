import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_quality_check_sensor")


async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Quality check data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_quality_check():
    """Simulate quality check station with DefectCount and QualityScore telemetry"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    cumulative_defects = 0
    items_processed = 0
    
    try:
        while True:
            current_time = datetime.now().hour
            # Active during work hours (1 AM to 10 PM)
            if 1 <= current_time <= 22:
                # Process items every 30 seconds
                items_processed += random.randint(1, 3)  # 1-3 items per cycle
                
                # 3-4% defect rate (realistic manufacturing rate)
                new_defects = 0
                for _ in range(items_processed - cumulative_defects if items_processed > cumulative_defects else 0):
                    if random.random() < 0.035:  # 3.5% defect rate
                        new_defects += 1
                
                cumulative_defects += new_defects
                
                # Calculate quality score (percentage of good items)
                quality_score = ((items_processed - cumulative_defects) / items_processed) * 100 if items_processed > 0 else 100
                
                # Send telemetry matching your DTDL model exactly
                data = {
                    "device_id": "QualityCheck_01",
                    "telemetry": {
                        "DefectCount": cumulative_defects,
                        "QualityScore": round(quality_score, 2)
                    },
                    "metadata": {
                        "items_processed": items_processed,
                        "edge_timestamp": datetime.now().isoformat(),
                        "station_id": "QCS90447"
                    }
                }
                
                await send_to_iot_hub(device_client, json.dumps(data))
                await asyncio.sleep(30)  # Every 30 seconds during work hours
                
            else:
                # Reset counters at start of new day (midnight)
                if current_time == 0:
                    cumulative_defects = 0
                    items_processed = 0
                    print("Daily counters reset")
                
                await asyncio.sleep(300)  # Sleep 5 minutes during non-work hours
                
    except KeyboardInterrupt:
        print("Quality Check simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_quality_check())
