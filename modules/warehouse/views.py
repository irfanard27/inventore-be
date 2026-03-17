from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from modules.warehouse.serializers import WarehouseSerializer
from services.warehouse_service import WarehouseService


@api_view(['POST'])
def create_warehouse(request):
    """Create a new warehouse"""
    try:
        # User is now available from middleware
        user = request.user
        serializer = WarehouseSerializer(data=request.data)
        if serializer.is_valid():
            warehouse = WarehouseService.create_warehouse(
                name=serializer.validated_data['name'],
                description=serializer.validated_data.get('description', '')
            )
            response_serializer = WarehouseSerializer(warehouse)
            return Response({
                'message': 'Warehouse created successfully',
                'warehouse': response_serializer.data,
                'created_by': user.email
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': 'Failed to create warehouse'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def list_warehouses(request):
    """Get all warehouses"""
    try:
        warehouses = WarehouseService.get_all_warehouses()
        serializer = WarehouseSerializer(warehouses, many=True)
        return Response({
            'warehouses': serializer.data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': 'Failed to get warehouses'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_warehouse(request, warehouse_id):
    """Get warehouse by ID"""
    try:
        warehouse = WarehouseService.get_warehouse_by_id(warehouse_id)
        serializer = WarehouseSerializer(warehouse)
        return Response({
            'warehouse': serializer.data
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to get warehouse'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
def update_warehouse(request, warehouse_id):
    """Update warehouse"""
    try:
        serializer = WarehouseSerializer(data=request.data, partial=True)
        if serializer.is_valid():
            warehouse = WarehouseService.update_warehouse(
                warehouse_id=warehouse_id,
                name=serializer.validated_data.get('name'),
                description=serializer.validated_data.get('description')
            )
            response_serializer = WarehouseSerializer(warehouse)
            return Response({
                'message': 'Warehouse updated successfully',
                'warehouse': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to update warehouse'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
def delete_warehouse(request, warehouse_id):
    """Delete warehouse"""
    try:
        WarehouseService.delete_warehouse(warehouse_id)
        return Response({
            'message': 'Warehouse deleted successfully'
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to delete warehouse'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
