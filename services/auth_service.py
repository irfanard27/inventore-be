import bcrypt
import jwt
from datetime import datetime, timedelta
from modules.auth.models import User


class AuthService:
    
    @staticmethod
    def register_user(name, email, password):
        """Register a new user"""
        # Check if user already exists
        if User.objects.filter(email=email).exists():
            raise ValueError("User with this email already exists")
        
        # Hash password and create user
        hashed_password = AuthService.hash_password(password)
        user = User.objects.create(
            name=name,
            email=email,
            password=hashed_password
        )
        return user
    
    @staticmethod
    def login_user(email, password):
        """Login user and return JWT tokens"""
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise ValueError("Invalid credentials")
        
        # Verify password
        if not AuthService.verify_password(password, user.password):
            raise ValueError("Invalid credentials")
        
        # Generate JWT tokens manually
        now = datetime.utcnow()
        payload = {
            'user_id': user.id,
            'email': user.email,
            'exp': now + timedelta(hours=1),  # Access token expires in 1 hour
            'iat': now
        }
        access_token = jwt.encode(payload, 'your-secret-key-here', algorithm='HS256')
        
        refresh_payload = {
            'user_id': user.id,
            'email': user.email,
            'exp': now + timedelta(days=30),  # Refresh token expires in 30 days
            'iat': now
        }
        refresh_token = jwt.encode(refresh_payload, 'your-secret-key-here', algorithm='HS256')
        
        return {
            'refresh': refresh_token,
            'access': access_token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        }

    @staticmethod
    def hash_password(password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed):
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    @staticmethod
    def verify_token(token):
        """Verify JWT token and return payload"""
        try:
            payload = jwt.decode(token, 'your-secret-key-here', algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")
    
    