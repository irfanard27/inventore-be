from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from modules.category.serializers import CategorySerializer
from services.category_service import CategoryService


@api_view(['POST'])
def create_category(request):
    """Create a new category"""
    try:
        # User is now available from middleware
        user = request.user
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            category = CategoryService.create_category(
                name=serializer.validated_data['name'],
                description=serializer.validated_data.get('description', '')
            )
            response_serializer = CategorySerializer(category)
            return Response({
                'message': 'Category created successfully',
                'category': response_serializer.data,
                'created_by': user.email
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': 'Failed to create category'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def list_categories(request):
    """Get all categories"""
    try:
        categories = CategoryService.get_all_categories()
        serializer = CategorySerializer(categories, many=True)
        return Response({
            'categories': serializer.data
        }, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': 'Failed to get categories'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_category(request, category_id):
    """Get category by ID"""
    try:
        category = CategoryService.get_category_by_id(category_id)
        serializer = CategorySerializer(category)
        return Response({
            'category': serializer.data
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to get category'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PUT'])
def update_category(request, category_id):
    """Update category"""
    try:
        serializer = CategorySerializer(data=request.data, partial=True)
        if serializer.is_valid():
            category = CategoryService.update_category(
                category_id=category_id,
                name=serializer.validated_data.get('name'),
                description=serializer.validated_data.get('description')
            )
            response_serializer = CategorySerializer(category)
            return Response({
                'message': 'Category updated successfully',
                'category': response_serializer.data
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to update category'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
def delete_category(request, category_id):
    """Delete category"""
    try:
        CategoryService.delete_category(category_id)
        return Response({
            'message': 'Category deleted successfully'
        }, status=status.HTTP_200_OK)
    except ValueError as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': 'Failed to delete category'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

