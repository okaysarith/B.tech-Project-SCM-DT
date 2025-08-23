import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

connection_string = os.getenv("IOT_HUB_CONNECTION_logistics_sensor")

async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Logistics sensor data sent:", data)
    except Exception as e:
        print("Error:", str(e))

async def simulate_logistics_vehicle():
    """Simulate logistics vehicle with GPS, temperature, fuel, shock data"""
    device_client = IoTHubDeviceClient.create_from_connection_string(connection_string)
    await device_client.connect()
    
    # Vehicle state
    fuel_level = 85.0
    base_temp = 20.0
    is_moving = False
    current_lat = 40.7128  # Starting position (NYC)
    current_lng = -74.0060
    
    try:
        while True:
            # Determine if vehicle is moving (simulate delivery routes)
            current_time = datetime.now().hour
            if 8 <= current_time <= 18:  # Delivery hours
                is_moving = random.random() < 0.7
            else:
                is_moving = random.random() < 0.1
            
            # GPS coordinates (simulate movement)
            if is_moving:
                current_lat += random.uniform(-0.001, 0.001)  # Small movements
                current_lng += random.uniform(-0.001, 0.001)
                fuel_level -= random.uniform(0.1, 0.3)  # Fuel consumption
                shock_level = random.uniform(0.1, 0.5)  # Road vibrations
            else:
                shock_level = random.uniform(0.0, 0.1)  # Minimal shock when stationary
            
            # Temperature (cold chain monitoring)
            if random.random() < 0.05:  # 5% chance door opening
                temperature = base_temp + random.uniform(5, 10)  # Temp spike
            else:
                temperature = base_temp + random.uniform(-1, 1)  # Normal variation
            
            # Humidity
            humidity = 35.0 + random.uniform(-5, 5)
            
            # Refuel if low
            if fuel_level < 20:
                fuel_level = random.uniform(85, 95)
            
            data = {
                "device_id": "Logistics_Vehicle_01",
                "asset_type": "logistics_transportation",
                "telemetry": {
                    "Location": f"POINT({current_lng} {current_lat})",
                    "Temperature": round(temperature, 1),
                    "Shock_Level": round(shock_level, 2),
                    "Fuel_Level": round(fuel_level, 1),
                    "Humidity": round(humidity, 1)
                },
                "metadata": {
                    "vehicle_status": "moving" if is_moving else "stationary",
                    "edge_timestamp": datetime.now().isoformat(),
                    "vehicle_id": "LT44901-22",
                    "estimated_arrival": (datetime.now() + timedelta(hours=2)).isoformat()
                }
            }
            
            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(20)  # Every 20 seconds
            
    except KeyboardInterrupt:
        print("Logistics Vehicle simulator shutting down...")
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_logistics_vehicle())
