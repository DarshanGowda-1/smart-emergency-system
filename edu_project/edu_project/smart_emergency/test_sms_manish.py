#!/usr/bin/env python
"""Test SMS to Manish with real Twilio credentials"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import ResponderProfile
from emergency_app.services import NotificationService
from django.conf import settings

print("=" * 70)
print("📱 TESTING SMS TO MANISH WITH REAL TWILIO CREDENTIALS")
print("=" * 70)

print(f"\n🔧 Twilio Configuration:")
print(f"  Account SID: {settings.TWILIO_ACCOUNT_SID[:10]}...")
print(f"  Twilio Phone: {settings.TWILIO_PHONE_NUMBER}")
print(f"  SMS Enabled: {settings.SMS_ENABLED}")

responder = ResponderProfile.objects.get(user__username='manish')
print(f"\n👤 Responder:")
print(f"  Name: {responder.user.get_full_name()}")
print(f"  Phone: {responder.phone}")
print(f"  Badge: {responder.badge_number}")
print(f"  Type: {responder.get_responder_type_display()}")

print(f"\n📱 Sending test SMS...")
test_message = "🚨 TEST SMS: Emergency Management System SMS is working! Your responder phone is configured correctly."
result = NotificationService.send_sms(responder.phone, test_message)

if result:
    print(f"✅ SMS SENT SUCCESSFULLY!")
    print(f"   Manish should receive SMS at {responder.phone}")
else:
    print(f"❌ SMS send failed. Check Twilio credentials or phone number.")

print("\n" + "=" * 70)
