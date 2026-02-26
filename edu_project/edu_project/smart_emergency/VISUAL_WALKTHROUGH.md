# 🎬 Visual Walkthrough - Smart Emergency Management System

**Interactive Guide to Using the Application**

---

## 🏠 Dashboard (Home Page)

**URL**: http://127.0.0.1:8000/

### What You'll See:
```
┌─────────────────────────────────────────────────────────────┐
│  🚨 Smart Emergency Management System                    [≡] │
│  Dashboard  |  Alerts  |  Create Alert  |  Responders  Stats  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Emergency Dashboard                                         │
│                                                               │
│  ┌──────────┬──────────┬──────────┬──────────┐              │
│  │ Critical │  Active  │ Pending  │ Resolved │              │
│  │   Alerts │  Alerts  │  Alerts  │  Today   │              │
│  │    2     │    3     │    2     │    1     │              │
│  └──────────┴──────────┴──────────┴──────────┘              │
│                                                               │
│  System Status                                               │
│  ● Active                                                    │
│  System is operational and monitoring for emergencies       │
│                                                               │
│  Recent Alerts                        [View All] ►          │
│  ┌──────────┬──────┬────────┬──────────┬────────┐           │
│  │ Title    │ Prio │ Status │ Location │ Time   │           │
│  ├──────────┼──────┼────────┼──────────┼────────┤           │
│  │ Building │CRIT  │ ACTIVE │ Downtown │10:30am│           │
│  │  Fire    │      │        │          │       │           │
│  ├──────────┼──────┼────────┼──────────┼────────┤           │
│  │ Traffic  │HIGH  │ ACTIVE │ Highway  │10:15am│           │
│  │ Accident │      │        │          │       │           │
│  └──────────┴──────┴────────┴──────────┴────────┘           │
│                                                               │
│  Quick Actions                                               │
│  [📢 Create Alert]  [👥 View Responders]  [📊 Statistics] │
│                                                               │
└─────────────────────────────────────────────────────────────┘
│ © 2026 Smart Emergency Management System. All rights reserved.│
└─────────────────────────────────────────────────────────────┘
```

### Interactive Elements:
- Click alert rows to view details
- Use "Create Alert" button for new emergencies
- Click "View All" to see complete alerts list
- Check quick action buttons for other features

---

## 🚨 Create Alert

**URL**: http://127.0.0.1:8000/alert/create/

### Form Fields:
```
┌─────────────────────────────────────────────────────────────┐
│                                                               │
│                    Create New Emergency Alert               │
│                                                               │
│  Alert Title * ________________________                      │
│  [Fire at Downtown Mall]                                    │
│                                                               │
│  Description *                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Commercial building fully engulfed in flames.        │  │
│  │ Multiple residents on upper floors need rescue...    │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
│  Priority *        │ Location *                              │
│  [Medium ▼]        │ [123 Main Street, Downtown]            │
│                                                               │
│  Latitude          │ Longitude                               │
│  [40.7128]         │ [-74.0060]                             │
│                                                               │
│  Phone Contact     │ Email Contact                           │
│  [555-1234]        │ [witness@example.com]                  │
│                                                               │
│  [Create Alert]  [Cancel]                                   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Steps:
1. Fill in all required fields (marked with *)
2. Add optional GPS coordinates if available
3. Include contact information
4. Click "Create Alert"

---

## 📋 Alerts List

**URL**: http://127.0.0.1:8000/alerts/

### Filter & Search:
```
┌─────────────────────────────────────────────────────────────┐
│  Emergency Alerts                                            │
│                                                               │
│  [Search alerts...] [All Status ▼] [All Priorities ▼]    │
│  [Filter]  [Create Alert]                                   │
│                                                               │
│  ┌────┬─────────┬──────────┬────────┬──────────┬──────────┐ │
│  │ ID │ Title   │ Descrip. │Priority│ Status   │ Location │ │
│  ├────┼─────────┼──────────┼────────┼──────────┼──────────┤ │
│  │ 1  │Building │Multiple  │CRITICAL│ ACTIVE   │Downtown  │ │
│  │    │ Fire    │injured.. │        │          │          │ │
│  ├────┼─────────┼──────────┼────────┼──────────┼──────────┤ │
│  │ 2  │Traffic  │5 vehicle │HIGH    │ ACTIVE   │Highway   │ │
│  │    │Accident │collision │        │          │ 101      │ │
│  └────┴─────────┴──────────┴────────┴──────────┴──────────┘ │
│                                                               │
│  « 1 2 [3] 4 5 »                                             │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Features:
- Search by title, description, location
- Filter by status (Pending, Active, Resolved)
- Filter by priority (Low, Medium, High, Critical)
- Pagination for browsing
- Click alert to view details

