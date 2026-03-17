from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from services.auth_service import AuthService
from modules.auth.models import User


class JWTAuthentication(BaseAuthentication):
    """
    Custom JWT authentication using PyJWT
    """
    
    def authenticate(self, request):
        """
        Authenticate the request and return a two-tuple of (user, token).
        """
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return None
            
        try:
            # Extract token from "Bearer <token>" format
            token = auth_header.split(' ')[1]
        except IndexError:
            raise AuthenticationFailed('Invalid token format')
        
        try:
            # Verify token and get payload
            payload = AuthService.verify_token(token)
            
            # Get user from payload
            user_id = payload.get('user_id')
            if not user_id:
                raise AuthenticationFailed('Invalid token payload')
                
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                raise AuthenticationFailed('User not found')
                
            return (user, token)
            
        except ValueError as e:
            raise AuthenticationFailed(str(e))
            
    
    def authenticate_header(self, request):
        """
        Return a string to be used as the value of the `WWW-Authenticate`
        header in a `401 Unauthenticated` response.
        """
        return 'Bearer'
