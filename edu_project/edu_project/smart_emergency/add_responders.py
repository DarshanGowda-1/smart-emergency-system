#!/usr/bin/env python
"""
Quick script to add sample responders to the database
Run this from the smart_emergency directory:
python ../add_responders.py
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
django.setup()

from django.contrib.auth.models import User
from emergency_app.models import ResponderProfile

def add_responders():
    """Add sample responders to the database"""
    
    responders_data = [
        # Ambulance/Doctors
        ('dr_smith', 'Dr. John', 'Smith', 'dr.smith@hospital.com', 'password123', 
         'ambulance', 'AMB001', '+1-555-0101', 'Central Hospital'),
        ('dr_williams', 'Dr. Sarah', 'Williams', 'dr.williams@hospital.com', 'password123',
         'ambulance', 'AMB002', '+1-555-0102', 'Central Hospital'),
        ('paramedic_jones', 'Mike', 'Jones', 'mike.jones@ambulance.com', 'password123',
         'ambulance', 'AMB003', '+1-555-0103', 'Downtown Station'),
         ('dr_darshan', 'Darshan', 'Gowda', 'darshandarshangowda14@gmail.com', 'Darshan123',
         'ambulance', 'AMB004', '8660893464', 'Downtown Station'),
        
        # Fire Department
        ('ff_chief_brown', 'Chief Robert', 'Brown', 'chief.brown@fire.gov', 'password123',
         'fire', 'FIRE001', '+1-555-0201', 'Fire Station 1'),
        ('ff_davis', 'James', 'Davis', 'james.davis@fire.gov', 'password123',
         'fire', 'FIRE002', '+1-555-0202', 'Fire Station 1'),
        ('ff_miller', 'Chris', 'Miller', 'chris.miller@fire.gov', 'password123',
         'fire', 'FIRE003', '+1-555-0203', 'Fire Station 2'),
        
        # Police
        ('officer_johnson', 'Officer David', 'Johnson', 'david.johnson@police.gov', 'password123',
         'police', 'POLICE001', '+1-555-0301', 'Downtown Police Station'),
        ('officer_wilson', 'Officer Lisa', 'Wilson', 'lisa.wilson@police.gov', 'password123',
         'police', 'POLICE002', '+1-555-0302', 'Downtown Police Station'),
        ('detective_garcia', 'Detective Maria', 'Garcia', 'maria.garcia@police.gov', 'password123',
         'police', 'POLICE003', '+1-555-0303', 'Precinct 5'),
        
        # HazMat Team
        ('hazmat_rodriguez', 'Carlos', 'Rodriguez', 'carlos.rodriguez@hazmat.gov', 'password123',
         'hazmat', 'HAZMAT001', '+1-555-0401', 'HazMat Operations Center'),
        ('hazmat_lee', 'Thomas', 'Lee', 'thomas.lee@hazmat.gov', 'password123',
         'hazmat', 'HAZMAT002', '+1-555-0402', 'HazMat Operations Center'),
        
        # Rescue Team
        ('rescue_anderson', 'Jack', 'Anderson', 'jack.anderson@rescue.gov', 'password123',
         'rescue', 'RESCUE001', '+1-555-0501', 'Rescue Unit Alpha'),
        ('rescue_taylor', 'Emma', 'Taylor', 'emma.taylor@rescue.gov', 'password123',
         'rescue', 'RESCUE002', '+1-555-0502', 'Rescue Unit Beta'),
        
        # Volunteers
        ('volunteer_thomas', 'John', 'Thomas', 'john.thomas@volunteer.org', 'password123',
         'volunteer', 'VOL001', '+1-555-0601', 'Community Center'),
        ('volunteer_martin', 'Patricia', 'Martin', 'patricia.martin@volunteer.org', 'password123',
         'volunteer', 'VOL002', '+1-555-0602', 'Community Center'),
        ('volunteer_jackson', 'Michael', 'Jackson', 'michael.jackson@volunteer.org', 'password123',
         'volunteer', 'VOL003', '+1-555-0603', 'Red Cross Chapter'),
    ]
    
    created_count = 0
    skipped_count = 0
    
    print("\n🚀 Adding Emergency Responders...\n")
    
    for data in responders_data:
        username, first_name, last_name, email, password, resp_type, badge, phone, station = data
        
        # Create or get user
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
            }
        )
        
        if created:
            user.set_password(password)
            user.save()
            print(f"✓ Created user: {username}")
        else:
            print(f"⚠ User exists: {username}")
        
        # Create responder profile
        responder, resp_created = ResponderProfile.objects.get_or_create(
            user=user,
            defaults={
                'responder_type': resp_type,
                'badge_number': badge,
                'phone': phone,
                'station': station,
                'status': 'available',
                'is_available': True,
            }
        )
        
        if resp_created:
            print(f"✓ Created responder: {badge} - {first_name} {last_name}")
            created_count += 1
        else:
            skipped_count += 1
    
    print(f"\n✅ Complete!")
    print(f"Created: {created_count} responders")
    print(f"Skipped: {skipped_count} (already exist)")
    print("\n📋 Responder Types:")
    print("  🚑 Ambulance/Doctors (4)")
    print("  🚒 Fire Department (3)")
    print("  🚓 Police (3)")
    print("  ⚠️  HazMat Team (2)")
    print("  🆘 Rescue Team (2)")
    print("  👥 Volunteers (3)")
    print("\nTotal: 16 responders")

if __name__ == '__main__':
    add_responders()
