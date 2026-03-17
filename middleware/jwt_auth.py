from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from services.auth_service import AuthService


class JWTAuthenticationMiddleware(MiddlewareMixin):
    """
    Middleware to authenticate requests using JWT tokens
    """
    
    # Paths that don't require authentication
    PUBLIC_PATHS = [
        '/api/auth/register/',
        '/api/auth/login/',
    ]
    
    def process_request(self, request):
        """Process incoming request for JWT authentication"""
        
        # Skip authentication for public paths
        if request.path in self.PUBLIC_PATHS:
            return None
            
        # Skip authentication for non-API paths
        if not request.path.startswith('/api/'):
            return None
            
        # Extract token from Authorization header
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return JsonResponse({
                'error': 'Authentication required',
                'message': 'Authorization header is missing'
            }, status=401)
            
        try:
            # Extract token from "Bearer <token>" format
            token = auth_header.split(' ')[1]
        except IndexError:
            return JsonResponse({
                'error': 'Invalid token format',
                'message': 'Authorization header should be in format: Bearer <token>'
            }, status=401)
        
        try:
            # Verify token and get payload
            payload = AuthService.verify_token(token)
            
            # Get user from payload
            user_id = payload.get('user_id')
            if not user_id:
                return JsonResponse({
                    'error': 'Invalid token',
                    'message': 'Token payload is invalid'
                }, status=401)
                
            from modules.auth.models import User
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return JsonResponse({
                    'error': 'User not found',
                    'message': 'User associated with token does not exist'
                }, status=401)
            
            # Attach user to request for use in views
            request.user = user
            request.user_id = user_id
            
            return None
            
        except ValueError as e:
            return JsonResponse({
                'error': 'Authentication failed',
                'message': str(e)
            }, status=401)
        except Exception as e:
            return JsonResponse({
                'error': 'Authentication error',
                'message': 'Failed to authenticate request'
            }, status=401)
