import asyncio
from azure.digitaltwins.core import DigitalTwinsClient
from azure.identity import DefaultAzureCredential
from datetime import datetime
from typing import List,Dict,Any
import os 
from dotenv import load_dotenv
import logging

load_dotenv()
class DigitalTwinInventoryMontior:
    def __init__(self):
        """COnnect to DIgital Twins"""
        self.dt_url = os.getenv("ADT_SERVICE_URL")
        self.credential = DefaultAzureCredential()
        self.client = DigitalTwinsClient(self.dt_url,self.credential)
        self.logger = logging.getLogger(__name__)

    async def get_current_inventory_status(self,twin_id:str) ->Dict[str,Any]:
        """Get inventory data from DT"""

        try:
            twin = self.client.get_digital_twin(twin_id)

            #Map to existing properties
            inventory_data = {
                "twin_id": twin_id,
                "product_name": twin.get("name", twin.get("displayName", "Unknown Product")),
                "current_stock": twin.get("current_stock", twin.get("stock_level", 0)),
                "reorder_point": twin.get("reorder_point", twin.get("minimum_level", 50)),
                "daily_usage": twin.get("daily_usage_rate", twin.get("usage_rate", 10)),
                "lead_time_days": twin.get("supplier_lead_time", 5),
                "last_order_date": twin.get("last_restock_date", "Never"),
                "material_type": twin.get("material_type", "raw_material"),
                "unit_cost": twin.get("unit_cost", 15.0),
                "location": twin.get("location", "Unknown"),
                "last_updated": twin.get("LastTelemetryUpdate", datetime.now().isoformat())
            }
            inventory_data["usage_history"] = await self._get_usage_history(twin_id)
            return inventory_data

        except Exception as e:
            self.logger.error(f"Error getting inventory for {twin_id}:{str(e)}")
            return {}
        
    async def scan_all_inventory_twins(self) -> List[Dict[str, Any]]:
        """
        Scan all your inventory-related Digital Twins
        Adjust the query to match your actual DT model names
        """
        try:
            # Query your existing Digital Twin models
            # Update these model names to match your actual models
            query = """
            SELECT T.$dtId, T.current_stock, T.reorder_point, T.name, T.displayName
            FROM DIGITALTWINS T 
            WHERE IS_OF_MODEL(T, 'dtmi:demo:adtga:rawmaterialstorage;1') 
               OR IS_OF_MODEL(T, 'dtmi:demo:adtga:componentmanufacturing;1')
               OR IS_OF_MODEL(T, 'dtmi:demo:adtga:cncmachine;1')
            """
            
            twins = list(self.client.query_twins(query))
            inventory_status = []
            
            for twin in twins:
                current_stock = twin.get("current_stock", 0)
                reorder_point = twin.get("reorder_point", 50)
                
                status = {
                    "twin_id": twin["$dtId"],
                    "product_name": twin.get("name", twin.get("displayName", "Unknown")),
                    "current_stock": current_stock,
                    "reorder_point": reorder_point,
                    "needs_attention": current_stock <= reorder_point,
                    "urgency": "HIGH" if current_stock <= reorder_point * 0.5 else "MEDIUM",
                    "last_checked": datetime.now().isoformat()
                }
                
                inventory_status.append(status)
            
            return inventory_status
            
        except Exception as e:
            self.logger.error(f"Error scanning inventory twins: {str(e)}")
            return []
    
    async def update_twin_with_ai_decision(self, twin_id: str, ai_decision: Dict[str, Any]):
        try:
            patch = [
                    {
                        "op": "add",
                        "path": "/ai_last_analysis",
                        "value": datetime.now().isoformat()
                    },
                    {
                        "op":"add",
                        "path":"/ai_data_recommendation",
                        "value":{
                            "should_reorder": ai_decision["should_reorder"],
                            "recommended_quantity": ai_decision["recommended_quantity"],
                            "selected_vendor": ai_decision["selected_vendor"],
                            "urgency": ai_decision["urgency_level"],
                            "estimated_cost": ai_decision["estimated_cost"]
                        }
                    }
            ]
            self.client.update_digital_twin(twin_id,patch)
            self.logger.info(f"Updated twin {twin_id} with AI decision")

        except Exception as e:
            self.logger.error(f"Error updating twin {twin_id}: {str(e)}")

         
        
    async def _get_usage_history(self, twin_id: str) -> List[Dict[str, Any]]:
            """Simulation now get from query later"""
            # Simulate 7 days of usage data
            history = []
            for i in range(7):
                from datetime import timedelta
                date = datetime.now() - timedelta(days=i)
                history.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "usage": max(5, 10 + (i % 4) * 2)  # Varying usage pattern
                })
            return history

async def test_monitor():
    monitor = DigitalTwinInventoryMontior()

    status= await monitor.scan_all_inventory_twins()
    print(f"found {len(status)} inventory items")

    for item in status:
        print(f"- {item['product_name']}: {item['current_stock']} units (needs attention: {item['needs_attention']})")

if __name__ == "__main__":
    asyncio.run(test_monitor())
        