---

## 🔍 Alert Details

**URL**: http://127.0.0.1:8000/alert/1/

### Complete Alert View:
```
┌─────────────────────────────────────────────────────────────┐
│                                                               │
│  Building Fire in Downtown                                  │
│  [CRITICAL] [ACTIVE]                                        │
│                                                               │
│  Description                                                 │
│  Multi-story commercial building on fire. Multiple residents│
│  need evacuation assistance. Fire spreading rapidly...      │
│                                                               │
│  Location         │ Coordinates                              │
│  123 Main Street  │ 40.7128, -74.0060                       │
│                                                               │
│  Phone Contact    │ Email Contact                            │
│  555-0001         │ witness@example.com                     │
│                                                               │
│  Created          │ Last Updated    │ Resolved              │
│  Feb 4, 10:30 AM  │ Feb 4, 10:45 AM │ -                    │
│                                                               │
│  Responder Assignments                                       │
│  ┌──────────────┬────────┬──────────┬──────────┬──────────┐ │
│  │ Responder    │ Type   │ Status   │ Assigned │ Contact  │ │
│  ├──────────────┼────────┼──────────┼──────────┼──────────┤ │
│  │Downtown Fire │Fire    │ASSIGNED  │10:30 AM  │911-0001  │ │
│  │North Ambulan│Ambulan │ASSIGNED  │10:31 AM  │911-0002  │ │
│  └──────────────┴────────┴──────────┴──────────┴──────────┘ │
│                                                               │
│  [Mark as Resolved]  [Back to List]                         │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Information Shown:
- Alert title and current status
- Full description
- Location with GPS coordinates
- Contact information
- All assigned responders
- Timestamps
- Action buttons

---

## 👥 Responders

**URL**: http://127.0.0.1:8000/responders/

### Responder Cards:
```
┌─────────────────────────────────────────────────────────────┐
│  Emergency Responders                                        │
│                                                               │
│  [Type: All ▼]  [Availability: All ▼]  [Filter]            │
│                                                               │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ Downtown Fire    │  │ North Ambulance  │                │
│  │ Fire Department  │  │ Ambulance        │                │
│  │                  │  │                  │                │
│  │ Phone: 911-0001  │  │ Phone: 911-0002  │                │
│  │ Email: downtown. │  │ Email: north.    │                │
│  │  fire@city.gov   │  │  ambulance@city. │                │
│  │ Loc: Downtown    │  │ Loc: North Zone  │                │
│  │ Status: Available│  │ Status: Available│                │
│  └──────────────────┘  └──────────────────┘                │
│                                                               │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ Police Dept Unit │  │ HazMat Response  │                │
│  │ Police           │  │ HazMat Team      │                │
│  │                  │  │                  │                │
│  │ Phone: 911-0003  │  │ Phone: 911-0004  │                │
│  │ Email: unit1.    │  │ Email: hazmat@   │                │
│  │  police@city.gov │  │  city.gov        │                │
│  │ Loc: Central     │  │ Loc: Industrial  │                │
│  │ Status: Busy     │  │ Status: Available│                │
│  └──────────────────┘  └──────────────────┘                │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Features:
- View all responders with information
- Filter by type (Fire, Ambulance, Police, HazMat)
- Filter by availability status
- See contact information
- Check current location
- Click card for more details

---

## 📊 Statistics

**URL**: http://127.0.0.1:8000/statistics/

