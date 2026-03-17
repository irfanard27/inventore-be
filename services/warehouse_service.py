from modules.warehouse.models import Warehouse


class WarehouseService:
    
    @staticmethod
    def create_warehouse(name, description):
        """Create a new warehouse"""
        if Warehouse.objects.filter(name=name).exists():
            raise ValueError("Warehouse with this name already exists")
        
        warehouse = Warehouse.objects.create(
            name=name,
            description=description
        )
        return warehouse
    
    @staticmethod
    def get_all_warehouses():
        """Get all warehouses"""
        return Warehouse.objects.all()
    
    @staticmethod
    def get_warehouse_by_id(warehouse_id):
        """Get warehouse by ID"""
        try:
            return Warehouse.objects.get(id=warehouse_id)
        except Warehouse.DoesNotExist:
            raise ValueError("Warehouse not found")
    
    @staticmethod
    def update_warehouse(warehouse_id, name=None, description=None):
        """Update warehouse"""
        try:
            warehouse = Warehouse.objects.get(id=warehouse_id)
        except Warehouse.DoesNotExist:
            raise ValueError("Warehouse not found")
        
        if name and name != warehouse.name:
            if Warehouse.objects.filter(name=name).exists():
                raise ValueError("Warehouse with this name already exists")
            warehouse.name = name
        
        if description is not None:
            warehouse.description = description
        
        warehouse.save()
        return warehouse
    
    @staticmethod
    def delete_warehouse(warehouse_id):
        """Delete warehouse"""
        try:
            warehouse = Warehouse.objects.get(id=warehouse_id)
            warehouse.delete()
            return True
        except Warehouse.DoesNotExist:
            raise ValueError("Warehouse not found")