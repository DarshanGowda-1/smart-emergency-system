#!/usr/bin/env python
"""Diagnose why Darshan (fire department) is not receiving SMS"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from emergency_app.models import ResponderProfile, EmergencyAlert
from emergency_app.services import NotificationService
from django.conf import settings

print("=" * 80)
print("🔍 DIAGNOSING FIRE ALERT SMS ISSUE FOR DARSHAN")
print("=" * 80)

# Check Darshan
print("\n1️⃣ CHECKING DARSHAN'S PROFILE:")
try:
    darshan = ResponderProfile.objects.get(user__username='darshan')
    print(f"   ✅ Name: {darshan.user.get_full_name()}")
    print(f"   Badge: {darshan.badge_number}")
    print(f"   Type: {darshan.get_responder_type_display()}")
    print(f"   Phone: {darshan.phone}")
    print(f"   Email: {darshan.user.email}")
except ResponderProfile.DoesNotExist:
    print("   ❌ Darshan not found!")
    sys.exit(1)

# Check if fire alerts select fire responders
print("\n2️⃣ CHECKING FIRE RESPONDERS:")
fire_responders = ResponderProfile.objects.filter(responder_type='fire')
print(f"   Total fire responders: {fire_responders.count()}")
for resp in fire_responders:
    print(f"   - {resp.user.get_full_name()} | Phone: {resp.phone}")

# Check if Darshan is fire type
print("\n3️⃣ VERIFYING DARSHAN IS IN FIRE RESPONDERS:")
if darshan in fire_responders:
    print(f"   ✅ YES - Darshan IS a fire responder")
else:
    print(f"   ❌ NO - Darshan is NOT marked as fire type!")
    print(f"   Current type: {darshan.responder_type}")
    sys.exit(1)

# Test SMS to Darshan
print("\n4️⃣ TESTING SMS DIRECTLY TO DARSHAN:")
print(f"   Sending test SMS to {darshan.phone}...")
test_message = "🚒 TEST: Fire Department SMS Test"
result = NotificationService.send_sms(darshan.phone, test_message)
if result:
    print(f"   ✅ SMS sent successfully!")
else:
    print(f"   ❌ SMS failed to send")
    print(f"\n   ISSUE: Phone number '{darshan.phone}' may be unverified in Twilio")

# Create fire alert and check who receives it
print("\n5️⃣ CREATING FIRE ALERT AND CHECKING RECIPIENTS:")
alert = EmergencyAlert.objects.create(
    title="Test Fire Alert for Darshan",
    description="Testing fire alert SMS delivery",
    location="Test Location",
    latitude=40.7128,
    longitude=-74.0060,
    alert_type='fire',
    priority='critical',
    status='active',
    phone_contact='+19980928244',
    email_contact='alert@test.local',
)

# Get responders for this alert
responder_type_map = {
    'medical': 'ambulance',
    'fire': 'fire',
    'accident': ['ambulance', 'police', 'fire'],
}

responder_types = responder_type_map.get(alert.alert_type, [])
if isinstance(responder_types, str):
    responder_types = [responder_types]

relevant_responders = ResponderProfile.objects.filter(
    responder_type__in=responder_types
) if responder_types else ResponderProfile.objects.all()

print(f"\n   Fire alert alert will send SMS to {relevant_responders.count()} responders:")
for resp in relevant_responders:
    print(f"   - {resp.user.get_full_name()} | {resp.phone}")

print("\n" + "=" * 80)
print("⚠️  RESOLUTION OPTIONS:")
print("=" * 80)
print("""
If Darshan's SMS is failing:

1. CHECK TWILIO ERROR:
   - Look for "unverified" error → Number needs to be verified
   - Look for "invalid" error → Phone format is wrong

2. VERIFY PHONE IN TWILIO:
   - Go to https://www.twilio.com/console/phone-numbers/verified
   - Add phone: +918660893464
   - Complete verification SMS

3. OR UPDATE DARSHAN'S PHONE:
   - Use a verified test number from Twilio
   - Or update to match Manish's format

4. PRODUCTION ACCOUNT:
   - Upgrade to paid Twilio account
   - Then SMS works to any valid number
""")
print("=" * 80)
