#!/usr/bin/env python
"""Fix all responder phone numbers to E.164 format"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import ResponderProfile

def fix_phone_number(phone):
    """Convert phone number to E.164 format if needed"""
    if not phone:
        return phone
    
    # Remove spaces, dashes, parentheses
    phone = phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
    
    # If already in E.164 format, return as is
    if phone.startswith('+'):
        return phone
    
    # If Indian number without country code, add +91
    if len(phone) == 10 and phone.isdigit():
        return f'+91{phone}'
    
    # If Indian number with country code but no +
    if len(phone) == 12 and phone.startswith('91') and phone.isdigit():
        return f'+{phone}'
    
    # Try to handle other formats
    if phone.isdigit():
        # Assume India for now
        if len(phone) == 10:
            return f'+91{phone}'
        elif len(phone) == 12 and phone.startswith('91'):
            return f'+{phone}'
    
    return phone

print("=" * 70)
print("📱 FIXING PHONE NUMBER FORMATS")
print("=" * 70)

responders = ResponderProfile.objects.all()
updated_count = 0

for responder in responders:
    if responder.phone:
        new_phone = fix_phone_number(responder.phone)
        if new_phone != responder.phone:
            old_phone = responder.phone
            responder.phone = new_phone
            responder.save()
            print(f"\n✅ {responder.user.get_full_name()}")
            print(f"   Old: {old_phone}")
            print(f"   New: {new_phone}")
            updated_count += 1

print("\n" + "=" * 70)
print(f"✅ Updated {updated_count} phone numbers to E.164 format")
print("=" * 70)
