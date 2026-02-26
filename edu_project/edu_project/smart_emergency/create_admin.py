#!/usr/bin/env python
"""
Simple Admin User Creator Script
Run this script to create or reset your admin credentials
"""
import os
import sys
import django
import getpass

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User


def create_admin():
    print('\n' + '='*70)
    print('🚨 SMART EMERGENCY ADMIN CREATOR 🚨'.center(70))
    print('='*70 + '\n')
    
    # Get username
    default_username = 'admin'
    username_input = input(f'Enter admin username (default: {default_username}): ').strip()
    username = username_input if username_input else default_username
    
    # Get email
    default_email = 'admin@smartemergency.local'
    email_input = input(f'Enter admin email (default: {default_email}): ').strip()
    email = email_input if email_input else default_email
    
    # Get password with validation
    while True:
        password = getpass.getpass('Enter admin password (min 8 characters): ')
        
        if len(password) < 8:
            print('❌ Password must be at least 8 characters long!')
            continue
        
        password_confirm = getpass.getpass('Confirm password: ')
        
        if password != password_confirm:
            print('❌ Passwords do not match! Try again.')
            continue
        
        break
    
    print()
    
    # Check if user exists
    try:
        existing_user = User.objects.get(username=username)
        print(f'⚠️  User "{username}" already exists.')
        response = input('Do you want to reset this user\'s password? (y/n): ').strip().lower()
        
        if response == 'y':
            existing_user.set_password(password)
            existing_user.email = email
            existing_user.is_staff = True
            existing_user.is_superuser = True
            existing_user.save()
            
            print('\n' + '='*70)
            print('✅ SUCCESS! Admin credentials updated.'.center(70))
            print('='*70)
        else:
            print('❌ Operation cancelled.')
            return
            
    except User.DoesNotExist:
        # Create new superuser
        User.objects.create_superuser(username=username, email=email, password=password)
        
        print('\n' + '='*70)
        print('✅ SUCCESS! New admin user created.'.center(70))
        print('='*70)
    
    # Display credentials
    print()
    print('📋 YOUR ADMIN CREDENTIALS:'.center(70))
    print('='*70)
    print(f'  Username: {username}')
    print(f'  Email:    {email}')
    print(f'  Password: {password}')
    print('='*70)
    print()
    print('🔐 Login URL: http://127.0.0.1:8000/admin/'.center(70))
    print()
    print('⚠️  IMPORTANT: Keep these credentials safe and secure!'.center(70))
    print()


if __name__ == '__main__':
    try:
        create_admin()
    except KeyboardInterrupt:
        print('\n\n❌ Operation cancelled by user.')
        sys.exit(1)
    except Exception as e:
        print(f'\n❌ Error: {str(e)}')
        sys.exit(1)
