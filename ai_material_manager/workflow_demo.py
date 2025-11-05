"""
AI Material Management Workflow - Demo Version
Uses mock data for smooth demonstration without Azure authentication issues
"""
import asyncio
from datetime import datetime
from typing import Dict, List, Any

from inventory_decision import MaterialManagerAgent
from tools.vendor_tools import VendorManager

class MockDigitalTwinMonitor:
    """Mock Azure Digital Twins for demo purposes"""
    
    def __init__(self):
        print("📝 Using Demo Mode (Mock Azure Digital Twins)")
        
        # Demo inventory data - some items need reordering
        self.inventory_items = [
            {
                "twin_id": "steel-storage-001",
                "product_name": "Steel Raw Material",
                "current_stock": 15,         # LOW - needs reorder
                "reorder_point": 50,
                "daily_usage": 8,
                "material_type": "raw_material",
                "needs_attention": True
            },
            {
                "twin_id": "component-mfg-002", 
                "product_name": "Electronic Components",
                "current_stock": 25,         # LOW - needs reorder
                "reorder_point": 40,
                "daily_usage": 5,
                "material_type": "component", 
                "needs_attention": True
            },
            {
                "twin_id": "cnc-tools-003",
                "product_name": "CNC Cutting Tools", 
                "current_stock": 80,         # OK - no reorder needed
                "reorder_point": 30,
                "daily_usage": 3,
                "material_type": "tools",
                "needs_attention": False
            },
            {
                "twin_id": "packaging-004",
                "product_name": "Packaging Materials",
                "current_stock": 5,          # CRITICAL - urgent reorder
                "reorder_point": 25,
                "daily_usage": 12,
                "material_type": "packaging",
                "needs_attention": True
            }
        ]
    
    async def scan_all_inventory_twins(self):
        """Return items that need attention"""
        print(f"🔍 Scanning {len(self.inventory_items)} inventory items...")
        
        alerts = []
        for item in self.inventory_items:
            if item["needs_attention"]:
                alerts.append(item)
        
        print(f"📊 Found {len(alerts)} items needing attention")
        return alerts
    
    async def get_current_inventory_status(self, twin_id: str):
        """Get detailed status for specific item"""
        for item in self.inventory_items:
            if item["twin_id"] == twin_id:
                # Add additional details for AI analysis
                item.update({
                    "lead_time_days": 5,
                    "last_order_date": "2025-08-15",
                    "unit_cost": 12.50,
                    "location": "Main Warehouse"
                })
                return item
        return {}
    
    async def update_twin_with_ai_decision(self, twin_id: str, decision: Dict):
        """Mock update - just log the decision"""
        print(f"📝 Updated {twin_id} with AI recommendation")

