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
            'transaction_type', 'quantity', 'notes', 'status', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TransactionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating draft transactions"""
    inventory_id = serializers.IntegerField(write_only=True)
    warehouse = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Transaction
        fields = ['inventory_id', 'warehouse', 'transaction_type', 'quantity', 'notes']
    
    def validate_inventory_id(self, value):
        """Validate inventory exists"""
        try:
            inventory = Inventory.objects.get(id=value)
            return inventory
        except Inventory.DoesNotExist:
            raise serializers.ValidationError(f"Inventory with ID '{value}' not found")
    
    def validate(self, data):
        """Validate transaction data"""
        transaction_type = data.get('transaction_type')
        quantity = data.get('quantity')
        
        if transaction_type == 'sale' and quantity > 0:
            raise serializers.ValidationError("Sale transactions must have negative quantity")
        elif transaction_type == 'restock' and quantity < 0:
            raise serializers.ValidationError("Restock transactions must have positive quantity")
        
        # Validate warehouse if provided
        inventory = data.get('inventory_id')
        warehouse_id = data.get('warehouse')
        
        if inventory and warehouse_id:
            from modules.warehouse.models import Warehouse
            try:
                warehouse = Warehouse.objects.get(id=warehouse_id)
                if inventory.warehouse.id != warehouse.id:
                    raise serializers.ValidationError(
                        f"Warehouse mismatch: Inventory ID '{inventory.id}' is in warehouse '{inventory.warehouse.name}', "
                        f"not warehouse ID '{warehouse_id}'"
                    )
            except Warehouse.DoesNotExist:
                raise serializers.ValidationError(f"Warehouse with ID '{warehouse_id}' not found")
        
        # Note: We don't check insufficient stock here since it's a draft
        # Stock validation happens during completion
        
        return data
    
    def create(self, validated_data):
        """Create draft transaction with inventory from ID"""
        warehouse_id = validated_data.pop('warehouse', None)
        inventory = validated_data.pop('inventory_id')
        
        # If warehouse is provided, validate it matches the inventory's warehouse
        if warehouse_id and inventory.warehouse.id != warehouse_id:
            from modules.warehouse.models import Warehouse
            warehouse = Warehouse.objects.get(id=warehouse_id)
            raise serializers.ValidationError(
                f"Warehouse mismatch: Inventory is in '{inventory.warehouse.name}', not '{warehouse.name}'"
            )
        
        return Transaction.objects.create(inventory=inventory, status='draft', **validated_data)


class TransactionUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating draft transactions only"""
    class Meta:
        model = Transaction
        fields = ['transaction_type', 'quantity', 'notes']
    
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
