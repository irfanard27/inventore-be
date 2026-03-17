from django.db import models
from django.core.exceptions import ValidationError
from modules.inventory.models import Inventory


class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('restock', 'Restock'),
        ('sale', 'Sale'),
        ('adjustment', 'Adjustment')
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected')
    ]
    
    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    quantity = models.IntegerField()
    timestamp = models.DateTimeField()
    notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transactions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.transaction_type} - {self.inventory.sku} - {self.quantity} ({self.status})"
    
    @property
    def is_editable(self):
        """Check if transaction can be edited"""
        return self.status == 'draft'
    
    @property
    def can_be_completed(self):
        """Check if transaction can be completed"""
        return self.status == 'draft'
    
    def clean(self):
        """Validate transaction data"""
        if self.transaction_type == 'sale' and self.quantity > 0:
            raise ValidationError("Sale transactions must have negative quantity")
        elif self.transaction_type == 'restock' and self.quantity < 0:
            raise ValidationError("Restock transactions must have positive quantity")
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)


