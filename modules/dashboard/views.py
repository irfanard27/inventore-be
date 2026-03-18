from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from services.dashboard_service import DashboardService


@api_view(['GET'])
def dashboard_overview(request):
    """Get dashboard overview with all visualizations"""
    try:
        dashboard_data = DashboardService.get_dashboard_data()
        
        return Response({
            'message': 'Dashboard data retrieved successfully',
            'data': dashboard_data,
           
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Failed to retrieve dashboard data',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def item_count_by_category(request):
    """Get item count by category visualization"""
    try:
        data = DashboardService.get_item_count_by_category()
        
        return Response({
            'visualization': {
                'type': 'bar_chart',
                'title': 'Item Count by Category',
                'description': 'Number of inventory items in each category',
                'data': list(data)
            }
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Failed to retrieve item count by category',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def low_stock_by_warehouse(request):
    """Get low stock items by warehouse visualization"""
    try:
        data = DashboardService.get_low_stock_items_by_warehouse()
        
        return Response({
            'visualization': {
                'type': 'bar_chart',
                'title': 'Low Stock Items by Warehouse',
                'description': 'Items needing reordering grouped by warehouse',
                'summary_data': list(data['summary']),
                'detailed_items': [
                    {
                        'sku': item.sku,
                        'name': item.name,
                        'category': item.category.name,
                        'warehouse': item.warehouse.name,
                        'quantity': item.quantity_on_hand,
                        'reorder_threshold': item.reorder_threshold
                    }
                    for item in data['detailed_items']
                ]
            }
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Failed to retrieve low stock data',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def quantity_distribution_by_category(request):
    """Get quantity distribution by category visualization"""
    try:
        data = DashboardService.get_quantity_distribution_by_category()
        
        return Response({
            'visualization': {
                'type': 'bar_chart',
                'title': 'Quantity Distribution by Category',
                'description': 'Total quantity of items in each category',
                'data': list(data)
            }
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Failed to retrieve quantity distribution',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
