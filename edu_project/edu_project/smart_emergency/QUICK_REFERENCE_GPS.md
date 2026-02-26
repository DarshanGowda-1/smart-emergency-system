# 📋 Quick Reference: GPS Location & Validation Features

## ⚡ Quick Start

1. **Open Form**: http://localhost:8000/emergency-app/alert/create/
2. **Enter Details**: Name (min 2 chars), Phone (valid format), Email (valid format)
3. **Get GPS**: Click "📡 Get My Location" button
4. **See Nearby**: View emergencies within 5 km radius
5. **Submit**: Fill details and click "Create Alert & Notify Responders"

---

## 📝 Valid Input Formats

### Phone Number ☎️
✅ **Accepted Formats**:
- +1-555-0123
- (555) 123-4567  
- +1 555 0123
- +12125550123
- 555-0123-9012

❌ **Rejected Formats**:
- invalid
- 123
- abc-def-ghij
- (no numbers)

### Email Address 📧
✅ **Accepted Formats**:
- user@example.com
- john.smith@company.co.uk
- emergency+alert@service.org

❌ **Rejected Formats**:
- user@
- @example.com
- user(at)example.com
- no domain

### Name Field 👤
✅ **Valid**:
- John Smith (minimum 2 characters)
- Maria Garcia
- A.B. (initials, 2+ chars)

❌ **Invalid**:
- J (only 1 character)
- (blank/empty)

### GPS Coordinates 📍
✅ **Valid**:
- Latitude: 40.7128, Longitude: -74.0060
- Latitude: 51.5074, Longitude: -0.1278
- Any non-zero decimal coordinates

❌ **Invalid**:
- Latitude: 0, Longitude: 0 (must capture with button)
- Invalid (must be numeric)
- Missing (required field)

---

## 🛠️ API Endpoints

### Get Nearby Alerts
```
GET /api/nearby-alerts/

Parameters:
  latitude=40.7128 (required)
  longitude=-74.0060 (required)
  radius=5 (optional, default=5 km)

Example:
/api/nearby-alerts/?latitude=40.7128&longitude=-74.0060&radius=5

Response:
{
  "status": "success",
  "count": 2,
  "radius_km": 5,
  "alerts": [...]
}
```

### Create Emergency Alert
```
POST /api/alerts/

Required Fields:
- title
- description
- alert_type (medical|fire|accident|crime|hazmat|other)
- priority (low|medium|high|critical)
- phone_contact (valid format)
- email_contact (valid format)
- reporter_name (min 2 chars)
- latitude (non-zero)
- longitude (non-zero)
- location

Example Response:
{
  "id": 123,
  "message": "Alert created successfully",
  "status": "success"
}
```

---

## 🔴 Error Messages & Solutions

| Error Message | Cause | Fix |
|---|---|---|
| "Reporter name is required" | Name field empty | Enter your full name |
| "Name must be at least 2 characters" | Name too short | Enter at least 2 characters |
| "Phone number is required" | Phone field empty | Enter your phone number |
| "Invalid phone number format" | Wrong format | Use +1-555-0123 format |
| "Email address is required" | Email field empty | Enter your email |
| "Invalid email address" | Wrong format | Use user@example.com format |
| "GPS location is required" | No GPS captured | Click "Get My Location" button |
| "Invalid GPS coordinates" | Invalid numbers | Click button to auto-capture |
| "Position unavailable" | GPS error | Move to clear area, try again |
| "Location access denied" | Browser permission | Enable in browser settings |

---

## 🎯 Feature Comparison

### Before vs After

| Feature | Before | After |
|---------|--------|-------|
| Phone Validation | None | ✅ International format check |
| Email Validation | None | ✅ Format validation |
| Name Required | No | ✅ Min 2 characters required |
| GPS Capture | Manual entry | ✅ Auto-capture button |
| GPS Required | Optional | ✅ Required field |
| Nearby Alerts | None | ✅ Show within 5 km radius |
| Distance Calc | None | ✅ Haversine formula |
| Form Errors | None | ✅ Inline error messages |

---

## 📱 Mobile Usage

### On Mobile Devices:
1. **GPS Works Better**: Mobile phones have native GPS
2. **Faster Capture**: Usually obtains location in < 2 seconds
3. **Responsive Form**: Optimized for small screens
4. **Touch-Friendly**: Large buttons for easy tapping

### Mobile Testing:
```bash
# Test on mobile browser
http://YOUR_SERVER_IP:8000/emergency-app/alert/create/
```