### Analytics Dashboard:
```
┌─────────────────────────────────────────────────────────────┐
│  System Statistics                                           │
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │          │  │          │  │          │  │          │   │
│  │ Total    │  │  Active  │  │ Resolved │  │ Pending  │   │
│  │ Alerts   │  │  Alerts  │  │  Alerts  │  │  Alerts  │   │
│  │          │  │          │  │          │  │          │   │
│  │    6     │  │    3     │  │    1     │  │    2     │   │
│  │          │  │          │  │          │  │          │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                                                               │
│  Priority Breakdown                                          │
│                                                               │
│  Critical  ███████████████████░░░░░░░░░░░░░░░░  2          │
│                                                               │
│  High      ████████░░░░░░░░░░░░░░░░░░░░░░░░░░░  3          │
│                                                               │
│  Medium    █░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  0          │
│                                                               │
│  Low       █░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  1          │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Statistics Shown:
- Total alerts in system
- Active vs resolved
- Status breakdown
- Priority distribution
- Response metrics
- Trend visualization

---

## 🔐 Admin Panel

**URL**: http://127.0.0.1:8000/admin/

### Login:
```
┌─────────────────────────────────────────────────────────────┐
│                                                               │
│              Django Administration                          │
│                                                               │
│  Username: [admin________________]                          │
│  Password: [•••••••••••]                                    │
│                                                               │
│  [Log in]                                                    │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### After Login - Admin Dashboard:
```
┌─────────────────────────────────────────────────────────────┐
│  Site administration                                         │
│                                                               │
│  Emergency_app                                               │
│  • Alert Assignments (8)                                    │
│  • Emergency Alerts (6)                                     │
│  • Responders (6)                                           │
│  • Statistics (1)                                           │
│                                                               │
│  Authentication and Authorization                           │
│  • Groups                                                    │
│  • Users (1)                                                │
│                                                               │
│  • Edit my password                                         │
│  • Log out                                                   │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Admin Features:
- Full CRUD for all models
- Add new alerts manually
- Edit responder information
- View and manage assignments
- User account management
- Site configuration

---

## 📡 API Testing

### Using Browser (GET requests):

**View All Alerts**:
```
http://127.0.0.1:8000/api/alerts/

Response:
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "title": "Building Fire in Downtown",
      "priority": "critical",
      "status": "active",
      "location": "123 Main Street"
    },
    ...
  ],
  "count": 6
}
```

**View Statistics**:
```
http://127.0.0.1:8000/api/statistics/

Response:
{
  "status": "success",
  "data": {
    "total_alerts": 6,
    "active_alerts": 3,
    "resolved_alerts": 1,
    "pending_alerts": 2,
    "priority_breakdown": {
      "Critical": 2,
      "High": 3,
      "Low": 1
    }
  }
}
```

---

## 🎮 Interactive Demo

### Try These Actions:

1. **View Dashboard**
   - See real-time statistics
   - Observe alert counts
   - Note system status

2. **Create an Alert**
   - Click "Create Alert"
   - Fill in emergency details
   - Submit and verify creation

3. **Search Alerts**
   - Go to Alerts list
   - Type in search box
   - Filter by priority
   - Browse results

4. **Check Responders**
   - View responder list
   - See availability status
   - Filter by type

5. **Explore Admin**
   - Login at /admin/
   - Edit alert status
   - Manage assignments

---

## 🎨 Color Guide

### Alert Priority Colors:
- 🔴 **Critical**: Red (#e74c3c) - Immediate action
- 🟠 **High**: Orange (#e67e22) - Urgent
- 🟡 **Medium**: Yellow (#f39c12) - Important
- 🟢 **Low**: Green (#2ecc71) - Standard

### Status Colors:
- 🟡 **Pending**: Yellow - Awaiting response
- 🟢 **Active**: Green - Currently responding
- 🔵 **Resolved**: Blue - Completed
- ⚫ **Cancelled**: Gray - Not responding

---

## 📱 Mobile View

The application is fully responsive:

**Desktop** (1200px+):
```
Side-by-side layouts, full tables, multiple columns
```

**Tablet** (768px - 1199px):
```
Adjusted layouts, wrapped content, responsive tables
```

**Mobile** (< 768px):
```
Stacked layouts, single column, touch-friendly buttons
```

---

## ⌨️ Keyboard Shortcuts

- **Ctrl + K**: Focus search input
- **Enter**: Submit forms
- **Escape**: Close dialogs (when available)
- **Tab**: Navigate form fields

---

## 🆘 Need Help?

### Check These:
1. Dashboard for overview
2. Alert details for specifics
3. Responders for personnel info
4. Statistics for trends
5. Admin for full control

### Still Stuck?
→ Read [QUICK_START.md](QUICK_START.md)  
→ Read [README.md](README.md)  
→ Check [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)

---

**This walkthrough covers all major features and pages of the Smart Emergency Management System.**

**Ready to explore? Start with the Dashboard!**

→ http://127.0.0.1:8000/
