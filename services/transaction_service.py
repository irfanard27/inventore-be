import csv
import io
from datetime import datetime
from django.db import transaction
from modules.transaction.models import Transaction
from modules.inventory.models import Inventory
from modules.warehouse.models import Warehouse


class TransactionService:
    
    @staticmethod
    def create_draft_transaction(inventory_id, transaction_type, quantity, timestamp, notes=None):
        """Create a draft transaction (doesn't update inventory yet)"""
        try:
            inventory = Inventory.objects.get(id=inventory_id)
            txn = Transaction.objects.create(
                inventory=inventory,
                transaction_type=transaction_type,
                quantity=quantity,
                timestamp=timestamp,
                notes=notes,
                status='draft'
            )
            return txn
        except Inventory.DoesNotExist:
            raise ValueError("Inventory item not found")
    
    @staticmethod
    def complete_transaction(transaction_id):
        """Complete a draft transaction and update inventory"""
        try:
            with transaction.atomic():
                txn = Transaction.objects.select_for_update().get(id=transaction_id)
                
                if txn.status != 'draft':
                    raise ValueError(f"Cannot complete transaction with status: {txn.status}")
                
                # Additional validation before completion
                if txn.transaction_type == 'sale':
                    if txn.inventory.quantity_on_hand + txn.quantity < 0:
                        raise ValueError(
                            f"Insufficient stock: Current quantity is {txn.inventory.quantity_on_hand}, "
                            f"cannot sell {abs(txn.quantity)}"
                        )
                
                # Update inventory quantity
                inventory = txn.inventory
                inventory.quantity_on_hand += txn.quantity
                inventory.save()
                
                # Mark transaction as completed
                txn.status = 'completed'
                txn.save()
                
                return txn
                
        except Transaction.DoesNotExist:
            raise ValueError("Transaction not found")
    

    @staticmethod
    def bulk_import_from_csv(csv_file):
        """Process bulk import from CSV file"""
        try:
            # Read CSV content
            csv_content = csv_file.read().decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(csv_content))
            
            # Validate required columns
            required_columns = ['sku', 'warehouse', 'transaction_type', 'quantity', 'timestamp']
            if not all(col in csv_reader.fieldnames for col in required_columns):
                missing_cols = [col for col in required_columns if col not in csv_reader.fieldnames]
                raise ValueError(f"Missing required columns: {missing_cols}")
            
            results = {
                'total_rows': 0,
                'accepted_rows': 0,
                'rejected_rows': 0,
                'errors': []
            }
            
            # Process each row
            for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 for CSV line numbers
                results['total_rows'] += 1
                
                try:
                    # Validate and process row
                    validated_data = TransactionService._validate_row(row)
                    TransactionService._process_transaction(validated_data)
                    results['accepted_rows'] += 1
                    
                except Exception as e:
                    results['rejected_rows'] += 1
                    results['errors'].append({
                        'row': row_num,
                        'field': 'validation',
                        'message': str(e)
                    })
            
            return results
            
        except Exception as e:
            return {
                'total_rows': 0,
                'accepted_rows': 0,
                'rejected_rows': 0,
                'errors': [{'row': 0, 'field': 'file', 'message': str(e)}]
            }
    
    @staticmethod
    def _validate_row(row):
        """Validate a single CSV row"""
        # Validate SKU exists
        try:
            inventory = Inventory.objects.get(sku=row['sku'])
        except Inventory.DoesNotExist:
            raise ValueError(f"SKU '{row['sku']}' not found")
        
        # Validate warehouse matches inventory
        try:
            warehouse = Warehouse.objects.get(name=row['warehouse'])
        except Warehouse.DoesNotExist:
            raise ValueError(f"Warehouse '{row['warehouse']}' not found")
        
        if inventory.warehouse.id != warehouse.id:
            raise ValueError(f"Warehouse mismatch: SKU '{row['sku']}' is in warehouse '{inventory.warehouse.name}', not '{row['warehouse']}'")
        
        # Validate transaction type
        valid_types = ['restock', 'sale', 'adjustment']
        if row['transaction_type'] not in valid_types:
            raise ValueError(f"Invalid transaction type: {row['transaction_type']}. Must be one of: {valid_types}")
        
        # Validate quantity
        try:
            quantity = int(row['quantity'])
        except ValueError:
            raise ValueError(f"Invalid quantity: {row['quantity']}. Must be an integer.")
        
        # Validate quantity based on transaction type
        if row['transaction_type'] == 'sale' and quantity >= 0:
            raise ValueError("Sale transactions must have negative quantity")
        elif row['transaction_type'] == 'restock' and quantity <= 0:
            raise ValueError("Restock transactions must have positive quantity")
        
        # Check for insufficient stock for sales
        if row['transaction_type'] == 'sale' and inventory.quantity_on_hand + quantity < 0:
            raise ValueError(f"Insufficient stock: Current quantity is {inventory.quantity_on_hand}, cannot sell {abs(quantity)}")
        
        # Validate timestamp
        try:
            timestamp = datetime.fromisoformat(row['timestamp'].replace('Z', '+00:00'))
        except ValueError:
            raise ValueError(f"Invalid timestamp format: {row['timestamp']}. Use ISO format.")
        
        return {
            'inventory': inventory,
            'transaction_type': row['transaction_type'],
            'quantity': quantity,
            'timestamp': timestamp,
            'notes': row.get('notes', '')
        }
    
    @staticmethod
    @transaction.atomic
    def _process_transaction(validated_data):
        """Process a validated transaction"""
        Transaction.objects.create(
            inventory=validated_data['inventory'],
            transaction_type=validated_data['transaction_type'],
            quantity=validated_data['quantity'],
            timestamp=validated_data['timestamp'],
            notes=validated_data['notes'],
            status='completed'  # Bulk imports are auto-completed
        )
        
        # Update inventory quantity
        inventory = validated_data['inventory']
        inventory.quantity_on_hand += validated_data['quantity']
        inventory.save()
   
    @staticmethod
    def get_all_transactions():
        """Get all transactions"""
        return Transaction.objects.select_related(
            'inventory', 'inventory__warehouse', 'inventory__category'
        ).order_by('-timestamp')
   