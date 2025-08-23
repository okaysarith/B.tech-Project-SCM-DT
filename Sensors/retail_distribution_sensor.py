import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_retail_distribution_sensor")



async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Retail Distribution data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_retail_distribution():
    """Simulate retail store with stock level changes"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    current_stock = 85.0  # Starting stock level percentage
    
    try:
        while True:
            current_time = datetime.now().hour
            
            # Store hours - stock decreases due to sales
            if 8 <= current_time <= 22:
                # Sales during store hours
                stock_decrease = random.uniform(0.5, 2.0)  # 0.5-2% stock decrease per cycle
                current_stock -= stock_decrease
                
                # Prevent negative stock
                if current_stock < 0:
                    current_stock = 0
                
                # Restock if very low (simulate delivery arrival)
                if current_stock < 15 and random.random() < 0.3:  # 30% chance to restock when low
                    restock_amount = random.uniform(70, 85)
                    current_stock = min(100, current_stock + restock_amount)
                    print(f"Restocking: +{restock_amount:.1f}%, New stock: {current_stock:.1f}%")
            
            data = {
                "device_id": "RetailDistribution_01",
                "telemetry": {
                    "Stock_Level": round(current_stock, 2)
                },
                "metadata": {
                    "edge_timestamp": datetime.now().isoformat(),
                    "store_id": "RD4465879"
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(60)  # Every minute
            
    except KeyboardInterrupt:
        print("Retail Distribution simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_retail_distribution())
