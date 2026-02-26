#!/usr/bin/env python
"""Test SMS sending functionality"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import ResponderProfile, EmergencyAlert, ResponderLocation
from emergency_app.services import NotificationService
from django.conf import settings

print("=" * 70)
print("📱 SMS TEST & RESPONDER CHECKER")
print("=" * 70)

# Check Twilio configuration
print("\n🔧 TWILIO CONFIGURATION:")
print(f"  Account SID: {settings.TWILIO_ACCOUNT_SID}")
print(f"  Auth Token: {'*' * len(settings.TWILIO_AUTH_TOKEN) if settings.TWILIO_AUTH_TOKEN else 'NOT SET'}")
print(f"  Phone Number: {settings.TWILIO_PHONE_NUMBER}")
print(f"  SMS Enabled: {settings.SMS_ENABLED}")

# Check responders
print("\n👥 RESPONDERS IN DATABASE:")
responders = ResponderProfile.objects.all()
if responders.exists():
    for r in responders:
        print(f"\n  Name: {r.user.get_full_name()} ({r.user.username})")
        print(f"    Type: {r.get_responder_type_display()}")
        print(f"    Badge: {r.badge_number}")
        print(f"    Phone: {r.phone}")
        print(f"    Email: {r.user.email}")
        print(f"    Status: {'Available' if r.is_available else 'Busy'}")
else:
    print("  ⚠️  No responders found in database!")

# Test SMS to responder
print("\n" + "=" * 70)
response = input("Send test SMS to a responder? (y/n): ").strip().lower()

if response == 'y':
    username = input("Enter responder username (or skip): ").strip()
    
    if username:
        try:
            responder = ResponderProfile.objects.get(user__username=username)
            if not responder.phone:
                print(f"❌ Responder {username} has no phone number!")
            else:
                print(f"\n📱 Sending SMS to {responder.user.get_full_name()} at {responder.phone}...")
                test_message = "🚨 TEST ALERT: This is a test SMS from the Emergency Management System"
                success = NotificationService.send_sms(responder.phone, test_message)
                if success:
                    print("✅ SMS sent successfully!")
                else:
                    print("❌ SMS failed to send. Check credentials or phone number.")
        except ResponderProfile.DoesNotExist:
            print(f"❌ Responder with username '{username}' not found!")
    else:
        # Test with first responder
        first_responder = responders.first()
        if first_responder and first_responder.phone:
            print(f"\n📱 Sending SMS to first responder: {first_responder.user.get_full_name()} at {first_responder.phone}...")
            test_message = "🚨 TEST ALERT: This is a test SMS from the Emergency Management System"
            success = NotificationService.send_sms(first_responder.phone, test_message)
            if success:
                print("✅ SMS sent successfully!")
            else:
                print("❌ SMS failed to send. Check credentials or phone number.")
        else:
            print("❌ No responders with phone numbers found!")

print("\n" + "=" * 70)
