"""
Full Workflow Integration Test
Tests the complete system end-to-end
"""
import asyncio
from workflow_orchestrator import EfficientMaterialWorkflow

class WorkflowTester:
    def __init__(self):
        self.workflow = EfficientMaterialWorkflow()
    
    async def test_component_initialization(self):
        """Test: All components initialize correctly"""
        print("🧪 Test: Component Initialization")
        
        try:
            # Check all components exist
            assert self.workflow.ai_agent is not None, "AI Agent not initialized"
            assert self.workflow.twin_monitor is not None, "Twin Monitor not initialized"
            assert self.workflow.vendor_manager is not None, "Vendor Manager not initialized"
            
            print("✅ All components initialized successfully")
            return True
        except Exception as e:
            print(f"❌ Component initialization failed: {e}")
            return False
    
    def test_vendor_system(self):
        """Test: Vendor system works"""
        print("\n🧪 Test: Vendor System")
        
        try:
            # Test vendor lookup
            vendors = self.workflow.vendor_manager.get_vendors_for_material("raw_material")
            assert len(vendors) > 0, "No vendors found"
            
            # Test availability check
            vendor_id = vendors[0]["vendor_id"]
            availability = self.workflow.vendor_manager.check_vendor_availability(vendor_id, 100)
            assert "available" in availability, "Availability check failed"
            
            # Test cost calculation
            cost = self.workflow.vendor_manager.calculate_order_cost(vendor_id, 100)
            assert "total_cost" in cost, "Cost calculation failed"
            assert cost["total_cost"] > 0, "Invalid cost calculation"
            
            print(f"✅ Vendor system working - Found {len(vendors)} vendors")
            return True
        except Exception as e:
            print(f"❌ Vendor system test failed: {e}")
            return False
    
    async def test_azure_connection(self):
        """Test: Azure Digital Twins connection"""
        print("\n🧪 Test: Azure Digital Twins Connection")
        
        try:
            # Try to scan twins
            status = await self.workflow.twin_monitor.scan_all_inventory_twins()
            
            print(f"✅ Azure connection working - Found {len(status)} inventory items")
            
            if len(status) > 0:
                print("   Sample items:")
                for item in status[:3]:  # Show first 3 items
                    print(f"     - {item.get('product_name', 'Unknown')}: {item.get('current_stock', 0)} units")
            
            return True
        except Exception as e:
            print(f"❌ Azure connection test failed: {e}")
            print("   Note: Make sure your Azure credentials are set in .env file")
            return False
    
    def test_purchase_order_creation(self):
        """Test: Purchase order creation logic"""
        print("\n🧪 Test: Purchase Order Creation")
        
        try:
            # Create test decision
            test_decision = {
                "should_reorder": True,
                "recommended_quantity": 150,
                "selected_vendor": "STEEL_CORP_001",  # Use known vendor ID
                "urgency_level": "HIGH",
                "reasoning": "Test purchase order creation"
            }
            
            test_inventory = {
                "product_name": "Test Steel Material",
                "material_type": "raw_material"
            }
            
            # Create purchase order
            po = self.workflow._create_purchase_order("test-twin-001", test_decision, test_inventory)
            
            if po:
                assert "po_id" in po, "Purchase order missing ID"
                assert "total_cost" in po, "Purchase order missing cost"
                assert po["quantity"] == 150, "Purchase order quantity incorrect"
                
                print(f"✅ Purchase order created successfully")
                print(f"   PO ID: {po['po_id']}")
                print(f"   Cost: ${po['total_cost']:.2f}")
                return True
            else:
                print("❌ Purchase order creation returned None")
                return False
                
        except Exception as e:
            print(f"❌ Purchase order test failed: {e}")
            return False
    
    async def run_all_tests(self):
        """Run complete integration test suite"""
        print("🎯 Full Workflow Integration Tests")
        print("=" * 50)
        
        tests = [
            ("Component Initialization", await self.test_component_initialization()),
            ("Vendor System", self.test_vendor_system()),
            ("Azure Connection", await self.test_azure_connection()),
            ("Purchase Order Creation", self.test_purchase_order_creation())
        ]
        
        passed_tests = sum(1 for _, result in tests if result)
        total_tests = len(tests)
        
        print(f"\n📊 Integration Test Summary:")
        print(f"   Tests Passed: {passed_tests}/{total_tests}")
        
        for test_name, result in tests:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"   {status} {test_name}")
        
        if passed_tests == total_tests:
            print("\n🎉 All integration tests passed! Your system is ready.")
        else:
            print(f"\n⚠️ {total_tests - passed_tests} test(s) failed. Check the errors above.")

async def main():
    tester = WorkflowTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
