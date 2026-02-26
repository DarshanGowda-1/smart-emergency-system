from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
import getpass


class Command(BaseCommand):
    help = 'Create or reset an admin superuser account'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('🚨 Smart Emergency Admin Creator 🚨'))
        self.stdout.write(self.style.SUCCESS('='*60 + '\n'))

        # Get username
        username = input('Enter admin username (or press Enter for "admin"): ').strip() or 'admin'

        # Get email
        email = input('Enter admin email (or press Enter for "admin@localhost.local"): ').strip() or 'admin@localhost.local'

        # Get password
        while True:
            password = getpass.getpass('Enter admin password (minimum 8 characters): ')
            if len(password) < 8:
                self.stdout.write(self.style.WARNING('⚠️  Password must be at least 8 characters long!'))
                continue
            
            password_confirm = getpass.getpass('Confirm password: ')
            if password != password_confirm:
                self.stdout.write(self.style.WARNING('⚠️  Passwords do not match! Try again.'))
                continue
            
            break

        # Check if user exists
        if User.objects.filter(username=username).exists():
            confirm = input(f'\n⚠️  User "{username}" already exists. Replace it? (y/n): ').strip().lower()
            if confirm == 'y':
                user = User.objects.get(username=username)
                user.set_password(password)
                user.email = email
                user.is_staff = True
                user.is_superuser = True
                user.save()
                self.stdout.write(self.style.SUCCESS(f'\n✅ Admin user "{username}" has been updated successfully!'))
            else:
                self.stdout.write(self.style.WARNING('\n❌ Operation cancelled.'))
                return
        else:
            # Create new superuser
            user = User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f'\n✅ New admin user "{username}" created successfully!'))

        # Display credentials
        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('📋 YOUR ADMIN CREDENTIALS 📋'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(self.style.WARNING(f'Username: {username}'))
        self.stdout.write(self.style.WARNING(f'Email: {email}'))
        self.stdout.write(self.style.WARNING(f'Password: {password}'))
        self.stdout.write(self.style.SUCCESS('='*60 + '\n'))

        self.stdout.write(self.style.SUCCESS('🔐 Login at: http://127.0.0.1:8000/admin/\n'))
        self.stdout.write(self.style.WARNING('⚠️  Keep these credentials safe and secure!\n'))
