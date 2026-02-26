from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from emergency_app.models import ResponderProfile

class Command(BaseCommand):
    help = 'Create sample responders (Ambulance, Fire, Police, HazMat, Rescue, Volunteers)'

    def handle(self, *args, **options):
        # Sample responder data
        responders_data = [
            # Ambulance/Doctors
            {
                'username': 'dr_smith',
                'first_name': 'Dr. John',
                'last_name': 'Smith',
                'email': 'dr.smith@hospital.com',
                'password': 'password123',
                'responder_type': 'ambulance',
                'badge_number': 'AMB001',
                'phone': '+1-555-0101',
                'station': 'Central Hospital',
            },
            {
                'username': 'dr_williams',
                'first_name': 'Dr. Sarah',
                'last_name': 'Williams',
                'email': 'dr.williams@hospital.com',
                'password': 'password123',
                'responder_type': 'ambulance',
                'badge_number': 'AMB002',
                'phone': '+1-555-0102',
                'station': 'Central Hospital',
            },
            {
                'username': 'paramedic_jones',
                'first_name': 'Mike',
                'last_name': 'Jones',
                'email': 'mike.jones@ambulance.com',
                'password': 'password123',
                'responder_type': 'ambulance',
                'badge_number': 'AMB003',
                'phone': '+1-555-0103',
                'station': 'Downtown Station',
            },
            # Fire Department
            {
                'username': 'ff_chief_brown',
                'first_name': 'Chief Robert',
                'last_name': 'Brown',
                'email': 'chief.brown@fire.gov',
                'password': 'password123',
                'responder_type': 'fire',
                'badge_number': 'FIRE001',
                'phone': '+1-555-0201',
                'station': 'Fire Station 1',
            },
            {
                'username': 'ff_davis',
                'first_name': 'James',
                'last_name': 'Davis',
                'email': 'james.davis@fire.gov',
                'password': 'password123',
                'responder_type': 'fire',
                'badge_number': 'FIRE002',
                'phone': '+1-555-0202',
                'station': 'Fire Station 1',
            },
            {
                'username': 'ff_miller',
                'first_name': 'Chris',
                'last_name': 'Miller',
                'email': 'chris.miller@fire.gov',
                'password': 'password123',
                'responder_type': 'fire',
                'badge_number': 'FIRE003',
                'phone': '+1-555-0203',
                'station': 'Fire Station 2',
            },
            # Police
            {
                'username': 'officer_johnson',
                'first_name': 'Officer David',
                'last_name': 'Johnson',
                'email': 'david.johnson@police.gov',
                'password': 'password123',
                'responder_type': 'police',
                'badge_number': 'POLICE001',
                'phone': '+1-555-0301',
                'station': 'Downtown Police Station',
            },
            {
                'username': 'officer_wilson',
                'first_name': 'Officer Lisa',
                'last_name': 'Wilson',
                'email': 'lisa.wilson@police.gov',
                'password': 'password123',
                'responder_type': 'police',
                'badge_number': 'POLICE002',
                'phone': '+1-555-0302',
                'station': 'Downtown Police Station',
            },
            {
                'username': 'detective_garcia',
                'first_name': 'Detective Maria',
                'last_name': 'Garcia',
                'email': 'maria.garcia@police.gov',
                'password': 'password123',
                'responder_type': 'police',
                'badge_number': 'POLICE003',
                'phone': '+1-555-0303',
                'station': 'Precinct 5',
            },
            # HazMat Team
            {
                'username': 'hazmat_rodriguez',
                'first_name': 'Carlos',
                'last_name': 'Rodriguez',
                'email': 'carlos.rodriguez@hazmat.gov',
                'password': 'password123',
                'responder_type': 'hazmat',
                'badge_number': 'HAZMAT001',
                'phone': '+1-555-0401',
                'station': 'HazMat Operations Center',
            },
            {
                'username': 'hazmat_lee',
                'first_name': 'Thomas',
                'last_name': 'Lee',
                'email': 'thomas.lee@hazmat.gov',
                'password': 'password123',
                'responder_type': 'hazmat',
                'badge_number': 'HAZMAT002',
                'phone': '+1-555-0402',
                'station': 'HazMat Operations Center',
            },
            # Rescue Team
            {
                'username': 'rescue_anderson',
                'first_name': 'Jack',
                'last_name': 'Anderson',
                'email': 'jack.anderson@rescue.gov',
                'password': 'password123',
                'responder_type': 'rescue',
                'badge_number': 'RESCUE001',
                'phone': '+1-555-0501',
                'station': 'Rescue Unit Alpha',
            },
            {
                'username': 'rescue_taylor',
                'first_name': 'Emma',
                'last_name': 'Taylor',
                'email': 'emma.taylor@rescue.gov',
                'password': 'password123',
                'responder_type': 'rescue',
                'badge_number': 'RESCUE002',
                'phone': '+1-555-0502',
                'station': 'Rescue Unit Beta',
            },
            # Volunteers
            {
                'username': 'volunteer_thomas',
                'first_name': 'John',
                'last_name': 'Thomas',
                'email': 'john.thomas@volunteer.org',
                'password': 'password123',
                'responder_type': 'volunteer',
                'badge_number': 'VOL001',
                'phone': '+1-555-0601',
                'station': 'Community Center',
            },
            {
                'username': 'volunteer_martin',
                'first_name': 'Patricia',
                'last_name': 'Martin',
                'email': 'patricia.martin@volunteer.org',
                'password': 'password123',
                'responder_type': 'volunteer',
                'badge_number': 'VOL002',
                'phone': '+1-555-0602',
                'station': 'Community Center',
            },
            {
                'username': 'volunteer_jackson',
                'first_name': 'Michael',
                'last_name': 'Jackson',
                'email': 'michael.jackson@volunteer.org',
                'password': 'password123',
                'responder_type': 'volunteer',
                'badge_number': 'VOL003',
                'phone': '+1-555-0603',
                'station': 'Red Cross Chapter',
            },
        ]

        created_count = 0
        for responder_data in responders_data:
            # Extract responder-specific data
            username = responder_data['username']
            email = responder_data['email']
            password = responder_data['password']
            first_name = responder_data['first_name']
            last_name = responder_data['last_name']
            
            responder_type = responder_data['responder_type']
            badge_number = responder_data['badge_number']
            phone = responder_data['phone']
            station = responder_data['station']

            # Create User if doesn't exist
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    first_name=first_name,
                    last_name=last_name
                )
                self.stdout.write(self.style.SUCCESS(f'✓ Created user: {username}'))
            else:
                user = User.objects.get(username=username)
                self.stdout.write(self.style.WARNING(f'⚠ User already exists: {username}'))

            # Create ResponderProfile if doesn't exist
            if not ResponderProfile.objects.filter(user=user).exists():
                ResponderProfile.objects.create(
                    user=user,
                    responder_type=responder_type,
                    badge_number=badge_number,
                    phone=phone,
                    station=station,
                    status='available',
                    is_available=True
                )
                self.stdout.write(self.style.SUCCESS(f'✓ Created responder: {badge_number} - {first_name} {last_name}'))
                created_count += 1
            else:
                self.stdout.write(self.style.WARNING(f'⚠ Responder profile already exists for: {username}'))

        self.stdout.write(self.style.SUCCESS(f'\n✅ Successfully created {created_count} responders'))
        self.stdout.write(self.style.SUCCESS('Responder Types Created:'))
        self.stdout.write('  🚑 Ambulance/Doctors (3 responders)')
        self.stdout.write('  🚒 Fire Department (3 responders)')
        self.stdout.write('  🚓 Police (3 responders)')
        self.stdout.write('  ⚠️  HazMat Team (2 responders)')
        self.stdout.write('  🆘 Rescue Team (2 responders)')
        self.stdout.write('  👥 Volunteers (3 responders)')
        self.stdout.write('\n📝 Use command: python manage.py create_responders')
