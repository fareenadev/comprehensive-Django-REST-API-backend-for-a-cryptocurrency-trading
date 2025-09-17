"""
Django management command to create a test user for mobile app testing
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import UserProfile

User = get_user_model()


class Command(BaseCommand):
    help = 'Create test user for mobile app authentication testing'

    def handle(self, *args, **options):
        """Create test user if it doesn't exist"""
        
        test_email = 'test@example.com'
        test_password = 'password123'
        
        try:
            # Check if test user already exists
            if User.objects.filter(email=test_email).exists():
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Test user already exists: {test_email}')
                )
                user = User.objects.get(email=test_email)
            else:
                # Create test user
                user = User.objects.create_user(
                    email=test_email,
                    username='testuser',
                    password=test_password,
                    first_name='Test',
                    last_name='User',
                    is_verified=True
                )
                
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Test user created: {test_email}')
                )
            
            # Create or update user profile
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'bio': 'Test user for mobile app development',
                    'timezone': 'UTC',
                }
            )
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS('✅ Test user profile created')
                )
            
            # Display test user information
            self.stdout.write('')
            self.stdout.write(self.style.SUCCESS('🎉 Test User Ready for Mobile App!'))
            self.stdout.write('')
            self.stdout.write('📱 Mobile App Login Credentials:')
            self.stdout.write(f'   Email: {test_email}')
            self.stdout.write(f'   Password: {test_password}')
            self.stdout.write('')
            self.stdout.write('🔧 Test with curl:')
            self.stdout.write(f'curl -X POST https://ec2-18-184-205-156.eu-central-1.compute.amazonaws.com/api/auth/login/ \\')
            self.stdout.write('  -H "Content-Type: application/json" \\')
            self.stdout.write(f'  -d \'{{"email": "{test_email}", "password": "{test_password}"}}\'')
            self.stdout.write('')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Failed to create test user: {e}')
            )
            import traceback
            traceback.print_exc()
