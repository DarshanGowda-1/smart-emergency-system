# 📱 SMS Alert Configuration Guide

## Overview
The Emergency Management System now sends SMS alerts to responders via Twilio whenever a new emergency alert is created. This guide explains how to set up and enable SMS functionality.

## Features
✅ Automatic SMS sent to responders when new alert is created  
✅ SMS includes alert title, priority, location, and description  
✅ Responders are filtered by alert type (medical, fire, crime, etc.)  
✅ SMS tracked with delivery status (sent/failed)  

## Step 1: Get Twilio Account

### Free Account Setup
1. Go to [www.twilio.com](https://www.twilio.com)
2. Sign up for a free account
3. Verify your email and phone number
4. Get your **Account SID** and **Auth Token** from the dashboard

### Get a Phone Number
1. In your Twilio dashboard, go to "Phone Numbers"
2. Click "Get Your First Twilio Phone Number"
3. Accept the default number (or choose your own)
4. Copy the phone number in E.164 format: `+1234567890`

## Step 2: Install Twilio SDK
```bash
pip install twilio>=8.10.0
```

Or if already installed from requirements:
```bash
pip install -r requirements.txt
```

## Step 3: Configure Environment Variables

Set these environment variables on your system:

### Windows (PowerShell)
```powershell
$env:TWILIO_ACCOUNT_SID = "your_account_sid_here"
$env:TWILIO_AUTH_TOKEN = "your_auth_token_here"
$env:TWILIO_PHONE_NUMBER = "+1234567890"
$env:SMS_ENABLED = "True"
```

### Windows (Command Prompt)
```cmd
set TWILIO_ACCOUNT_SID=your_account_sid_here
set TWILIO_AUTH_TOKEN=your_auth_token_here
set TWILIO_PHONE_NUMBER=+1234567890
set SMS_ENABLED=True
```

### Linux/Mac
```bash
export TWILIO_ACCOUNT_SID="your_account_sid_here"
export TWILIO_AUTH_TOKEN="your_auth_token_here"
export TWILIO_PHONE_NUMBER="+1234567890"
export SMS_ENABLED="True"
```

### Or in `.env` file (Python-dotenv)
```
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
SMS_ENABLED=True
```

Then install and load:
```bash
pip install python-dotenv
```

Add to `settings.py` at the top:
```python
from dotenv import load_dotenv
load_dotenv()
```

## Step 4: Ensure Responders Have Phone Numbers

SMS will be sent to responders with valid phone numbers. Make sure:
1. Go to Django admin: http://127.0.0.1:8000/admin/
2. Navigate to Responder Profiles
3. Add phone numbers to responders (format: international like +14155552671)

## Step 5: Test SMS Sending

### Option A: Create Alert from Dashboard
1. Go to http://127.0.0.1:8000/create-alert/
2. Create a test alert
3. Check the Django logs for SMS delivery status

### Option B: Django Shell
```bash
python manage.py shell
```

```python
from emergency_app.models import ResponderProfile, EmergencyAlert
from emergency_app.services import NotificationService

# Create test alert
alert = EmergencyAlert.objects.create(
    title="Test Alert",
    description="Testing SMS functionality",
    location="Test Location",
    latitude=40.7128,
    longitude=-74.0060,
    alert_type="medical",
    priority="high",
    status="active"
)

# Send SMS to responders
NotificationService.notify_responders_of_alert(alert)
```

## Configuration Reference

### Settings in `smart_emergency/settings.py`
```python
# Twilio SMS Gateway
TWILIO_ACCOUNT_SID = 'your_account_sid'      # From Twilio Console
TWILIO_AUTH_TOKEN = 'your_auth_token'        # From Twilio Console  
TWILIO_PHONE_NUMBER = '+1234567890'          # Your Twilio phone number
SMS_ENABLED = True                           # Set to False to disable SMS
```

## Troubleshooting

### SMS Not Sending?

1. **Check Configuration**
   ```python
   python manage.py shell
   from django.conf import settings
   print(settings.TWILIO_ACCOUNT_SID)
   print(settings.SMS_ENABLED)
   ```

2. **Verify Responder Phone Numbers**
   - Ensure phone numbers are in E.164 format: `+1234567890`
   - Check Django admin for phone numbers

3. **Check Logs**
   - Django console will show SMS delivery status
   - Look for success message: `SMS sent successfully to {phone_number}`
   - Or error message: `SMS delivery failed...`

4. **Test with Twilio Console**
   - Go to [Twilio Console Logs](https://www.twilio.com/console/sms/logs)
   - Check for sent/failed messages

### Common Issues

**Issue**: "Twilio not configured. SMS not sent"  
**Solution**: Verify TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN are set correctly

**Issue**: "SMS delivery failed: Invalid To number"  
**Solution**: Responder phone number is not in E.164 format (+{country_code}{number})

**Issue**: "SSL: CERTIFICATE_VERIFY_FAILED"  
**Solution**: This usually happens in development. Twilio should still work - check your certificate setup

## SMS Message Format

When an alert is created, responders in the matching department receive:

```
🚨 ALERT: Serious Injury (High) at Downtown Hospital. Details: Patient collapsed during surgery requires immediate...
```

The system also sends detailed email with full information.

## Development vs Production

### Development Mode
- Set `SMS_ENABLED = False` to disable actual SMS sending
- System will log what SMS would be sent
- Useful for testing without charges

### Production Mode
- Use strong Twilio credentials
- Enable `SMS_ENABLED = True`
- Monitor SMS spending in Twilio console
- Twilio charges ~$0.0075 per SMS

## Features Enhanced by SMS

When an alert is created:
1. ✅ SMS sent to matching responders
2. ✅ Email sent with detailed information
3. ✅ Push notifications (if available)
4. ✅ WebSocket real-time updates
5. ✅ Auto-assignment to responders
6. ✅ Notification tracking in database

---

**Questions?** Check the main README.md or Django logs for detailed information.