class DemoMaterialWorkflow:
    """Demo version of material management workflow"""
    
    def __init__(self):
        print("🏭 Initializing AI Material Management Demo...")
        self.ai_agent = MaterialManagerAgent()
        self.twin_monitor = MockDigitalTwinMonitor()
        self.vendor_manager = VendorManager()
        self.purchase_orders = []
        print("✅ Demo system ready!")
    
    async def run_demo(self, cycles=3):
        """Run demo for specified number of cycles"""
        print(f"\n🚀 Starting {cycles}-cycle demo...")
        print("=" * 60)
        
        for cycle in range(1, cycles + 1):
            print(f"\n🔄 CYCLE {cycle}/{cycles} - {datetime.now().strftime('%H:%M:%S')}")
            print("-" * 40)
            
            try:
                # Scan for alerts
                alerts = await self.twin_monitor.scan_all_inventory_twins()
                
                if alerts:
                    # Process each alert
                    for i, alert in enumerate(alerts, 1):
                        print(f"\n📦 PROCESSING ITEM {i}/{len(alerts)}")
                        await self._process_alert_demo(alert)
                else:
                    print("✅ All inventory levels are adequate")
                
                # Show summary after each cycle
                self._show_cycle_summary()
                
                if cycle < cycles:
                    print(f"\n⏳ Waiting 10 seconds before next cycle...")
                    await asyncio.sleep(10)
                
            except KeyboardInterrupt:
                print(f"\n🛑 Demo stopped by user after {cycle} cycles")
                break
            except Exception as e:
                print(f"❌ Error in cycle {cycle}: {e}")
        
        self._show_final_summary()
    
    async def _process_alert_demo(self, alert):
        """Process single alert with detailed logging for demo"""
        twin_id = alert["twin_id"]
        product_name = alert["product_name"]
        
        print(f"🚨 LOW STOCK: {product_name}")
        print(f"   📊 Current: {alert['current_stock']} units")
        print(f"   📊 Reorder Point: {alert['reorder_point']} units")
        print(f"   📊 Daily Usage: {alert['daily_usage']} units/day")
        
        try:
            # Get detailed data
            inventory = await self.twin_monitor.get_current_inventory_status(twin_id)
            
            # Add vendor options
            vendors = self.vendor_manager.get_vendors_for_material(
                inventory.get("material_type", "raw_material")
            )
            inventory["vendors"] = vendors
            
            print(f"   🏪 Available Vendors: {len(vendors)}")
            
            # AI makes decision
            print(f"   🤖 AI Agent analyzing...")
            decision = self.ai_agent.make_reorder_decision(inventory)
            
            # Show AI decision
            print(f"   🧠 AI Decision: {'REORDER' if decision['should_reorder'] else 'NO ACTION'}")
            
            if decision["should_reorder"]:
                print(f"      📦 Quantity: {decision['recommended_quantity']} units")
                print(f"      🏪 Vendor: {decision['selected_vendor']}")
                print(f"      ⚡ Urgency: {decision['urgency_level']}")
                print(f"      💰 Est. Cost: ${decision.get('estimated_cost', 0):.2f}")
                print(f"      💭 Reasoning: {decision['reasoning'][:80]}...")
                
                # Create purchase order
                po = self._create_demo_purchase_order(twin_id, decision, inventory)
                if po:
                    self.purchase_orders.append(po)
                    print(f"      📋 PO Created: {po['po_id']}")
                
                # Update twin
                await self.twin_monitor.update_twin_with_ai_decision(twin_id, decision)
            else:
                print(f"      💭 Reasoning: {decision['reasoning'][:80]}...")
                
        except Exception as e:
            print(f"   ❌ Error processing {product_name}: {e}")
    
    def _create_demo_purchase_order(self, twin_id, decision, inventory):
        """Create demo purchase order"""
        vendor_id = decision["selected_vendor"]
        quantity = decision["recommended_quantity"]
        
        # Check availability
        availability = self.vendor_manager.check_vendor_availability(vendor_id, quantity)
        if not availability.get("can_fulfill"):
            print(f"      ⚠️ Vendor cannot fulfill full order")
            return None
        
        # Calculate cost
        cost = self.vendor_manager.calculate_order_cost(vendor_id, quantity)
        
        return {
            "po_id": f"PO-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "twin_id": twin_id,
            "product": inventory["product_name"],
            "vendor_id": vendor_id,
            "quantity": quantity,
            "total_cost": cost["total_cost"],
            "urgency": decision["urgency_level"],
            "status": "APPROVED", 
            "created": datetime.now().strftime('%H:%M:%S')
        }
    
    def _show_cycle_summary(self):
        """Show summary after each cycle"""
        if self.purchase_orders:
            recent_pos = [po for po in self.purchase_orders if po["created"] == datetime.now().strftime('%H:%M:%S')]
            if recent_pos:
                total_cost = sum(po["total_cost"] for po in recent_pos)
                print(f"\n📋 Cycle Summary: {len(recent_pos)} orders, ${total_cost:,.2f} total")
    
    def _show_final_summary(self):
        """Show final demo summary"""
        print("\n" + "=" * 60)
        print("🏁 DEMO COMPLETE - FINAL SUMMARY")
        print("=" * 60)
        
        if self.purchase_orders:
            total_orders = len(self.purchase_orders)
            total_value = sum(po["total_cost"] for po in self.purchase_orders)
            
            print(f"📊 Total Purchase Orders: {total_orders}")
            print(f"💰 Total Value: ${total_value:,.2f}")
            print("\n📋 Orders Created:")
            
            for po in self.purchase_orders:
                print(f"   • {po['po_id']}: {po['product']} - {po['quantity']} units - ${po['total_cost']:,.2f}")
        else:
            print("ℹ️ No purchase orders were needed")
        
        print("\n🎉 AI Material Management Demo Successfully Completed!")

async def main():
    """Run the demo"""
    demo = DemoMaterialWorkflow()
    
    print("\n🎯 AI Material Management System Demo")
    print("This demo shows how AI automatically manages inventory:")
    print("1. Monitors stock levels")
    print("2. Detects low stock situations") 
    print("3. AI analyzes and makes reorder decisions")
    print("4. Selects best vendors and calculates costs")
    print("5. Generates purchase orders automatically")
    
    # Run 3 cycles to show the system working
    await demo.run_demo(cycles=3)

if __name__ == "__main__":
    asyncio.run(main())
