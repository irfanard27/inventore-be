#!/usr/bin/env python
"""
Simple test script to verify dashboard endpoints work
"""
import os
import sys
import django

# Add project root to Python path
sys.path.append('/home/irfan/Documents/projects/timtek/inventore-be')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from services.dashboard_service import DashboardService

def test_dashboard_service():
    """Test dashboard service methods"""
    print("Testing Dashboard Service...")
    
    try:
        # Test item count by category
        print("\n1. Testing item count by category...")
        category_data = DashboardService.get_item_count_by_category()
        print(f"   Found {len(category_data)} categories")
        for item in category_data:
            print(f"   - {item['category__name']}: {item['count']} items")
        
        # Test low stock items by warehouse
        print("\n2. Testing low stock items by warehouse...")
        low_stock_data = DashboardService.get_low_stock_items_by_warehouse()
        print(f"   Low stock summary: {len(low_stock_data['summary'])} warehouses")
        print(f"   Low stock detailed items: {len(low_stock_data['detailed_items'])} items")
        
        # Test quantity distribution
        print("\n3. Testing quantity distribution by category...")
        quantity_data = DashboardService.get_quantity_distribution_by_category()
        print(f"   Found {len(quantity_data)} categories")
        for item in quantity_data:
            print(f"   - {item['category__name']}: {item['total_quantity']} total quantity")
        
        # Test stock status overview
        print("\n4. Testing stock status overview...")
        stock_status = DashboardService.get_stock_status_overview()
        print(f"   Stock status categories: {len(stock_status)}")
        for status in stock_status:
            print(f"   - {status['status']}: {status['count']} items")
        
        # Test warehouse summary
        print("\n5. Testing warehouse inventory summary...")
        warehouse_summary = DashboardService.get_warehouse_inventory_summary()
        print(f"   Found {len(warehouse_summary)} warehouses")
        for warehouse in warehouse_summary:
            print(f"   - {warehouse['warehouse__name']}: {warehouse['total_items']} items, {warehouse['total_quantity']} quantity")
        
        # Test top items
        print("\n6. Testing top items by quantity...")
        top_items = DashboardService.get_top_moving_items()
        print(f"   Top {len(top_items)} items:")
        for item in top_items[:3]:  # Show top 3
            print(f"   - {item.name}: {item.quantity_on_hand} units")
        
        # Test full dashboard data
        print("\n7. Testing full dashboard data...")
        dashboard_data = DashboardService.get_dashboard_data()
        print(f"   Dashboard data contains {len(dashboard_data)} sections")
        
        print("\n✅ All dashboard service tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing dashboard service: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_dashboard_service()
    sys.exit(0 if success else 1)
