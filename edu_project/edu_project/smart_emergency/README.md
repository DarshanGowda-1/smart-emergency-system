# 🚨 Smart Emergency Management System

A comprehensive Django-based emergency management system for managing emergency alerts, responders, and incident tracking with a modern web interface.

## 📋 Overview

The Smart Emergency Management System is a full-stack web application that enables emergency service coordination through:
- Real-time emergency alert creation and management
- Responder assignment and tracking
- System statistics and analytics
- RESTful API endpoints for integration
- Responsive web interface

## ✨ Features

### Core Features
- **Emergency Alerts Management**
  - Create new emergency alerts with priority levels (Low, Medium, High, Critical)
  - Track alert status (Pending, Active, Resolved, Cancelled)
  - Location tracking with GPS coordinates
  - Contact information management
  - Alert resolution tracking

- **Responder Management**
  - Manage multiple responder types (Fire Department, Ambulance, Police, HazMat)
  - Track responder availability status
  - Contact information and location management
  - Assignment history

- **Alert Assignment**
  - Assign responders to emergency alerts
  - Track assignment status
  - Responder acknowledgment and response times
  - On-scene completion tracking

- **Dashboard & Analytics**
  - Real-time system status display
  - Alert statistics and breakdown by priority
  - Recent alerts overview
  - System health monitoring

### Technical Features
- RESTful API endpoints for all major operations
- Real-time data updates with auto-refresh
- Responsive design for mobile and desktop
- Database indexing for optimal performance
- Comprehensive admin interface
- Form validation and error handling

## 🛠️ Technology Stack

### Backend
- **Framework**: Django 6.0.1
- **Database**: SQLite3
- **Python**: 3.13.9

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with responsive design
- **JavaScript**: ES6+ for interactivity
- **No External Framework**: Lightweight, dependency-free frontend

### Additional Libraries
- Django ORM for database operations
- Django Forms for data validation
- Django Admin for content management

## 📁 Project Structure

```
smart_emergency/
├── manage.py                          # Django management script
├── db.sqlite3                         # SQLite database
├── create_sample_data.py             # Script to populate sample data
├── set_admin_password.py             # Script to set admin credentials
│
├── emergency_app/                    # Main application
│   ├── migrations/                   # Database migrations
│   │   ├── 0001_initial.py
│   │   └── 0002_alertassignment_responder_statistics_and_more.py
│   ├── models.py                     # Database models
│   ├── views.py                      # View functions and APIs
│   ├── urls.py                       # URL routing
│   ├── admin.py                      # Admin configuration
│   ├── apps.py                       # App configuration
│   │
│   ├── templates/emergency_app/      # HTML templates
│   │   ├── base.html                 # Base template
│   │   ├── dashboard.html            # Dashboard page
│   │   ├── alerts_list.html          # Alerts list view
│   │   ├── alert_detail.html         # Single alert detail
│   │   ├── create_alert.html         # Alert creation form
│   │   ├── responders_list.html      # Responders list
│   │   └── statistics.html           # Statistics page
│   │
│   └── static/emergency_app/         # Static files
│       ├── style.css                 # Main stylesheet
│       └── script.js                 # JavaScript functionality
│
├── smart_emergency/                  # Project settings
│   ├── settings.py                   # Django settings
│   ├── urls.py                       # Main URL configuration
│   └── wsgi.py                       # WSGI configuration
│
└── README.md                         # This file
```

## 🗄️ Database Schema

### EmergencyAlert Model
- `id`: Primary key
- `title`: Alert title (CharField, max 200)
- `description`: Detailed description (TextField)
- `priority`: Priority level (Low, Medium, High, Critical)
- `status`: Current status (Pending, Active, Resolved, Cancelled)
- `location`: Location/address (CharField, max 255)
- `latitude`: GPS latitude coordinate (FloatField, optional)
- `longitude`: GPS longitude coordinate (FloatField, optional)
- `phone_contact`: Caller phone number (CharField, optional)
- `email_contact`: Caller email (EmailField, optional)
- `created_at`: Creation timestamp (auto)
- `updated_at`: Last update timestamp (auto)
- `resolved_at`: Resolution timestamp (optional)
- `is_active`: Active flag (BooleanField)

### Responder Model
- `id`: Primary key
- `name`: Responder name (CharField, max 100)
- `responder_type`: Type (Fire, Ambulance, Police, HazMat)
- `phone`: Contact phone (CharField, max 20)
- `email`: Contact email (EmailField)
- `location`: Base location (CharField, max 255)
- `is_available`: Availability status (BooleanField)
- `created_at`: Creation timestamp (auto)
- `updated_at`: Last update timestamp (auto)

### AlertAssignment Model
- `id`: Primary key
- `alert`: Foreign key to EmergencyAlert
- `responder`: Foreign key to Responder
- `status`: Assignment status (Assigned, Acknowledged, En Route, On Scene, Completed)
- `assigned_at`: Assignment timestamp (auto)
- `acknowledged_at`: Acknowledgment timestamp (optional)
- `completed_at`: Completion timestamp (optional)
- `notes`: Assignment notes (TextField, optional)

### Statistics Model
- `id`: Primary key
- `date`: Date of statistics (auto)
- `total_alerts`: Total alerts count
- `active_alerts`: Currently active alerts
- `resolved_alerts`: Resolved alerts count
- `average_response_time`: Average response time in minutes

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- pip (Python package manager)
- Virtual environment support

### Installation

