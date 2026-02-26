#!/usr/bin/env python
"""Update Manish's phone number to correct E.164 format"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import ResponderProfile

# Update Manish's phone number
responder = ResponderProfile.objects.get(user__username='manish')
old_phone = responder.phone
responder.phone = '+919980928244'
responder.save()

print(f"✅ Updated Manish's phone number")
print(f"   Old: {old_phone}")
print(f"   New: {responder.phone}")
print(f"\n📱 SMS can now be sent to Manish!")
