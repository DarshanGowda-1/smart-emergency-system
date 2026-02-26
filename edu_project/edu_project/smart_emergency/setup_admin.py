#!/usr/bin/env python
"""
Quick Admin Creator - Creates admin with default credentials
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User


def create_admin_quick():
    username = 'admin'
    email = 'admin@smartemergency.local'
    password = 'admin123456'
    
    print('\n' + '='*70)
    print('🚨 SMART EMERGENCY ADMIN SETUP 🚨'.center(70))
    print('='*70 + '\n')
    
    # Check if user exists
    if User.objects.filter(username=username).exists():
        user = User.objects.get(username=username)
        user.set_password(password)
        user.email = email
        user.is_staff = True
        user.is_superuser = True
        user.save()
        print('✅ Admin user updated successfully!\n')
    else:
        # Create new superuser
        User.objects.create_superuser(username=username, email=email, password=password)
        print('✅ New admin user created successfully!\n')
    
    # Display credentials
    print('='*70)
    print('📋 YOUR ADMIN CREDENTIALS:'.center(70))
    print('='*70)
    print(f'  Username: {username}')
    print(f'  Email:    {email}')
    print(f'  Password: {password}')
    print('='*70 + '\n')
    
    print('🔐 Login URL: http://127.0.0.1:8000/admin/\n')
    print('='*70)
    print('✅ Admin account is ready to use!'.center(70))
    print('='*70 + '\n')


if __name__ == '__main__':
    try:
        create_admin_quick()
    except Exception as e:
        print(f'\n❌ Error: {str(e)}')
        sys.exit(1)
