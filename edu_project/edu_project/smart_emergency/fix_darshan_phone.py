#!/usr/bin/env python
"""Fix Darshan's phone number to E.164 format"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import ResponderProfile

print("=" * 70)
print("📱 FIXING DARSHAN'S PHONE NUMBER")
print("=" * 70)

darshan = ResponderProfile.objects.get(user__username='darshan')
old_phone = darshan.phone

darshan.phone = '+918660893464'
darshan.save()

print(f"\n✅ Updated Darshan's phone number:")
print(f"   Old: {old_phone}")
print(f"   New: {darshan.phone}")
print(f"\n🔥 Fire alerts will now be sent to: {darshan.phone}")

print("\n" + "=" * 70)
