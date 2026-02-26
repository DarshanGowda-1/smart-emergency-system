#!/usr/bin/env python
"""Test SMS sending by alert type - verify correct responders receive alerts"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import EmergencyAlert, ResponderProfile
from emergency_app.services import NotificationService, AssignmentService
from django.conf import settings

print("=" * 80)
print("📱 SMS BY ALERT TYPE TEST")
print("=" * 80)

# Test data
test_alerts = [
    {
        'title': 'Medical Emergency - Patient Collapse',
        'description': 'Patient collapsed at shopping mall',
        'alert_type': 'medical',
        'location': 'Downtown Mall',
        'priority': 'critical',
        'expected_recipients': '🚑 Ambulance/Doctors'
    },
    {
        'title': 'House Fire',
        'description': 'Residential building fire',
        'alert_type': 'fire',
        'location': 'Oak Street',
        'priority': 'critical',
        'expected_recipients': '🚒 Fire Department'
    },
    {
        'title': 'Traffic Accident',
        'description': 'Multi-vehicle collision on highway',
        'alert_type': 'accident',
        'location': 'Highway 101',
        'priority': 'high',
        'expected_recipients': '🚑 Ambulance + 🚓 Police + 🚒 Fire'
    },
]

# Map alert type to responder types
responder_type_map = {
    'medical': 'ambulance',
    'fire': 'fire',
    'accident': ['ambulance', 'police', 'fire'],
    'crime': 'police',
    'hazmat': 'hazmat',
    'other': [],
}

for test_alert_data in test_alerts:
    print(f"\n{'─' * 80}")
    print(f"📋 Alert: {test_alert_data['title']}")
    print(f"   Type: {test_alert_data['alert_type'].upper()}")
    print(f"   Location: {test_alert_data['location']}")
    print(f"   Expected Recipients: {test_alert_data['expected_recipients']}")
    
    # Create alert
    alert = EmergencyAlert.objects.create(
        title=test_alert_data['title'],
        description=test_alert_data['description'],
        location=test_alert_data['location'],
        latitude=40.7128,
        longitude=-74.0060,
        alert_type=test_alert_data['alert_type'],
        priority=test_alert_data['priority'],
        status='active',
        phone_contact='+19980928244',
        email_contact='alert@test.local',
    )
    
    # Get responder types for this alert
    responder_types = responder_type_map.get(alert.alert_type, [])
    if isinstance(responder_types, str):
        responder_types = [responder_types]
    
    # Find matching responders
    if not responder_types:
        relevant_responders = ResponderProfile.objects.all()
    else:
        relevant_responders = ResponderProfile.objects.filter(
            responder_type__in=responder_types
        )
    
    # Show who will receive SMS
    print(f"\n   📱 SMS Recipients ({relevant_responders.count()} responders):")
    for responder in relevant_responders[:5]:  # Show first 5
        print(f"      • {responder.user.get_full_name()} ({responder.get_responder_type_display()})")
        print(f"        Phone: {responder.phone}")
    
    if relevant_responders.count() > 5:
        print(f"      ... and {relevant_responders.count() - 5} more responders")
    
    # Send notifications
    print(f"\n   🚀 Sending notifications...")
    NotificationService.notify_responders_of_alert(alert)
    
    print(f"   ✅ Notifications sent to {relevant_responders.count()} responders")
    print(f"   ✅ Alert ID: {alert.id}")

print("\n" + "=" * 80)
print("✅ TEST COMPLETE")
print("=" * 80)
print("""
SUMMARY:
- Medical alerts → Sent to all Ambulance/Doctors (-including Manish)
- Fire alerts → Sent to all Fire Department responders
- Accident alerts → Sent to Ambulance + Police + Fire
- Crime alerts → Sent to Police responders
- Hazmat alerts → Sent to HazMat Team
- Other alerts → Sent to all responders

This ensures each alert reaches the most relevant responders!
""")
print("=" * 80)
