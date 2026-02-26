#!/usr/bin/env python
"""Test SMS to Darshan and create fire alert"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import ResponderProfile, EmergencyAlert
from emergency_app.services import NotificationService, AssignmentService

print("=" * 70)
print("🚒 TESTING FIRE ALERT SMS TO DARSHAN")
print("=" * 70)

# Test direct SMS
print("\n1️⃣ SENDING TEST SMS TO DARSHAN:")
darshan = ResponderProfile.objects.get(user__username='darshan')
print(f"   Name: {darshan.user.get_full_name()}")
print(f"   Phone: {darshan.phone}")
print(f"   Type: {darshan.get_responder_type_display()}")

test_message = "🚒 TEST: Fire Department alert test - SMS working!"
result = NotificationService.send_sms(darshan.phone, test_message)

if result:
    print(f"   ✅ SMS sent successfully to Darshan!")
else:
    print(f"   ❌ SMS failed")

# Create fire alert
print("\n2️⃣ CREATING FIRE ALERT:")
alert = EmergencyAlert.objects.create(
    title="House Fire - Critical",
    description="Multi-story residential building fire with people trapped",
    location="Oak Street Apartments",
    latitude=40.7128,
    longitude=-74.0060,
    alert_type='fire',
    priority='critical',
    status='active',
    phone_contact='+1-911',
    email_contact='fire@emergency.local',
)

print(f"   Alert: {alert.title}")
print(f"   Type: {alert.get_alert_type_display()}")
print(f"   Alert ID: {alert.id}")

# Send notifications
print("\n3️⃣ SENDING ALERT NOTIFICATIONS:")
NotificationService.notify_responders_of_alert(alert)
AssignmentService.auto_assign_responders(alert)

print(f"   ✅ Alert notifications sent to all fire responders")
print(f"   ✅ Darshan should receive SMS at {darshan.phone}")

print("\n" + "=" * 70)
