
import asyncio
import json
from datetime import datetime
from typing import Dict, List, Any

from inventory_decision import MaterialManagerAgent
from azure_twin_manager import DigitalTwinInventoryMontior 
from tools.vendor_tools import VendorManager

class EfficientMaterialWorkflow:
    def __init__(self):
        
        self.ai_agent = MaterialManagerAgent()
        self.twin_monitor = DigitalTwinInventoryMontior()
        self.vendor_manager = VendorManager()
        self.purchase_orders = []
        
    async def run(self, check_interval=300):
        
        print("AI Material Management Active")
        
        while True:
            try:
                # Get all low stock items in one call
                low_stock_items = await self.twin_monitor.scan_all_inventory_twins()
                
                # Process each alert concurrently for efficiency
                if low_stock_items:
                    tasks = [self._process_alert(item) for item in low_stock_items if item["needs_attention"]]
                    await asyncio.gather(*tasks, return_exceptions=True)
                
                await asyncio.sleep(check_interval)
                
            except KeyboardInterrupt:
                print("\n Workflow stopped")
                break
            except Exception as e:
                print(f" Error: {e}")
                await asyncio.sleep(60)
    
    async def _process_alert(self, alert: Dict[str, Any]) -> None:
        
        twin_id = alert["twin_id"]
        
        try:
            # Get inventory data and add vendors in one step
            inventory = await self.twin_monitor.get_current_inventory_status(twin_id)
            if not inventory:
                return
            
            inventory["vendors"] = self.vendor_manager.get_vendors_for_material(
                inventory.get("material_type", "raw_material")
            )
            
            # AI decision
            decision = self.ai_agent.make_reorder_decision(inventory)
            
            # Execute if needed
            if decision["should_reorder"]:
                po = self._create_purchase_order(twin_id, decision, inventory)
                if po:
                    self.purchase_orders.append(po)
                    print(f"PO Created: {po['po_id']} - ${po['total_cost']:.2f}")
                    
                    # Update twin with decision
                    await self.twin_monitor.update_twin_with_ai_decision(twin_id, decision)
                    
        except Exception as e:
            print(f"Alert processing failed for {twin_id}: {e}")
    
    def _create_purchase_order(self, twin_id: str, decision: Dict, inventory: Dict) -> Dict[str, Any]:
        
        vendor_id = decision["selected_vendor"]
        quantity = decision["recommended_quantity"]
        
        # Quick availability and cost check
        if not self.vendor_manager.check_vendor_availability(vendor_id, quantity).get("can_fulfill"):
            return None
        
        cost = self.vendor_manager.calculate_order_cost(vendor_id, quantity)
        
        return {
            "po_id": f"PO-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "twin_id": twin_id,
            "product": inventory["product_name"],
            "vendor_id": vendor_id,
            "quantity": quantity,
            "total_cost": cost["total_cost"],
            "urgency": decision["urgency_level"],
            "status": "PENDING",
            "created": datetime.now().isoformat()
        }
    
    def get_summary(self) -> Dict[str, Any]:
        """Get workflow summary - one-liner calculations"""
        return {
            "total_orders": len(self.purchase_orders),
            "total_value": sum(po["total_cost"] for po in self.purchase_orders),
            "pending": sum(1 for po in self.purchase_orders if po["status"] == "PENDING"),
            "recent": self.purchase_orders[-3:] if self.purchase_orders else []
        }

# Simplified runner
async def main():
    
    workflow = EfficientMaterialWorkflow()
    await workflow.run()

if __name__ == "__main__":
    asyncio.run(main())
