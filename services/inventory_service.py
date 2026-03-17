from modules.inventory.models import Inventory
from modules.category.models import Category
from modules.warehouse.models import Warehouse
from django.db import models


class InventoryService:
    
    @staticmethod
    def create_inventory_item(sku, name, category_id, warehouse_id, quantity_on_hand=0, reorder_threshold=0):
        """Create a new inventory item"""
        # Check if SKU already exists
        if Inventory.objects.filter(sku=sku).exists():
            raise ValueError("Inventory item with this SKU already exists")
        
        # Validate category exists
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise ValueError("Category not found")
        
        # Validate warehouse exists
        try:
            warehouse = Warehouse.objects.get(id=warehouse_id)
        except Warehouse.DoesNotExist:
            raise ValueError("Warehouse not found")
        
        inventory = Inventory.objects.create(
            sku=sku,
            name=name,
            category=category,
            warehouse=warehouse,
            quantity_on_hand=quantity_on_hand,
            reorder_threshold=reorder_threshold
        )
        return inventory
    
    @staticmethod
    def get_all_inventory():
        """Get all inventory items"""
        return Inventory.objects.select_related('category', 'warehouse').all()
    
    @staticmethod
    def get_inventory_by_id(inventory_id):
        """Get inventory item by ID"""
        try:
            return Inventory.objects.select_related('category', 'warehouse').get(id=inventory_id)
        except Inventory.DoesNotExist:
            raise ValueError("Inventory item not found")
    
    @staticmethod
    def get_inventory_by_sku(sku):
        """Get inventory item by SKU"""
        try:
            return Inventory.objects.select_related('category', 'warehouse').get(sku=sku)
        except Inventory.DoesNotExist:
            raise ValueError("Inventory item not found")
    
    @staticmethod
    def update_inventory(inventory_id, sku=None, name=None, category_id=None, warehouse_id=None, quantity_on_hand=None, reorder_threshold=None):
        """Update inventory item"""
        try:
            inventory = Inventory.objects.get(id=inventory_id)
        except Inventory.DoesNotExist:
            raise ValueError("Inventory item not found")
        
        # Update SKU if provided and different
        if sku and sku != inventory.sku:
            if Inventory.objects.filter(sku=sku).exists():
                raise ValueError("Inventory item with this SKU already exists")
            inventory.sku = sku
        
        # Update other fields
        if name is not None:
            inventory.name = name
        
        if category_id is not None:
            try:
                category = Category.objects.get(id=category_id)
                inventory.category = category
            except Category.DoesNotExist:
                raise ValueError("Category not found")
        
        if warehouse_id is not None:
            try:
                warehouse = Warehouse.objects.get(id=warehouse_id)
                inventory.warehouse = warehouse
            except Warehouse.DoesNotExist:
                raise ValueError("Warehouse not found")
        
        if quantity_on_hand is not None:
            if quantity_on_hand < 0:
                raise ValueError("Quantity on hand cannot be negative")
            inventory.quantity_on_hand = quantity_on_hand
        
        if reorder_threshold is not None:
            if reorder_threshold < 0:
                raise ValueError("Reorder threshold cannot be negative")
            inventory.reorder_threshold = reorder_threshold
        
        inventory.save()
        return inventory
    
    @staticmethod
    def delete_inventory(inventory_id):
        """Delete inventory item"""
        try:
            inventory = Inventory.objects.get(id=inventory_id)
            inventory.delete()
            return True
        except Inventory.DoesNotExist:
            raise ValueError("Inventory item not found")
    
    @staticmethod
    def search_inventory(search=None, category_id=None, warehouse_id=None, stock_status=None, sort_by=None):
        """Advanced search and filter inventory items"""
        from django.db.models import Q
        
        queryset = Inventory.objects.select_related('category', 'warehouse')
        
        # Search by name or SKU
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(sku__icontains=search)
            )
        
        # Filter by category
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        # Filter by warehouse
        if warehouse_id:
            queryset = queryset.filter(warehouse_id=warehouse_id)
        
        # Filter by stock status
        if stock_status:
            if stock_status == 'in_stock':
                queryset = queryset.filter(quantity_on_hand__gt=models.F('reorder_threshold'))
            elif stock_status == 'low_stock':
                queryset = queryset.filter(
                    quantity_on_hand__lte=models.F('reorder_threshold'),
                    quantity_on_hand__gt=0
                )
            elif stock_status == 'out_of_stock':
                queryset = queryset.filter(quantity_on_hand=0)
        
        # Sorting
        if sort_by:
            if sort_by == 'name':
                queryset = queryset.order_by('name')
            elif sort_by == 'quantity':
                queryset = queryset.order_by('-quantity_on_hand')
            elif sort_by == 'updated':
                queryset = queryset.order_by('-updated_at')
            elif sort_by == 'created':
                queryset = queryset.order_by('-created_at')
            else:
                queryset = queryset.order_by('-updated_at')  # Default sort
        else:
            queryset = queryset.order_by('-updated_at')  # Default sort
        
        return queryset

    @staticmethod
    def get_low_stock_items():
        """Get items that need reordering (quantity <= reorder_threshold)"""
        return Inventory.objects.filter(
            quantity_on_hand__lte=models.F('reorder_threshold')
        ).select_related('category', 'warehouse')
    
    @staticmethod
    def get_inventory_by_warehouse(warehouse_id):
        """Get all inventory items in a specific warehouse"""
        return Inventory.objects.filter(
            warehouse_id=warehouse_id
        ).select_related('category', 'warehouse')
    
    @staticmethod
    def get_inventory_by_category(category_id):
        """Get all inventory items in a specific category"""
        return Inventory.objects.filter(
            category_id=category_id
        ).select_related('category', 'warehouse')