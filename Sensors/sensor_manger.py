import asyncio
import datetime
import random
from cnc_machine_sensor import simulate_cnc_machine
from conveyor_sensor import simulate_conveyor
from logistics_sensor import simulate_logistics_vehicle 
from quality_check_sensor import simulate_quality_check 
from raw_material_storage_sensor import simulate_raw_material_storage
from after_sales_sensor import simulate_after_sales
from assembly_plant_sensor import simulate_assembly_plant
from consumer_use_sensor import simulate_consumer_device
from packaging_unit import simulate_packaging_unit
from retail_distribution_sensor import simulate_retail_distribution

async def run_all_sensors():
    try:
        await asyncio.gather(
            simulate_cnc_machine(),
            simulate_conveyor(),
            simulate_logistics_vehicle(),
            simulate_quality_check(),
            simulate_raw_material_storage(),
            simulate_after_sales(),
            simulate_assembly_plant(),
            simulate_consumer_device(),
            simulate_packaging_unit(),
            simulate_retail_distribution()
            
        )
    except Exception as e:
        print("Error occurred while running sensors:", e)
        

        
    except KeyboardInterrupt:
        print("Sensor simulation stopped by user")
        return_exceptions=True

if __name__ == '__main__':
    print("Starting sensor simulations...")
    asyncio.run(run_all_sensors())
    
