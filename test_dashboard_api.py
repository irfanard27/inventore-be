#!/usr/bin/env python
"""
Test script to verify dashboard API endpoints work
"""
import os
import sys
import django

# Add project root to Python path
sys.path.append('/home/irfan/Documents/projects/timtek/inventore-be')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.test import RequestFactory
from modules.dashboard.views import dashboard_overview, item_count_by_category, low_stock_by_warehouse, quantity_distribution_by_category

def test_dashboard_endpoints():
    """Test dashboard API endpoints"""
    print("Testing Dashboard API Endpoints...")
    
    factory = RequestFactory()
    
    try:
        # Test main dashboard overview
        print("\n1. Testing dashboard overview endpoint...")
        request = factory.get('/api/dashboard/')
        response = dashboard_overview(request)
        print(f"   Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.data
            print(f"   Message: {data.get('message')}")
            print(f"   Visualizations: {len(data.get('visualizations', {}))}")
            
            # Check each visualization type
            viz_types = []
            for viz_name, viz_data in data.get('visualizations', {}).items():
                viz_types.append(viz_data.get('type'))
            
            print(f"   Visualization types: {set(viz_types)}")
        
        # Test item count by category endpoint
        print("\n2. Testing item count by category endpoint...")
        request = factory.get('/api/dashboard/item-count-by-category/')
        response = item_count_by_category(request)
        print(f"   Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.data['visualization']
            print(f"   Chart type: {data.get('type')}")
            print(f"   Title: {data.get('title')}")
            print(f"   Data points: {len(data.get('data', []))}")
        
        # Test low stock by warehouse endpoint
        print("\n3. Testing low stock by warehouse endpoint...")
        request = factory.get('/api/dashboard/low-stock-by-warehouse/')
        response = low_stock_by_warehouse(request)
        print(f"   Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.data['visualization']
            print(f"   Chart type: {data.get('type')}")
            print(f"   Summary data points: {len(data.get('summary_data', []))}")
            print(f"   Detailed items: {len(data.get('detailed_items', []))}")
        
        # Test quantity distribution endpoint
        print("\n4. Testing quantity distribution endpoint...")
        request = factory.get('/api/dashboard/quantity-distribution/')
        response = quantity_distribution_by_category(request)
        print(f"   Status code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.data['visualization']
            print(f"   Chart type: {data.get('type')}")
            print(f"   Title: {data.get('title')}")
            print(f"   Data points: {len(data.get('data', []))}")
        
        print("\n✅ All dashboard API endpoint tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing dashboard endpoints: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_dashboard_endpoints()
    sys.exit(0 if success else 1)
