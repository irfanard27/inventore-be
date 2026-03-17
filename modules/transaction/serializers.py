from rest_framework import serializers
from modules.transaction.models import Transaction
from modules.inventory.models import Inventory


class TransactionSerializer(serializers.ModelSerializer):
    inventory_sku = serializers.CharField(source='inventory.sku', read_only=True)
    inventory_name = serializers.CharField(source='inventory.name', read_only=True)
    warehouse_name = serializers.CharField(source='inventory.warehouse.name', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'inventory', 'inventory_sku', 'inventory_name', 'warehouse_name',
            'transaction_type', 'quantity', 'timestamp', 'notes', 'status', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TransactionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating draft transactions"""
    inventory_sku = serializers.CharField(write_only=True)
    
    class Meta:
        model = Transaction
        fields = ['inventory_sku', 'transaction_type', 'quantity', 'timestamp', 'notes']
    
    def validate_inventory_sku(self, value):
        """Validate SKU exists"""
        try:
            inventory = Inventory.objects.get(sku=value)
            return inventory
        except Inventory.DoesNotExist:
            raise serializers.ValidationError(f"SKU '{value}' not found")
    
    def validate(self, data):
        """Validate transaction data"""
        transaction_type = data.get('transaction_type')
        quantity = data.get('quantity')
        
        if transaction_type == 'sale' and quantity > 0:
            raise serializers.ValidationError("Sale transactions must have negative quantity")
        elif transaction_type == 'restock' and quantity < 0:
            raise serializers.ValidationError("Restock transactions must have positive quantity")
        
        # Note: We don't check insufficient stock here since it's a draft
        # Stock validation happens during completion
        
        return data
    
    def create(self, validated_data):
        """Create draft transaction with inventory from SKU"""
        inventory = validated_data.pop('inventory_sku')
        return Transaction.objects.create(inventory=inventory, status='draft', **validated_data)


class TransactionUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating draft transactions only"""
    class Meta:
        model = Transaction
        fields = ['transaction_type', 'quantity', 'timestamp', 'notes']
    
    def validate(self, data):
        """Validate transaction data"""
        transaction_type = data.get('transaction_type')
        quantity = data.get('quantity')
        
        if transaction_type == 'sale' and quantity > 0:
            raise serializers.ValidationError("Sale transactions must have negative quantity")
        elif transaction_type == 'restock' and quantity < 0:
            raise serializers.ValidationError("Restock transactions must have positive quantity")
        
        return data


class TransactionCompleteSerializer(serializers.Serializer):
    """Serializer for completing transactions"""
    pass  # No additional fields needed


class TransactionRejectSerializer(serializers.Serializer):
    """Serializer for rejecting transactions"""
    rejection_reason = serializers.CharField(required=True, max_length=1000)


class BulkImportSerializer(serializers.Serializer):
    file = serializers.FileField()
    
    def validate_file(self, value):
        """Validate uploaded file"""
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("Only CSV files are allowed")
        
        if value.size > 10 * 1024 * 1024:  # 10MB limit
            raise serializers.ValidationError("File size must be less than 10MB")
        
        return value
