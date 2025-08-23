import asyncio
import random
import json
from azure.iot.device.aio import IoTHubDeviceClient
from datetime import datetime
import time 
from dotenv import load_dotenv
import os

load_dotenv()

connectionstring = os.getenv("IOT_HUB_CONNECTION_actual_iot_sender")


async def sendToIotHub(device_client,data):
    try:
        
    
        #sending messages
        await device_client.send_message(data)
        print("Message is sent to iot hub",data)


        
    
    except Exception as e:
        print("Error",str(e))
    
    except asyncio.TimeoutError as e:
        return(print(f"{e}"))

            


async def main():
    device_client = IoTHubDeviceClient.create_from_connection_string(connectionstring)

    await device_client.connect()

    try :
        while True:
            temp = random.randint(10,50)

            data= {"device_id":"Temp-1",
                "temperature":temp,
                "edge_time_stamp":str(datetime.now())
            }

        
            await sendToIotHub(device_client=device_client,data=json.dumps(data))
            await asyncio.sleep(50)#sendinf data every 500 seconds
        
    except KeyboardInterrupt:
        print("Keyboard Interrupt received, shutting down...")

    finally:
        await device_client.shutdown()
        print("Device client shutdown complete.")


if __name__ == '__main__':
    asyncio.run(main())



