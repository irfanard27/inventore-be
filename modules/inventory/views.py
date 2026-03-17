from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from modules.inventory.serializers import InventorySerializer, InventoryCreateSerializer
from services.inventory_service import InventoryService


class InventoryPagination(PageNumberPagination):
    """Custom pagination for inventory items"""
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


# Inventory Views
@api_view(['POST'])
def create_inventory(request):
    """Create a new inventory item"""
    try:
        user = request.user
        serializer = InventoryCreateSerializer(data=request.data)
        if serializer.is_valid():
            inventory = InventoryService.create_inventory_item(
                sku=serializer.validated_data['sku'],
                name=serializer.validated_data['name'],
                category_id=serializer.validated_data['category'].id,
                warehouse_id=serializer.validated_data['warehouse'].id,
                quantity_on_hand=serializer.validated_data.get('quantity_on_hand', 0),
                reorder_threshold=serializer.validated_data.get('reorder_threshold', 0)
            )
            response_serializer = InventorySerializer(inventory)
            return Response({
                'message': 'Inventory item created successfully',
                'inventory': response_serializer.data,
                'created_by': user.email
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': 'Failed to create inventory item'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def list_inventory(request):
    """Get all inventory items with advanced search, filtering, sorting, and pagination"""
    try:
        # Get query parameters
        search = request.GET.get('search', None)
        category_id = request.GET.get('category_id', None)
        warehouse_id = request.GET.get('warehouse_id', None)
        stock_status = request.GET.get('stock_status', None)
        sort_by = request.GET.get('sort_by', 'updated')  # Default sort
        
        # Validate stock status
        valid_stock_status = ['in_stock', 'low_stock', 'out_of_stock']
        if stock_status and stock_status not in valid_stock_status:
            return Response({
                'error': f'Invalid stock_status. Must be one of: {valid_stock_status}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate sort options
        valid_sort_options = ['name', 'quantity', 'updated', 'created']
        if sort_by and sort_by not in valid_sort_options:
            return Response({
                'error': f'Invalid sort_by. Must be one of: {valid_sort_options}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Use advanced search
        inventory_items = InventoryService.search_inventory(
            search=search,
            category_id=category_id,
            warehouse_id=warehouse_id,
            stock_status=stock_status,
            sort_by=sort_by
        )
        
        # Apply pagination
        paginator = InventoryPagination()
        paginated_items = paginator.paginate_queryset(inventory_items, request)
        serializer = InventorySerializer(paginated_items, many=True)
        
        return paginator.get_paginated_response({
            'inventory': serializer.data,
            'filters_applied': {
                'search': search,
                'category_id': category_id,
                'warehouse_id': warehouse_id,
                'stock_status': stock_status,
                'sort_by': sort_by
            }
        })
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': 'Failed to get inventory items'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_inventory(request, inventory_id):
    """Get inventory item by ID"""
    try:
        inventory = InventoryService.get_inventory_by_id(inventory_id)
        serializer = InventorySerializer(inventory)
        return Response({
            'inventory': serializer.data
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to get inventory item'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_inventory_by_sku(request, sku):
    """Get inventory item by SKU"""
    try:
        inventory = InventoryService.get_inventory_by_sku(sku)
        serializer = InventorySerializer(inventory)
        return Response({
            'inventory': serializer.data
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to get inventory item'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
def update_inventory(request, inventory_id):
    """Update inventory item"""
    try:
        serializer = InventoryCreateSerializer(data=request.data, partial=True)
        if serializer.is_valid():
            inventory = InventoryService.update_inventory(
                inventory_id=inventory_id,
                sku=serializer.validated_data.get('sku'),
                name=serializer.validated_data.get('name'),
                category_id=serializer.validated_data.get('category').id if serializer.validated_data.get('category') else None,
                warehouse_id=serializer.validated_data.get('warehouse').id if serializer.validated_data.get('warehouse') else None,
                quantity_on_hand=serializer.validated_data.get('quantity_on_hand'),
                reorder_threshold=serializer.validated_data.get('reorder_threshold')
            )
            response_serializer = InventorySerializer(inventory)
            return Response({
                'message': 'Inventory item updated successfully',
                'inventory': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to update inventory item'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
def delete_inventory(request, inventory_id):
    """Delete inventory item"""
    try:
        InventoryService.delete_inventory(inventory_id)
        return Response({
            'message': 'Inventory item deleted successfully'
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to delete inventory item'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def low_stock_items(request):
    """Get items that need reordering"""
    try:
        low_stock = InventoryService.get_low_stock_items()
        serializer = InventorySerializer(low_stock, many=True)
        return Response({
            'low_stock_items': serializer.data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': 'Failed to get low stock items'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
