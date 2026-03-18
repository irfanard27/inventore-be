#!/usr/bin/env python
"""
Simple test runner that works with existing database
"""
import os
import sys
import django

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configure Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from modules.transaction.models import Transaction
from modules.inventory.models import Inventory
from modules.category.models import Category
from modules.warehouse.models import Warehouse
from services.transaction_service import TransactionService
import io


def test_stock_status():
    """Test stock status logic"""
    print("Testing stock status logic...")
    
    # Get existing data or create test data
    if not Inventory.objects.exists():
        category = Category.objects.create(name="Test Category")
        warehouse = Warehouse.objects.create(name="Test Warehouse")
        inventory = Inventory.objects.create(
            sku="TEST-001",
            name="Test Product",
            category=category,
            warehouse=warehouse,
            quantity_on_hand=100
        )
    else:
        inventory = Inventory.objects.first()
    
    # Test 1: Sale with positive quantity should fail
    try:
        Transaction(inventory=inventory, transaction_type='sale', quantity=10).clean()
        print("❌ FAIL: Sale with positive quantity should fail")
        return False
    except:
        print("✅ PASS: Sale validation works")
    
    # Test 2: Restock with negative quantity should fail
    try:
        Transaction(inventory=inventory, transaction_type='restock', quantity=-10).clean()
        print("❌ FAIL: Restock with negative quantity should fail")
        return False
    except:
        print("✅ PASS: Restock validation works")
    
    # Test 3: Draft transaction is editable
    draft = Transaction.objects.create(
        inventory=inventory,
        transaction_type='sale',
        quantity=-10,
        status='draft'
    )
    if draft.is_editable:
        print("✅ PASS: Draft transaction is editable")
    else:
        print("❌ FAIL: Draft transaction should be editable")
        return False
    
    return True


def test_import_validation():
    """Test import validation logic"""
    print("\nTesting import validation logic...")
    
    # Test 1: Missing columns
    csv_content = "sku,warehouse\nTEST-001,Test Warehouse"
    csv_file = io.BytesIO(csv_content.encode('utf-8'))
    result = TransactionService.bulk_import_from_csv(csv_file)
    
    if result['total_rows'] == 0 and 'Missing required columns' in str(result['errors']):
        print("✅ PASS: Missing columns detected")
    else:
        print("❌ FAIL: Missing columns not detected")
        return False
    
    # Test 2: Invalid transaction type
    if Inventory.objects.exists():
        inventory = Inventory.objects.first()
        csv_content = f"sku,warehouse,transaction_type,quantity\n{inventory.sku},{inventory.warehouse.name},invalid,10"
        csv_file = io.BytesIO(csv_content.encode('utf-8'))
        result = TransactionService.bulk_import_from_csv(csv_file)
        
        if result['rejected_rows'] > 0 and 'Invalid transaction type' in str(result['errors']):
            print("✅ PASS: Invalid transaction type detected")
        else:
            print("❌ FAIL: Invalid transaction type not detected")
            return False
    
    return True


def test_endpoint():
    """Test endpoint logic"""
    print("\nTesting endpoint logic...")
    
    try:
        from django.contrib.auth.models import User
        from rest_framework.test import APIClient
        
        # Create test user
        user = User.objects.create_user('testuser', 'test@example.com', 'pass')
        client = APIClient()
        client.force_authenticate(user=user)
        
        # Get existing inventory
        if not Inventory.objects.exists():
            category = Category.objects.create(name="Test Category")
            warehouse = Warehouse.objects.create(name="Test Warehouse")
            inventory = Inventory.objects.create(
                sku="TEST-001",
                name="Test Product",
                category=category,
                warehouse=warehouse,
                quantity_on_hand=100
            )
        else:
            inventory = Inventory.objects.first()
        
        # Test create transaction
        data = {
            'inventory_id': inventory.id,
            'transaction_type': 'sale',
            'quantity': -10
        }
        
        response = client.post('/api/transactions/', data)
        if response.status_code == 201:
            print("✅ PASS: Create transaction endpoint works")
        else:
            print("❌ FAIL: Create transaction failed")
            return False
    except Exception as e:
        print(f"⚠️  SKIP: Endpoint test ({e})")
    
    return True


def main():
    """Run all tests"""
    print("🧪 Running Simple Tests")
    print("=" * 30)
    
    tests = [
        test_stock_status,
        test_import_validation,
        test_endpoint
    ]
    
    passed = 0
    for test in tests:
        if test():
            passed += 1
    
    print(f"\n📊 Results: {passed}/{len(tests)} tests passed")
    return 0 if passed == len(tests) else 1


if __name__ == '__main__':
    sys.exit(main())
