# Responder Login System Guide

## Overview
The Smart Emergency system now includes a comprehensive responder authentication system that allows emergency responders from different departments to login with their unique badge numbers and credentials.

## System Features

### 🔐 Authentication System
- **Dual Login Portals**: Separate login pages for emergency reporters and responders
- **Badge-Based Authentication**: Each responder has a unique badge number (e.g., POLICE001, AMB001)
- **Role-Based Access**: Different dashboard and features based on responder type
- **Session Management**: Secure session-based authentication with automatic logout

### 👥 Responder Types
The system supports 6 types of emergency responders:
- 🚑 **Ambulance/Doctors** - Medical emergency response
- 🚒 **Fire Department** - Fire and rescue operations  
- 🚓 **Police** - Law enforcement and security
- ⚠️ **HazMat Team** - Hazardous materials specialists
- 🆘 **Rescue Team** - Search and rescue operations
- 👥 **Volunteers** - Community volunteer responders

## Login Credentials

### Sample Responder Accounts (16 total)

#### 🚑 Ambulance/Doctors
| Badge | Username | Password | Full Name |
|-------|----------|----------|-----------|
| AMB001 | dr_smith | password123 | Dr. John Smith |
| AMB002 | dr_williams | password123 | Dr. Sarah Williams |
| AMB003 | paramedic_jones | password123 | Mike Jones |

#### 🚒 Fire Department
| Badge | Username | Password | Full Name |
|-------|----------|----------|-----------|
| FIRE001 | ff_chief_brown | password123 | Chief Robert Brown |
| FIRE002 | ff_davis | password123 | James Davis |
| FIRE003 | ff_miller | password123 | Chris Miller |

#### 🚓 Police
| Badge | Username | Password | Full Name |
|-------|----------|----------|-----------|
| POLICE001 | officer_johnson | password123 | Officer David Johnson |
| POLICE002 | officer_wilson | password123 | Officer Lisa Wilson |
| POLICE003 | detective_garcia | password123 | Detective Maria Garcia |

#### ⚠️ HazMat Team
| Badge | Username | Password | Full Name |
|-------|----------|----------|-----------|
| HAZMAT001 | hazmat_rodriguez | password123 | Carlos Rodriguez |
| HAZMAT002 | hazmat_lee | password123 | Thomas Lee |

#### 🆘 Rescue Team
| Badge | Username | Password | Full Name |
|-------|----------|----------|-----------|
| RESCUE001 | rescue_anderson | password123 | Jack Anderson |
| RESCUE002 | rescue_taylor | password123 | Emma Taylor |

#### 👥 Volunteers
| Badge | Username | Password | Full Name |
|-------|----------|----------|-----------|
| VOL001 | volunteer_thomas | password123 | John Thomas |
| VOL002 | volunteer_martin | password123 | Patricia Martin |
| VOL003 | volunteer_jackson | password123 | Michael Jackson |

## How to Access

### Public Emergency Reporter Login
**URL**: `http://localhost:8000/`
- Used by the public to report emergencies
- Requires: Name, Email, Phone (optional), Password
- Auto-redirects to dashboard after login

### Responder Login Portal
**URL**: `http://localhost:8000/responder-login/`
- Used by emergency responders to login
- Step 1: Select your responder type (Ambulance, Fire, Police, HazMat, Rescue, Volunteers)
- Step 2: Enter your Badge Number (e.g., POLICE001)
- Step 3: Enter your Username (e.g., officer_johnson)
- Step 4: Enter your Password (password123 for all sample accounts)

## Testing the System

### Quick Test Procedure
1. Navigate to `http://localhost:8000/responder-login/`
2. Select "🚓 Police" as responder type
3. Enter Badge Number: `POLICE001`
4. Enter Username: `officer_johnson`
5. Enter Password: `password123`
6. Click "Login as Responder"
7. You should be redirected to the responder dashboard

### Alternative Test (Fire Department)
1. Navigate to `http://localhost:8000/responder-login/`
2. Select "🚒 Fire Department" as responder type
3. Enter Badge Number: `FIRE001`
4. Enter Username: `ff_chief_brown`
5. Enter Password: `password123`
6. Click "Login as Responder"

## Database Management

### Create Sample Responders
If you need to recreate the sample responders:
```bash
python manage.py create_responders
```

### View All Responders in Django Admin
```
URL: http://localhost:8000/admin/
Username: admin
Password: (set with python set_admin_password.py)
Navigate to: Emergency App > Responder Profiles
```

## Features by Responder Type

### Role-Based Responsibilities
- **Ambulance/Doctors**: Respond to medical emergencies, provide first aid
- **Fire Department**: Combat fires, perform rescue operations
- **Police**: Maintain order, investigate incidents
- **HazMat Team**: Handle hazardous material incidents
- **Rescue Team**: Perform search and rescue operations
- **Volunteers**: Provide community support and assistance

## User Flow

```
┌─────────────────────────┐
│  Emergency System Home  │
└────────────┬────────────┘
             │
       ┌─────┴─────┐
       │            │
       ▼            ▼
  ┌─────────┐  ┌──────────────┐
  │ Public  │  │ Responder    │
  │ Login   │  │ Login        │
  └────┬────┘  └──────┬───────┘
       │               │
       ▼               ▼
  ┌─────────┐  ┌──────────────┐
  │Public   │  │Responder     │
  │Dashboard│  │Dashboard     │
  └─────────┘  └──────────────┘
```

## Security Notes

⚠️ **Important Security Information**:
- **Sample passwords** (password123) are for testing only
- In production, use strong, unique passwords
- Enable HTTPS for secure credential transmission
- Session timeout should be configured (currently: browser session)
- Badge numbers are unique identifiers - never share credentials
- All login attempts are tracked in Django logs

## Troubleshooting

### "Badge number does not match" Error
- Ensure the badge number matches exactly (case-sensitive)
- Check the credentials table above for correct badge format
- Example: Use `POLICE001` not `police001`

### "Username not found" Error
- Verify you entered the correct username
- Check that the sample responders were created with `python manage.py create_responders`
- Look at the credentials table for the correct username

### "Invalid password" Error
- All sample accounts use password: `password123`
- Verify you entered the password correctly
- Password is case-sensitive

### Responder Type Mismatch Error
- Selected responder type must match the badge number's type
- Example: Badge `POLICE001` requires selecting "🚓 Police"
- Select the correct type based on your badge

## Next Steps

1. **Responder Dashboard**: View assigned emergency alerts and updates
2. **Alert Acceptance**: Accept or decline emergency assignments
3. **Location Tracking**: Real-time GPS location updates
4. **Status Updates**: Report progress on emergency response
5. **Communication**: Receive notifications and messages

## Support

For issues or questions:
- Check the troubleshooting section above
- Review Django error logs in the terminal
- Verify all responders are created: `python manage.py create_responders`
- Check database connectivity: `python manage.py shell`

---

**Last Updated**: February 2026
**System Version**: Smart Emergency v1.0
**Django Version**: 6.0.1
