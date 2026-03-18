from django.test import TestCase
from modules.category.models import Category
from modules.warehouse.models import Warehouse
from modules.inventory.models import Inventory
from modules.transaction.models import Transaction


class StockStatusTest(TestCase):
    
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
    
    def test_sale_transaction_must_have_negative_quantity(self):
        """Sale transactions must have negative quantity"""
        transaction = Transaction(
            inventory=self.inventory,
            transaction_type='sale',
            quantity=10  # Positive - should fail
        )
        
        with self.assertRaises(Exception):
            transaction.clean()
    
    def test_restock_transaction_must_have_positive_quantity(self):
        """Restock transactions must have positive quantity"""
        transaction = Transaction(
            inventory=self.inventory,
            transaction_type='restock',
            quantity=-10  # Negative - should fail
        )
        
        with self.assertRaises(Exception):
            transaction.clean()
    
    def test_draft_transaction_is_editable(self):
        """Draft transactions should be editable"""
        draft = Transaction.objects.create(
            inventory=self.inventory,
            transaction_type='sale',
            quantity=-10,
            status='draft'
        )
        
        self.assertTrue(draft.is_editable)
        self.assertTrue(draft.can_be_completed)
