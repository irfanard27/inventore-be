from django.test import TestCase
from modules.category.models import Category
from modules.warehouse.models import Warehouse
from modules.inventory.models import Inventory
from services.transaction_service import TransactionService
import io


class ImportValidationTest(TestCase):
    
    def setUp(self):
        self.category = Category.objects.create(name="Test Category")
        self.warehouse = Warehouse.objects.create(name="Test Warehouse")
        self.inventory = Inventory.objects.create(
            sku="TEST-001",
            name="Test Product",
            category=self.category,
            warehouse=self.warehouse,
            quantity_on_hand=100
        )
    
    def test_missing_required_columns(self):
        """CSV missing required columns should fail"""
        csv_content = "sku,warehouse\nTEST-001,Test Warehouse"
        csv_file = io.BytesIO(csv_content.encode('utf-8'))
        
        result = TransactionService.bulk_import_from_csv(csv_file)
        
        self.assertEqual(result['total_rows'], 0)
        self.assertIn('Missing required columns', str(result['errors']))
    
    def test_invalid_transaction_type(self):
        """Invalid transaction type should fail"""
        csv_content = "sku,warehouse,transaction_type,quantity\nTEST-001,Test Warehouse,invalid,10"
        csv_file = io.BytesIO(csv_content.encode('utf-8'))
        
        result = TransactionService.bulk_import_from_csv(csv_file)
        
        self.assertEqual(result['rejected_rows'], 1)
        self.assertIn('Invalid transaction type', str(result['errors']))
    
    def test_insufficient_stock_for_sale(self):
        """Sale with insufficient stock should fail"""
        # Create inventory with low stock
        low_stock = Inventory.objects.create(
            sku="LOW-001",
            name="Low Stock",
            category=self.category,
            warehouse=self.warehouse,
            quantity_on_hand=5
        )
        
        csv_content = f"sku,warehouse,transaction_type,quantity\nLOW-001,Test Warehouse,sale,-10"
        csv_file = io.BytesIO(csv_content.encode('utf-8'))
        
        result = TransactionService.bulk_import_from_csv(csv_file)
        
        self.assertEqual(result['rejected_rows'], 1)
        self.assertIn('Insufficient stock', str(result['errors']))
