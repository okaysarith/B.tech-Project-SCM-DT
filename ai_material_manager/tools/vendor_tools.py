"""
Vendor management tools for the AI agent
Since you don't have a database, this creates a simple vendor system
"""
from typing import List, Dict, Any
import json

class VendorManager:
    def __init__(self):
        """Initialize with default vendor data (you can expand this)"""
        self.vendors = {
            "raw_materials": [
                {
                    "vendor_id": "STEEL_CORP_001",
                    "name": "Steel Corporation Ltd",
                    "specializes_in": ["steel", "raw_materials", "metal_sheets"],
                    "price_per_unit": 15.50,
                    "lead_time_days": 3,
                    "reliability_score": 0.95,
                    "min_order_quantity": 100,
                    "payment_terms": "Net 30",
                    "contact_email": "orders@steelcorp.com",
                    "available_stock": 5000
                },
                {
                    "vendor_id": "QUICK_SUPPLY_002", 
                    "name": "Quick Supply Co",
                    "specializes_in": ["emergency_supplies", "fast_delivery"],
                    "price_per_unit": 18.75,
                    "lead_time_days": 1,
                    "reliability_score": 0.88,
                    "min_order_quantity": 50,
                    "payment_terms": "Net 15", 
                    "contact_email": "rush@quicksupply.com",
                    "available_stock": 1200
                },
                {
                    "vendor_id": "BUDGET_MAT_003",
                    "name": "Budget Materials Inc",
                    "specializes_in": ["bulk_orders", "cost_effective"],
                    "price_per_unit": 12.25,
                    "lead_time_days": 7,
                    "reliability_score": 0.82,
                    "min_order_quantity": 200,
                    "payment_terms": "Net 45",
                    "contact_email": "bulk@budgetmat.com", 
                    "available_stock": 8000
                }
            ],
            "components": [
                {
                    "vendor_id": "COMP_TECH_001",
                    "name": "Component Technologies",
                    "specializes_in": ["electronic_components", "sensors"],
                    "price_per_unit": 25.00,
                    "lead_time_days": 5,
                    "reliability_score": 0.92,
                    "min_order_quantity": 25,
                    "payment_terms": "Net 30",
                    "contact_email": "orders@comptech.com",
                    "available_stock": 2000
                }
            ]
        }
    
    def get_vendors_for_material(self, material_type: str) -> List[Dict[str, Any]]:
        """Get available vendors for a specific material type"""
        material_key = self._map_material_to_category(material_type)
        return self.vendors.get(material_key, self.vendors["raw_materials"])
    
    def check_vendor_availability(self, vendor_id: str, requested_quantity: int) -> Dict[str, Any]:
        """Check if vendor can fulfill the order"""
        vendor = self._find_vendor_by_id(vendor_id)
        if not vendor:
            return {"available": False, "reason": "Vendor not found"}
        
        if vendor["available_stock"] >= requested_quantity:
            return {
                "available": True,
                "can_fulfill": True,
                "available_quantity": vendor["available_stock"],
                "estimated_delivery": self._calculate_delivery_date(vendor["lead_time_days"])
            }
        else:
            return {
                "available": True,
                "can_fulfill": False,
                "available_quantity": vendor["available_stock"],
                "shortfall": requested_quantity - vendor["available_stock"],
                "reason": f"Only {vendor['available_stock']} units available, need {requested_quantity}"
            }
    
    def calculate_order_cost(self, vendor_id: str, quantity: int) -> Dict[str, Any]:
        """Calculate total cost including shipping and taxes"""
        vendor = self._find_vendor_by_id(vendor_id)
        if not vendor:
            return {"error": "Vendor not found"}
        
        unit_cost = vendor["price_per_unit"]
        subtotal = unit_cost * quantity
        shipping = self._calculate_shipping(quantity, vendor["lead_time_days"])
        tax = subtotal * 0.08  # 8% tax
        total = subtotal + shipping + tax
        
        return {
            "unit_price": unit_cost,
            "quantity": quantity,
            "subtotal": subtotal,
            "shipping": shipping,
            "tax": tax,
            "total_cost": total,
            "payment_terms": vendor["payment_terms"]
        }
    
    def _map_material_to_category(self, material_type: str) -> str:
        """Map material types to vendor categories"""
        material_lower = material_type.lower()
        if any(word in material_lower for word in ["component", "electronic", "sensor"]):
            return "components"
        else:
            return "raw_materials"
    
    def _find_vendor_by_id(self, vendor_id: str) -> Dict[str, Any]:
        """Find vendor by ID across all categories"""
        for category in self.vendors.values():
            for vendor in category:
                if vendor["vendor_id"] == vendor_id:
                    return vendor
        return None
    
    def _calculate_delivery_date(self, lead_time_days: int) -> str:
        """Calculate estimated delivery date"""
        from datetime import datetime, timedelta
        delivery_date = datetime.now() + timedelta(days=lead_time_days)
        return delivery_date.strftime("%Y-%m-%d")
    
    def _calculate_shipping(self, quantity: int, lead_time: int) -> float:
        """Calculate shipping cost based on quantity and urgency"""
        base_shipping = 50.0
        if lead_time <= 2:  # Rush shipping
            return base_shipping * 2.5 + (quantity * 0.5)
        elif lead_time <= 5:  # Standard shipping
            return base_shipping + (quantity * 0.25)
        else:  # Economy shipping
            return base_shipping * 0.7 + (quantity * 0.15)

# Test the vendor system
if __name__ == "__main__":
    vm = VendorManager()
    
    # Test vendor lookup
    vendors = vm.get_vendors_for_material("steel")
    print("Available vendors:")
    for v in vendors:
        print(f"- {v['name']}: ${v['price_per_unit']}/unit, {v['lead_time_days']} days")
    
    # Test availability check
    availability = vm.check_vendor_availability("STEEL_CORP_001", 150)
    print(f"\nAvailability check: {availability}")
    
    # Test cost calculation
    cost = vm.calculate_order_cost("STEEL_CORP_001", 150)
    print(f"\nCost calculation: {cost}")
