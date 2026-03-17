from django.db import models

class Inventory(models.Model):
    sku = models.CharField(max_length=255, unique=True)
    name = models.CharField(max_length=255)
    category = models.ForeignKey("category.Category", on_delete=models.CASCADE)
    warehouse = models.ForeignKey('warehouse.Warehouse', on_delete=models.CASCADE)  
    quantity_on_hand = models.IntegerField(default=0)
    reorder_threshold = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventories'
