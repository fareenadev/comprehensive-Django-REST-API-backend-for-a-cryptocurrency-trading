from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Creates the vulcantech test user'

    def handle(self, *args, **options):
        User = get_user_model()
        email = 'testing@vulcantech.co'
        password = 'test123'
        username = 'vulcantech'
        first_name = 'Vulcan'
        last_name = 'Tech'

        try:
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
                self.stdout.write(self.style.SUCCESS(f'✅ Successfully created user: {email}'))
            else:
                # Update password in case it changed
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.WARNING(f'⚠️ User {email} already exists - updated password'))
                
            # Verify user can authenticate
            from django.contrib.auth import authenticate
            auth_user = authenticate(username=email, password=password)
            if auth_user:
                self.stdout.write(self.style.SUCCESS(f'✅ User authentication test passed'))
            else:
                self.stdout.write(self.style.ERROR(f'❌ User authentication test failed'))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Error creating user: {e}'))
