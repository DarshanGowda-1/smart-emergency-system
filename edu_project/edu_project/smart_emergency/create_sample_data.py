#!/usr/bin/env python
"""
Script to populate the database with sample data for the Smart Emergency Management System
"""
import os
import django
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
django.setup()

from emergency_app.models import EmergencyAlert, Responder, AlertAssignment, Statistics

# Clear existing data
print("Clearing existing data...")
EmergencyAlert.objects.all().delete()
Responder.objects.all().delete()
AlertAssignment.objects.all().delete()
Statistics.objects.all().delete()

# Create Responders
print("Creating responders...")
responders_data = [
    {
        'name': 'Downtown Fire Station',
        'responder_type': 'fire',
        'phone': '911-0001',
        'email': 'downtown.fire@city.gov',
        'location': 'Downtown District',
        'is_available': True,
    },
    {
        'name': 'North Ambulance Unit',
        'responder_type': 'ambulance',
        'phone': '911-0002',
        'email': 'north.ambulance@city.gov',
        'location': 'North Zone',
        'is_available': True,
    },
    {
        'name': 'Police Department Unit 1',
        'responder_type': 'police',
        'phone': '911-0003',
        'email': 'unit1.police@city.gov',
        'location': 'Central District',
        'is_available': False,
    },
    {
        'name': 'HazMat Response Team',
        'responder_type': 'hazmat',
        'phone': '911-0004',
        'email': 'hazmat@city.gov',
        'location': 'Industrial Zone',
        'is_available': True,
    },
    {
        'name': 'Airport Fire Department',
        'responder_type': 'fire',
        'phone': '911-0005',
        'email': 'airport.fire@city.gov',
        'location': 'Airport',
        'is_available': True,
    },
    {
        'name': 'East District Ambulance',
        'responder_type': 'ambulance',
        'phone': '911-0006',
        'email': 'east.ambulance@city.gov',
        'location': 'East Zone',
        'is_available': True,
    },
]

responders = []
for data in responders_data:
    responder = Responder.objects.create(**data)
    responders.append(responder)
    print(f"✓ Created responder: {responder.name}")

# Create Emergency Alerts
print("\nCreating emergency alerts...")
alerts_data = [
    {
        'title': 'Building Fire in Downtown',
        'description': 'Multi-story commercial building on fire. Multiple residents need evacuation assistance.',
        'priority': 'critical',
        'status': 'active',
        'location': '123 Main Street, Downtown',
        'latitude': 40.7128,
        'longitude': -74.0060,
        'phone_contact': '555-0001',
        'email_contact': 'witness@example.com',
    },
    {
        'title': 'Traffic Accident on Highway 101',
        'description': 'Major collision involving 5 vehicles. Multiple injuries reported.',
        'priority': 'high',
        'status': 'active',
        'location': 'Highway 101, Mile 45',
        'latitude': 40.7580,
        'longitude': -73.9855,
        'phone_contact': '555-0002',
        'email_contact': 'driver@example.com',
    },
    {
        'title': 'Chemical Spill at Industrial Park',
        'description': 'Hazardous chemical spill in warehouse. Area evacuated.',
        'priority': 'critical',
        'status': 'active',
        'location': 'Industrial Park, Building C',
        'latitude': 40.6892,
        'longitude': -74.1745,
        'phone_contact': '555-0003',
        'email_contact': 'manager@industrial.com',
    },
    {
        'title': 'Medical Emergency - Heart Attack',
        'description': 'Elderly person experiencing severe chest pain and shortness of breath.',
        'priority': 'high',
        'status': 'pending',
        'location': '456 Oak Avenue, Residential District',
        'latitude': 40.7489,
        'longitude': -73.9680,
        'phone_contact': '555-0004',
        'email_contact': 'family@example.com',
    },
    {
        'title': 'Suspicious Package Report',
        'description': 'Unattended package found in shopping mall. Bomb squad notified.',
        'priority': 'high',
        'status': 'pending',
        'location': 'Central Shopping Mall',
        'latitude': 40.7614,
        'longitude': -73.9776,
        'phone_contact': '555-0005',
        'email_contact': 'security@mall.com',
    },
    {
        'title': 'Minor Traffic Incident',
        'description': 'Two-vehicle collision with minor injuries.',
        'priority': 'low',
        'status': 'resolved',
        'location': '789 Elm Street',
        'latitude': 40.7505,
        'longitude': -73.9934,
        'phone_contact': '555-0006',
        'email_contact': 'incident@example.com',
        'resolved_at': timezone.now() - timedelta(hours=2),
    },
]

alerts = []
for data in alerts_data:
    alert = EmergencyAlert.objects.create(**data)
    alerts.append(alert)
    print(f"✓ Created alert: {alert.title} ({alert.get_priority_display()})")

# Assign responders to alerts
print("\nAssigning responders to alerts...")
assignments = [
    (alerts[0], responders[0]),  # Building fire -> Fire Station
    (alerts[0], responders[1]),  # Building fire -> Ambulance
    (alerts[1], responders[1]),  # Highway accident -> Ambulance
    (alerts[1], responders[2]),  # Highway accident -> Police
    (alerts[2], responders[3]),  # Chemical spill -> HazMat
    (alerts[2], responders[0]),  # Chemical spill -> Fire
    (alerts[3], responders[5]),  # Medical -> Ambulance
    (alerts[4], responders[2]),  # Suspicious package -> Police
]

for alert, responder in assignments:
    assignment = AlertAssignment.objects.create(alert=alert, responder=responder)
    print(f"✓ Assigned {responder.name} to {alert.title}")

# Create Statistics
print("\nCreating statistics...")
stats = Statistics.objects.create(
    total_alerts=len(alerts),
    active_alerts=EmergencyAlert.objects.filter(status='active').count(),
    resolved_alerts=EmergencyAlert.objects.filter(status='resolved').count(),
    average_response_time=8,
)
print(f"✓ Created statistics: {stats}")

print("\n" + "="*60)
print("✅ Sample data population completed successfully!")
print("="*60)
print(f"Total Alerts Created: {EmergencyAlert.objects.count()}")
print(f"Total Responders Created: {Responder.objects.count()}")
print(f"Total Assignments Created: {AlertAssignment.objects.count()}")
print("="*60)
