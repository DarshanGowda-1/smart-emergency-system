#!/usr/bin/env python
"""Create test alert and send SMS to responders"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import EmergencyAlert
from emergency_app.services import NotificationService, AssignmentService
from django.utils import timezone

print("=" * 70)
print("🚨 CREATING TEST ALERT & SENDING SMS")
print("=" * 70)

# Create test alert
alert = EmergencyAlert.objects.create(
    title="Test Medical Emergency",
    description="This is a test emergency alert to verify SMS functionality. Patient with chest pain.",
    location="Test Hospital, Main Street",
    latitude=40.7128,
    longitude=-74.0060,
    alert_type='medical',  # Will send to ambulance staff
    priority='high',
    status='active',
    phone_contact='+919980928244',
    email_contact='test@emergency.local',
)

print(f"\n✅ Created Alert: #{alert.id}")
print(f"   Title: {alert.title}")
print(f"   Type: {alert.get_alert_type_display()}")
print(f"   Priority: {alert.get_priority_display()}")
print(f"   Location: {alert.location}")

# Send notifications (includes SMS)
print(f"\n📱 SENDING NOTIFICATIONS TO RESPONDERS...")
NotificationService.notify_responders_of_alert(alert)

# Auto-assign
print(f"\n📋 AUTO-ASSIGNING RESPONDERS...")
AssignmentService.auto_assign_responders(alert)

print(f"\n✅ COMPLETE!")
print(f"   Alert ID: {alert.id}")
print(f"   SMS sent to all ambulance staff (including Manish)")
print(f"   Email notifications also sent")
print(f"   Responders auto-assigned")

print("\n" + "=" * 70)
print(f"Check the system logs above for SMS delivery status.")
print("=" * 70)
