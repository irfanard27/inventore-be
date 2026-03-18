from django.db.models import Count, Sum, Q, F, Case, When, Value, IntegerField, CharField, Avg
from modules.inventory.models import Inventory
from modules.category.models import Category
from modules.warehouse.models import Warehouse


class DashboardService:
    
    @staticmethod
    def get_item_count_by_category():
        """Get count of items grouped by category"""
        return Inventory.objects.values(
            'category__name'
        ).annotate(
            count=Count('id'),
            total_quantity=Sum('quantity_on_hand')
        ).order_by('-count').annotate(
            category=F('category__name')
        ).values('category', 'count', 'total_quantity')
    
    @staticmethod
    def get_low_stock_items_by_warehouse():
        """Get low stock items grouped by warehouse"""
        low_stock_items = Inventory.objects.filter(
            quantity_on_hand__lte=F('reorder_threshold')
        ).values(
            'warehouse__name'
        ).annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Also get the actual items for detailed view
        detailed_items = Inventory.objects.filter(
            quantity_on_hand__lte=F('reorder_threshold')
        ).select_related('category', 'warehouse').order_by('warehouse__name', 'name')
        
        return {
            'summary': low_stock_items,
            'detailed_items': detailed_items
        }
    
    @staticmethod
    def get_quantity_distribution_by_category():
        """Get quantity distribution by category"""
        return Inventory.objects.values(
            'category__name'
        ).annotate(
            total_quantity=Sum('quantity_on_hand'),
            avg_quantity=Avg('quantity_on_hand'),
            item_count=Count('id'),
            category=F('category__name')
        ).values('category', 'total_quantity', 'avg_quantity', 'item_count').order_by('-total_quantity')
    
    @staticmethod
    def get_stock_status_overview():
        """Get overview of stock status across all inventory"""
        stock_status = Inventory.objects.annotate(
            status=Case(
                When(quantity_on_hand=0, then=Value('out_of_stock')),
                When(quantity_on_hand__lte=F('reorder_threshold'), then=Value('low_stock')),
                default=Value('in_stock'),
                output_field=CharField(),
            )
        ).values('status').annotate(count=Count('id')).order_by('-count')
        
        return stock_status
    
    @staticmethod
    def get_warehouse_inventory_summary():
        """Get inventory summary by warehouse"""
        return Inventory.objects.values(
            'warehouse__name'
        ).annotate(
            total_items=Count('id'),
            total_quantity=Sum('quantity_on_hand'),
            low_stock_count=Count('id', filter=Q(quantity_on_hand__lte=F('reorder_threshold'))),
            out_of_stock_count=Count('id', filter=Q(quantity_on_hand=0)),
            name=F('warehouse__name')
        ).values('name', 'total_items', 'total_quantity', 'low_stock_count', 'out_of_stock_count').order_by('-total_quantity')
    
    @staticmethod
    def get_top_moving_items():
        """Get items with highest quantities (could be extended to track movement)"""
        return Inventory.objects.select_related('category', 'warehouse').order_by('-quantity_on_hand')[:10]
    
    @staticmethod
    def get_dashboard_data():
        """Get all dashboard data in one call"""
        return {
            'item_count_by_category': list(DashboardService.get_item_count_by_category()),
            'low_stock_by_warehouse': DashboardService.get_low_stock_items_by_warehouse(),
            'quantity_distribution': list(DashboardService.get_quantity_distribution_by_category()),
            'stock_status_overview': list(DashboardService.get_stock_status_overview()),
            'warehouse_summary': list(DashboardService.get_warehouse_inventory_summary()),
            'top_items': [
                {
                    'sku': item.sku,
                    'name': item.name,
                    'category': item.category.name,
                    'warehouse': item.warehouse.name,
                    'quantity': item.quantity_on_hand,
                    'reorder_threshold': item.reorder_threshold
                }
                for item in DashboardService.get_top_moving_items()
            ],
            'total_items': Inventory.objects.count(),
            'total_quantity': Inventory.objects.aggregate(total=Sum('quantity_on_hand'))['total'] or 0
        }
