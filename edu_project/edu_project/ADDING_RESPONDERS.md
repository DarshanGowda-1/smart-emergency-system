# Adding Emergency Responders

This guide explains how to add responders to the Smart Emergency Management System.

## Responder Types Available

- 🚑 **Ambulance/Doctors** - Medical emergency responders
- 🚒 **Fire Department** - Fire and rescue firefighters
- 🚓 **Police** - Law enforcement officers
- ⚠️ **HazMat Team** - Hazardous materials specialists
- 🆘 **Rescue Team** - Specialized rescue personnel
- 👥 **Volunteers** - Community volunteers

## Method 1: Using Django Management Command (Recommended)

Navigate to the project directory and run:

```bash
cd smart_emergency
python manage.py create_responders
```

This will create 16 sample responders across all categories.

## Method 2: Using Python Script

From the `smart_emergency` directory:

```bash
python add_responders.py
```

## Sample Responder Credentials

After running either command, you can login as any responder:

### Ambulance/Doctors
- Username: `dr_smith` | Password: `password123`
- Username: `dr_williams` | Password: `password123`
- Username: `paramedic_jones` | Password: `password123`

### Fire Department
- Username: `ff_chief_brown` | Password: `password123`
- Username: `ff_davis` | Password: `password123`
- Username: `ff_miller` | Password: `password123`

### Police
- Username: `officer_johnson` | Password: `password123`
- Username: `officer_wilson` | Password: `password123`
- Username: `detective_garcia` | Password: `password123`

### HazMat Team
- Username: `hazmat_rodriguez` | Password: `password123`
- Username: `hazmat_lee` | Password: `password123`

### Rescue Team
- Username: `rescue_anderson` | Password: `password123`
- Username: `rescue_taylor` | Password: `password123`

### Volunteers
- Username: `volunteer_thomas` | Password: `password123`
- Username: `volunteer_martin` | Password: `password123`
- Username: `volunteer_jackson` | Password: `password123`

## Adding Responders Manually

1. Go to Admin Panel: http://localhost:8000/admin/
2. Login with admin credentials
3. Navigate to "Responder Profiles"
4. Click "Add Responder Profile"
5. Fill in details and select responder type
6. Save

## View All Responders

After adding responders, view them at:
- Dashboard: http://localhost:8000/ (after login)
- Responders List: http://localhost:8000/responders/
