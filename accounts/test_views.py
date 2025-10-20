"""
Test views for debugging mobile app issues
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate, get_user_model
import json

User = get_user_model()

@api_view(['POST', 'GET'])
@permission_classes([AllowAny])
def debug_login_test(request):
    """Debug endpoint to test login functionality"""
    
    if request.method == 'GET':
        # Return info about available users for testing
        users = User.objects.filter(email__contains='vulcantech').values('email', 'username', 'is_active')
        return Response({
            'message': 'Debug endpoint active',
            'method': 'GET',
            'available_test_users': list(users),
            'headers': dict(request.headers),
        })
    
    elif request.method == 'POST':
        # Test login functionality with detailed debugging
        try:
            # Log the raw request
            raw_data = request.body.decode('utf-8')
            
            response_data = {
                'message': 'Login debug test',
                'method': 'POST',
                'raw_body': raw_data,
                'parsed_data': request.data,
                'headers': dict(request.headers),
                'content_type': request.content_type,
            }
            
            # Try to extract email and password
            email = request.data.get('email')
            password = request.data.get('password')
            
            response_data['extracted_credentials'] = {
                'email': email,
                'password': '***' if password else None,
                'email_type': type(email).__name__ if email else None,
                'password_type': type(password).__name__ if password else None,
            }
            
            if email and password:
                # Check if user exists
                try:
                    user = User.objects.get(email=email)
                    response_data['user_exists'] = True
                    response_data['user_active'] = user.is_active
                    response_data['user_id'] = user.id
                    response_data['username'] = user.username
                except User.DoesNotExist:
                    response_data['user_exists'] = False
                    
                # Test authentication
                auth_user = authenticate(username=email, password=password)
                response_data['authentication_successful'] = auth_user is not None
                
                if auth_user:
                    response_data['auth_user_id'] = auth_user.id
                    response_data['auth_user_email'] = auth_user.email
                    
            else:
                response_data['error'] = 'Missing email or password'
            
            return Response(response_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': str(e),
                'error_type': type(e).__name__,
                'raw_body': request.body.decode('utf-8') if request.body else None,
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def create_test_user(request):
    """Create the vulcantech test user"""
    try:
        email = 'testing@vulcantech.co'
        password = 'test123'
        username = 'vulcantech'
        first_name = 'Vulcan'
        last_name = 'Tech'

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': username,
                'first_name': first_name,
                'last_name': last_name,
            }
        )
        
        if created:
            user.set_password(password)
            user.save()
            message = f'Successfully created user: {email}'
        else:
            # Update password in case it changed
            user.set_password(password)
            user.save()
            message = f'User {email} already exists - updated password'
            
        # Verify user can authenticate
        auth_user = authenticate(username=email, password=password)
        auth_success = auth_user is not None
        
        return Response({
            'success': True,
            'message': message,
            'user_created': created,
            'authentication_test': auth_success,
            'user_id': user.id,
            'user_email': user.email,
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e),
            'error_type': type(e).__name__,
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
