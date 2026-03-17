from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.http import HttpResponse
from modules.transaction.models import Transaction
from modules.transaction.serializers import (
    TransactionSerializer, 
    TransactionCreateSerializer,
    TransactionUpdateSerializer,
    TransactionCompleteSerializer,
    BulkImportSerializer
)
from services.transaction_service import TransactionService


class TransactionPagination(PageNumberPagination):
    """Custom pagination for transactions"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_transactions(request):
    """List all transactions with pagination"""
    try:
        # Get query parameters for filtering
        status_filter = request.GET.get('status', None)
        transaction_type = request.GET.get('transaction_type', None)
        inventory_id = request.GET.get('inventory_id', None)
        sort_by = request.GET.get('sort_by', 'created')  # Default sort
        
        # Validate status filter
        valid_status = ['draft', 'completed', 'rejected']
        if status_filter and status_filter not in valid_status:
            return Response({
                'error': f'Invalid status. Must be one of: {valid_status}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate transaction type
        valid_types = ['restock', 'sale', 'adjustment']
        if transaction_type and transaction_type not in valid_types:
            return Response({
                'error': f'Invalid transaction_type. Must be one of: {valid_types}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate sort options
        valid_sort_options = ['created', 'updated', 'timestamp', 'quantity']
        if sort_by and sort_by not in valid_sort_options:
            return Response({
                'error': f'Invalid sort_by. Must be one of: {valid_sort_options}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get base queryset
        transactions = TransactionService.get_all_transactions()
        
        # Apply filters
        if status_filter:
            transactions = transactions.filter(status=status_filter)
        if transaction_type:
            transactions = transactions.filter(transaction_type=transaction_type)
        if inventory_id:
            transactions = transactions.filter(inventory_id=inventory_id)
        
        # Apply sorting
        if sort_by == 'created':
            transactions = transactions.order_by('-created_at')
        elif sort_by == 'updated':
            transactions = transactions.order_by('-updated_at')
        elif sort_by == 'timestamp':
            transactions = transactions.order_by('-timestamp')
        elif sort_by == 'quantity':
            transactions = transactions.order_by('-quantity')
        else:
            transactions = transactions.order_by('-created_at')
        
        # Apply pagination
        paginator = TransactionPagination()
        paginated_items = paginator.paginate_queryset(transactions, request)
        serializer = TransactionSerializer(paginated_items, many=True)
        
        return paginator.get_paginated_response({
            'transactions': serializer.data,
            'filters_applied': {
                'status': status_filter,
                'transaction_type': transaction_type,
                'inventory_id': inventory_id,
                'sort_by': sort_by
            }
        })
    except Exception as e:
        return Response({'error': 'Failed to get transactions'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_transaction(request):
    """Create draft transaction"""
    try:
        serializer = TransactionCreateSerializer(data=request.data)
        if serializer.is_valid():
            # The serializer returns inventory object in inventory_sku field
            inventory = serializer.validated_data['inventory_sku']
            transaction = TransactionService.create_draft_transaction(
                inventory_id=inventory.id,
                transaction_type=serializer.validated_data['transaction_type'],
                quantity=serializer.validated_data['quantity'],
                timestamp=serializer.validated_data['timestamp'],
                notes=serializer.validated_data.get('notes')
            )
            response_serializer = TransactionSerializer(transaction)
            return Response({
                'message': 'Draft transaction created successfully',
                'transaction': response_serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': f'Failed to create transaction: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_transaction(request, transaction_id):
    """Update draft transaction"""
    try:
        transaction = TransactionService.get_all_transactions().filter(id=transaction_id).first()
        if not transaction:
            return Response({'error': 'Transaction not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if not transaction.is_editable:
            return Response(
                {'error': 'Cannot update transaction that is not in draft status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = TransactionUpdateSerializer(data=request.data)
        if serializer.is_valid():
            updated_transaction = TransactionService.update_draft_transaction(
                transaction_id=transaction_id,
                **serializer.validated_data
            )
            response_serializer = TransactionSerializer(updated_transaction)
            return Response({
                'message': 'Transaction updated successfully',
                'transaction': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': 'Failed to update transaction'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_transaction(request, transaction_id):
    """Complete a draft transaction"""
    try:
        serializer = TransactionCompleteSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        transaction = TransactionService.complete_transaction(transaction_id)
        response_serializer = TransactionSerializer(transaction)
        return Response({
            'message': 'Transaction completed successfully',
            'transaction': response_serializer.data
        }, status=status.HTTP_200_OK)
            
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': 'Failed to complete transaction'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_import_transactions(request):
    """Bulk import transactions from CSV"""
    try:
        serializer = BulkImportSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        csv_file = serializer.validated_data['file']
        
        results = TransactionService.bulk_import_from_csv(csv_file)
        
        return Response({
            'message': 'Bulk import completed',
            'summary': {
                'total_rows': results['total_rows'],
                'accepted_rows': results['accepted_rows'],
                'rejected_rows': results['rejected_rows'],
                'success_rate': f"{(results['accepted_rows'] / results['total_rows'] * 100):.1f}%" if results['total_rows'] > 0 else "0%"
            },
            'errors': results['errors']
        }, status=status.HTTP_200_OK)
            
    except Exception as e:
        return Response({
            'error': 'Bulk import failed',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