1. **Navigate to project directory**
```bash
cd smart_emergency
```

2. **Activate virtual environment** (if not already activated)
```bash
# On Windows
.\.venv\Scripts\activate

# On macOS/Linux
source .venv/bin/activate
```

3. **Install dependencies** (if needed)
```bash
pip install django
```

4. **Run migrations** (already done)
```bash
python manage.py migrate
```

5. **Create superuser** (already done - use admin/admin123)
```bash
python manage.py createsuperuser
```

6. **Populate sample data** (already done)
```bash
python manage.py create_sample_data
```

### Running the Application

1. **Start the development server**
```bash
python manage.py runserver
```

2. **Access the application**
- Main Dashboard: http://127.0.0.1:8000/
- Admin Panel: http://127.0.0.1:8000/admin/
- API Endpoints: http://127.0.0.1:8000/api/

## 📡 API Endpoints

### Alerts API
- `GET /api/alerts/` - Get all alerts
- `POST /api/alerts/` - Create new alert
- `GET /api/alert/<id>/` - Get single alert
- `PUT /api/alert/<id>/` - Update alert
- `DELETE /api/alert/<id>/` - Delete alert

### Responders API
- `GET /api/responders/` - Get all responders

### Assignment API
- `POST /api/alert/<alert_id>/assign/` - Assign responder to alert

### Statistics API
- `GET /api/statistics/` - Get system statistics

## 🎯 Pages & Views

### Dashboard (`/`)
- System status overview
- Alert statistics (Critical, Active, Pending, Resolved)
- Recent alerts table
- Quick action buttons

### Alerts List (`/alerts/`)
- All emergency alerts
- Filter by status and priority
- Search functionality
- Pagination support

### Alert Detail (`/alert/<id>/`)
- Detailed alert information
- Assigned responders
- Alert history
- Update options

### Create Alert (`/alert/create/`)
- Form to create new emergency alert
- Priority selection
- Location input with GPS coordinates
- Contact information

### Responders (`/responders/`)
- List of all responders
- Filter by type and availability
- Contact information display
- Availability status

### Statistics (`/statistics/`)
- System statistics overview
- Alert breakdown by priority
- Response metrics

## 🔐 Admin Panel

Access the admin panel at `/admin/` with credentials:
- **Username**: admin
- **Password**: admin123

### Admin Features
- Manage all alerts
- Manage responders
- Manage assignments
- View statistics
- User management
- Site configuration

## 💾 Sample Data

The system includes 6 pre-populated alerts:
1. **Building Fire in Downtown** (Critical, Active)
2. **Traffic Accident on Highway 101** (High, Active)
3. **Chemical Spill at Industrial Park** (Critical, Active)
4. **Medical Emergency - Heart Attack** (High, Pending)
5. **Suspicious Package Report** (High, Pending)
6. **Minor Traffic Incident** (Low, Resolved)

And 6 responders ready for assignment:
- Downtown Fire Station
- North Ambulance Unit
- Police Department Unit 1
- HazMat Response Team
- Airport Fire Department
- East District Ambulance

## 🎨 UI/UX Features

### Responsive Design
- Mobile-first approach
- Tablet and desktop optimization
- Touch-friendly interface

### Color Scheme
- **Critical**: Red (#e74c3c)
- **High**: Orange (#e67e22)
- **Medium**: Yellow (#f39c12)
- **Low**: Green (#2ecc71)
- **Primary**: Red (#e74c3c)
- **Secondary**: Blue (#3498db)

### Interactive Elements
- Hover effects on cards and buttons
- Smooth transitions and animations
- Real-time status updates
- Auto-refresh every 30 seconds

## 🧪 Testing

To test the application:

1. **View Dashboard**
   - Navigate to home page
   - Check alert statistics
   - Review recent alerts

2. **Create Alert**
   - Click "Create Alert"
   - Fill in all required fields
   - Submit and verify creation

3. **View Alerts**
   - Click "Alerts" in navigation
   - Use filters to search
   - Click on alert for details

4. **Admin Interface**
   - Go to `/admin/`
   - Login with admin/admin123
   - Manage all entities

5. **API Testing**
   - Visit `/api/alerts/` to see JSON response
   - Visit `/api/statistics/` for stats
   - Use tools like Postman for POST/PUT/DELETE

## 🚀 Deployment

For production deployment:

1. **Update settings.py**
```python
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com']
SECRET_KEY = 'your-secure-key'
```

2. **Collect static files**
```bash
python manage.py collectstatic
```

3. **Use production server** (Gunicorn, uWSGI, etc.)
```bash
pip install gunicorn
gunicorn smart_emergency.wsgi
```

4. **Set up database** (PostgreSQL recommended)
   - Update DATABASES in settings.py
   - Run migrations

5. **Configure web server** (Nginx, Apache)

## 📊 Future Enhancements

- Real-time notifications (WebSocket support)
- Mobile app (React Native/Flutter)
- Advanced map integration (Google Maps)
- Multi-language support
- File attachments for alerts
- SMS/Email notifications
- Performance analytics
- Machine learning for alert prediction
- Two-factor authentication
- Role-based access control

## 📝 License

This project is open source and available for educational and emergency management purposes.

## 👨‍💻 Development Team

Smart Emergency Management System v1.0
Built with Django and modern web technologies

## 📧 Support

For issues or feature requests, please contact the development team or open an issue in the project repository.

---

**Status**: ✅ Production Ready
**Last Updated**: February 4, 2026
**Version**: 1.0.0
