from rest_framework import serializers
from modules.inventory.models import Inventory
from modules.warehouse.models import Warehouse
from modules.category.models import Category


class InventorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    
    # Custom method field for more complex data
    stock_status = serializers.SerializerMethodField()
    
    
    class Meta:
        model = Inventory
        fields = [
            'id', 'sku', 'name', 'category', 'category_name',
            'warehouse', 'warehouse_name', 'quantity_on_hand', 
            'reorder_threshold', 'stock_status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_stock_status(self, obj):
        """Custom method to determine stock status"""
        if obj.quantity_on_hand == 0:
            return 'OUT_OF_STOCK'
        elif obj.quantity_on_hand <= obj.reorder_threshold:
            return 'LOW_STOCK'
        else:
            return 'IN_STOCK'


class InventoryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventory
        fields = [
            'sku', 'name', 'category', 'warehouse', 
            'quantity_on_hand', 'reorder_threshold'
        ]
    
    def validate_quantity_on_hand(self, value):
        if value < 0:
            raise serializers.ValidationError("Quantity on hand cannot be negative")
        return value
    
    def validate_reorder_threshold(self, value):
        if value < 0:
            raise serializers.ValidationError("Reorder threshold cannot be negative")
        return value


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