---

## 🔐 Validation Layers

### Layer 1: Client-Side (JavaScript)
- Real-time form validation
- GPS button interaction
- Visual error highlighting
- Prevents empty form submission

### Layer 2: Server-Side (Python/Django)
- Regex validation for phone/email
- Name length check
- GPS coordinates check
- Format validation
- **Re-validates all fields** (never trust client)

### Layer 3: Database
- Model constraints
- Required field checks
- Data type validation

---

## 📊 Distance Calculation

### How Nearby Alerts Work:
1. User clicks "Get My Location"
2. System captures user's GPS (lat, lon)
3. User submits form
4. Backend queries all active alerts
5. For each alert with GPS:
   - Uses **Haversine formula** to calculate distance
   - If distance ≤ 5 km: includes in nearby list
6. Results sorted by distance (closest first)
7. Displayed with one-click access links

### Distance Formula:
```
Haversine = 2 × arcsin(√(sin²(Δφ/2) + cos(φ1) × cos(φ2) × sin²(Δλ/2)))
Distance = R × Haversine  (R = 6371 km for Earth)
```

**Example**:
- User at: 40.7128, -74.0060 (NYC)
- Alert at: 40.7200, -74.0050
- Distance: ~0.81 km (within 5 km radius)
- Status: ✅ Included in nearby alerts

---

## 🧪 Testing Checklist

### Validation Tests
- [ ] Submit empty form → Errors for all fields
- [ ] Enter 1-char name → Error shown
- [ ] Enter invalid phone → Error shown
- [ ] Enter invalid email → Error shown
- [ ] Skip GPS capture → Error on submit

### GPS Tests
- [ ] Click GPS button → Permission popup
- [ ] Allow permission → Coordinates populate
- [ ] Deny permission → Error message shown
- [ ] Try again after denying → Works (after re-enabling)

### Nearby Alerts Tests
- [ ] Capture GPS → Nearby alerts appear/don't appear (5km radius)
- [ ] Multiple alerts visible → Sorted by distance
- [ ] Click alert → Opens detail page
- [ ] Change GPS → Recalculates nearby alerts

### Form Submission Tests
- [ ] All fields valid → Alert created ✅
- [ ] Any field invalid → Form re-displayed with errors ✅
- [ ] Submit valid form → Responders notified ✅

---

## 🔗 Related Files

- **Main Form**: `templates/emergency_app/create_alert.html`
- **Backend Views**: `emergency_app/views.py`
- **URL Routes**: `emergency_app/urls.py`
- **Full Guide**: `GPS_VALIDATION_GUIDE.md`
- **Feature Summary**: `GPS_FEATURES_SUMMARY.md`

---

## 💡 Pro Tips

1. **Use Your Real Location**: GPS is more accurate on mobile than desktop
2. **Check Browser Settings**: Allow location access for faster results
3. **Save Form Data**: Form preserves your input if validation fails
4. **Phone Format**: Include country code for international use
5. **Email Format**: Use full format with domain extension
6. **Distance Radius**: 5 km covers most urban areas effectively

---

## ⚙️ Server Setup

### Environment Configuration:
```python
# settings.py - No special config needed
# GPS works in development and production
# HTTPS required for GPS in production (browser security)
```

### Starting Server:
```bash
cd smart_emergency
python manage.py runserver localhost:8000
```

### Accessing Form:
```
http://localhost:8000/emergency-app/alert/create/
```

---

## 🚨 Emergency Response Flow

```
User Reports Emergency
    ↓
Enters Name, Phone, Email
    ↓
Captures GPS Location
    ↓
Sees Nearby Active Emergencies (within 5 km)
    ↓
Fills Emergency Details
    ↓
System Validates All Fields
    ↓
Alert Created in Database
    ↓
Notifications Sent to Responders
    ↓
Auto-Assignment to Nearby Responders
    ↓
Real-Time Responder Dashboard Updates
    ↓
Responders Navigate to Scene
```

---

## 🎓 Learning Resources

- **GeolocationAPI**: https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API
- **Haversine Formula**: https://en.wikipedia.org/wiki/Haversine_formula
- **Form Validation**: https://developer.mozilla.org/en-US/docs/Learn/Forms/Form_validation
- **Regular Expressions**: https://regex101.com/

---

**Last Updated**: February 4, 2026  
**Version**: 2.0  
**Status**: ✅ Production Ready

For detailed documentation, see: `GPS_VALIDATION_GUIDE.md`
