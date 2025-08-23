import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
connectionString = "HostName=IoTManager.azure-devices.net;DeviceId=Packing_unit;SharedAccessKey=TuxHLXHzujgeWuzvRblvo4s9mVhS95pf8jYK43rhd4c="

async def send_to_iot_hub(device_client, data):
    try:
        await device_client.send_message(data)
        print("Packing unit data sent:", data)
    except Exception as e:
        print("Error:", str(e))
    
async def simulate_packing_unit():
    "simulate packing with packing speed and count"
    device_client = IoTHubDeviceClient.create_from_connection_string(connectionString)

    await device_client.connect()

    packets_done=0
    package_count =0
    try:
        while True:
            packets_done=random.randint(2,5)

        
            package_count+=packets_done

            data= {
                "device_id":"QC441028",
                "telemetry":{
                    "PackagingSpeed":packets_done,
                    "PackageCount":package_count
                }
                }


            await send_to_iot_hub(device_client, json.dumps(data))
            await asyncio.sleep(10)
    
    except KeyboardInterrupt:
        print("pacakge shiutting down...")
    
    finally:
        await device_client.shutdown()

if __name__ == '__main__':
    asyncio.run(simulate_packing_unit())

    


            