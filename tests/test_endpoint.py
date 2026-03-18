from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from modules.category.models import Category
from modules.warehouse.models import Warehouse
from modules.inventory.models import Inventory
from services.transaction_service import TransactionService


class EndpointTest(TestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('testuser', 'test@example.com', 'pass')
        self.client.force_authenticate(user=self.user)
        
        self.category = Category.objects.create(name="Test Category")
        self.warehouse = Warehouse.objects.create(name="Test Warehouse")
        self.inventory = Inventory.objects.create(
            sku="TEST-001",
            name="Test Product",
            category=self.category,
            warehouse=self.warehouse,
            quantity_on_hand=100
        )
    
    def test_complete_transaction_endpoint_success(self):
        """Complete transaction endpoint should work"""
        # Create draft transaction
        transaction = TransactionService.create_draft_transaction(
            inventory_id=self.inventory.id,
            transaction_type='sale',
            quantity=-10
        )
        
        # Complete via API
        response = self.client.post(f'/api/transactions/{transaction.id}/complete/')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['transaction']['status'], 'completed')
        
        # Check inventory updated
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity_on_hand, 90)
    
    def test_complete_transaction_endpoint_insufficient_stock(self):
        """Complete transaction with insufficient stock should fail"""
        # Create inventory with low stock
        low_stock = Inventory.objects.create(
            sku="LOW-001",
            name="Low Stock",
            category=self.category,
            warehouse=self.warehouse,
            quantity_on_hand=5
        )
        
        # Create draft transaction that would result in negative stock
        transaction = TransactionService.create_draft_transaction(
            inventory_id=low_stock.id,
            transaction_type='sale',
            quantity=-10
        )
        
        # Try to complete via API
        response = self.client.post(f'/api/transactions/{transaction.id}/complete/')
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('Insufficient stock', response.data['error'])
    
    def test_list_transactions_endpoint(self):
        """List transactions endpoint should work"""
        # Create test transaction
        TransactionService.create_draft_transaction(
            inventory_id=self.inventory.id,
            transaction_type='sale',
            quantity=-10
        )
        
        response = self.client.get('/api/transactions/')
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('transactions', response.data)
        self.assertEqual(len(response.data['transactions']), 1)
