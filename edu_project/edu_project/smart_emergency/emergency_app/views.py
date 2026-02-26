"""
Enhanced views for real-world emergency management with responder portals.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods, require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Q, Count
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.contrib import messages
import json
from .models import (
    EmergencyAlert, ResponderProfile, AlertAssignment, Statistics,
    UserProfile, Notification, ResponderLocation
)
from .services import (
    NotificationService, LocationService, AssignmentService,
    StatisticsService, APIIntegrationService
)
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import re
from math import radians, cos, sin, asin, sqrt
from django.conf import settings


# ============= VALIDATION FUNCTIONS =============

def validate_phone_number(phone):
    """Validate phone number format (international format support)."""
    pattern = r'^[\+]?[\d\-\s\(\)]{10,}$'
    return re.match(pattern, phone) is not None

def validate_email(email):
    """Validate email format."""
    pattern = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
    return re.match(pattern, email) is not None

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two GPS coordinates in kilometers (Haversine formula)."""
    try:
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        km = 6371 * c
        return km
    except:
        return None

# ============= PUBLIC VIEWS =============

def dashboard(request):
    """Main emergency dashboard - redirect to login if not authenticated."""
    # Redirect to login if user is not logged in
    if not request.session.get('user_logged_in'):
        return redirect('emergency_app:login')
    
    alerts = EmergencyAlert.objects.filter(is_active=True).order_by('-created_at')
    
    # Get user info from session
    form_data = {
        'reporter_name': request.session.get('user_name', ''),
        'email_contact': request.session.get('user_email', ''),
        'phone_contact': request.session.get('user_phone', ''),
    }
    
    context = {
        'title': 'Emergency Dashboard',
        'active_alerts': alerts.filter(status='active').count(),
        'pending_alerts': alerts.filter(status='pending').count(),
        'resolved_alerts': alerts.filter(status='resolved').count(),
        'critical_alerts': alerts.filter(priority='critical', status__in=['pending', 'active']).count(),
        'total_alerts': alerts.count(),
        'recent_alerts': alerts[:5],
        'status': 'Active' if alerts.filter(status='active').exists() else 'Operational',
        'user_logged_in': request.session.get('user_logged_in', False),
        'form_data': form_data,
    }
    return render(request, 'emergency_app/dashboard.html', context)


def alerts_list(request):
    """List all alerts with filtering."""
    alerts = EmergencyAlert.objects.filter(is_active=True)
    
    # Filtering
    status = request.GET.get('status')
    if status:
        alerts = alerts.filter(status=status)
    
    priority = request.GET.get('priority')
    if priority:
        alerts = alerts.filter(priority=priority)
    
    alert_type = request.GET.get('type')
    if alert_type:
        alerts = alerts.filter(alert_type=alert_type)
    
    # Search
    search = request.GET.get('search')
    if search:
        alerts = alerts.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(location__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(alerts.order_by('-created_at'), 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'alerts': page_obj.object_list,
        'search_query': search or '',
        'selected_status': status or '',
        'selected_priority': priority or '',
        'alert_types': EmergencyAlert.ALERT_TYPES,
    }
    return render(request, 'emergency_app/alerts_list.html', context)


def alert_detail(request, alert_id):
    """View alert details with assignments."""
    alert = get_object_or_404(EmergencyAlert, id=alert_id)
    assignments = alert.assignments.all().select_related('responder__user')
    
    context = {
        'alert': alert,
        'assignments': assignments,
        'color_code': alert.get_color_code(),
    }
    return render(request, 'emergency_app/alert_detail.html', context)


def login_user(request):
    """Handle user login and store information in session."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '').strip()
        
        # Validation
        errors = {}
        if not name:
            errors['name'] = 'Name is required'
        if not email:
            errors['email'] = 'Email is required'
        elif not validate_email(email):
            errors['email'] = 'Please enter a valid email address'
        if phone and not validate_phone_number(phone):
            errors['phone'] = 'Invalid phone number format'
        if not password:
            errors['password'] = 'Password is required'
        
        if errors:
            context = {
                'errors': errors,
                'form_data': {
                    'name': name,
                    'email': email,
                    'phone': phone,
                }
            }
            return render(request, 'emergency_app/login.html', context)
        
        # Store user information in session
        request.session['user_name'] = name
        request.session['user_email'] = email
        request.session['user_phone'] = phone
        request.session['user_logged_in'] = True
        
        messages.success(request, f'Welcome, {name}! Your information has been saved.')
        return redirect('emergency_app:dashboard')
    
    # Check if user is already logged in
    if request.session.get('user_logged_in'):
        return redirect('emergency_app:dashboard')
    
    context = {
        'errors': {},
        'form_data': {}
    }
    return render(request, 'emergency_app/login.html', context)


def logout_user(request):
    """Logout user and clear session."""
    request.session.flush()
    messages.success(request, 'You have been logged out.')
    return redirect('emergency_app:login')


def responder_login(request):
    """Handle responder login with badge number and email credentials."""
    if request.method == 'POST':
        # If the user is trying to set a new password for their badge
        if request.POST.get('set_password'):
            badge_number = request.POST.get('badge_number', '').strip()
            new_password = request.POST.get('new_password', '').strip()
            if not badge_number or not new_password:
                messages.error(request, 'Badge number and new password are required to set a password.')
                return redirect('emergency_app:responders_list')

            try:
                responder = ResponderProfile.objects.get(badge_number=badge_number)
                responder.set_alternate_password(new_password)
                messages.success(request, 'Password set successfully. You can now log in using your badge and password.')
                return redirect('emergency_app:responders_list')
            except ResponderProfile.DoesNotExist:
                messages.error(request, 'Badge number not found. Cannot set password.')
                return redirect('emergency_app:responders_list')

        # Normal login flow
        badge_number = request.POST.get('badge_number', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        responder_type = request.POST.get('responder_type', '').strip()
        
        # Validation (no email restrictions; responders can set their own password)
        errors = {}
        if not badge_number:
            errors['badge_number'] = 'Badge number is required'
        if not password:
            errors['password'] = 'Password is required'
        
        if errors:
            for k, v in errors.items():
                messages.error(request, v)
            return redirect('emergency_app:responders_list')
        
        # Authenticate primarily by badge number; email is optional unless restricted
        try:
            responder = ResponderProfile.objects.get(badge_number=badge_number)
            user = responder.user

            # If a responder_type was supplied, ensure it matches the profile
            if responder_type and responder.responder_type != responder_type:
                errors['responder_type'] = 'Responder type does not match'

            # Do not require email matching; allow responder-specific passwords and Django user passwords

            # Check password
            if not errors:
                password_ok = False

                # Primary: Django user password
                try:
                    if user.check_password(password):
                        password_ok = True
                except Exception:
                    password_ok = False

                # Secondary: responder-specific alternate password field (set by responder)
                if not password_ok:
                    try:
                        if hasattr(responder, 'check_alternate_password') and responder.check_alternate_password(password):
                            password_ok = True
                    except Exception:
                        pass

                # Note: we intentionally do not enforce email/domain maps here so responders
                # can set and use their own alternate password without organizational restrictions.

                if password_ok:
                    # Login successful
                    request.session['responder_id'] = responder.id
                    request.session['responder_name'] = user.get_full_name()
                    request.session['responder_type'] = responder_type
                    # store the provided email if present, otherwise the registered email
                    request.session['responder_email'] = email or (user.email or '')
                    request.session['badge_number'] = badge_number
                    request.session['responder_logged_in'] = True
                    messages.success(request, f'Welcome {user.get_full_name()}!')
                    return redirect('emergency_app:responder_dashboard')
                else:
                    errors['password'] = 'Invalid password'
        except ResponderProfile.DoesNotExist:
            errors['badge_number'] = 'Badge number not found'
        
        if errors:
            for k, v in errors.items():
                messages.error(request, v)
            messages.error(request, 'Login failed. Please check your credentials.')
            return redirect('emergency_app:responders_list')
    
    # Redirect GET requests to the responders page (login is embedded there)
    if request.session.get('responder_logged_in'):
        return redirect('emergency_app:responder_dashboard')
    return redirect('emergency_app:responders_list')


def send_alert_notifications(alert):
    """Send notifications to responders based on alert type/domain."""
    # Map alert types to responder types
    alert_type_to_responder = {
        'medical': 'ambulance',
        'fire': 'fire',
        'police': 'police',
        'accident': 'rescue',
        'hazmat': 'hazmat',
    }
    
    responder_type = alert_type_to_responder.get(alert.alert_type, None)
    
    if responder_type:
        # Get all responders of this type who are available
        responders = ResponderProfile.objects.filter(
            responder_type=responder_type,
            is_available=True
        )
        
        # Send notifications to each responder
        for responder in responders:
            Notification.objects.create(
                responder=responder,
                alert=alert,
                message=f'New {alert.get_alert_type_display()} alert: {alert.title}',
                notification_type='new_alert',
                is_read=False
            )
    
    return True


def responder_logout(request):
    """Logout responder and clear session."""
    request.session.flush()
    messages.success(request, 'You have been logged out.')
    return redirect('emergency_app:responder_login')


def create_alert(request):
    """Create new emergency alert with validation. Pre-fill form with logged-in user info."""
    if request.method == 'POST':
        data = request.POST
        
        # Validate required fields
        errors = {}
        
        # Validate reporter name
        reporter_name = data.get('reporter_name', '').strip()
        if not reporter_name:
            errors['reporter_name'] = 'Reporter name is required'
        elif len(reporter_name) < 2:
            errors['reporter_name'] = 'Name must be at least 2 characters'
        
        # Validate phone number
        phone_contact = data.get('phone_contact', '').strip()
        if not phone_contact:
            # Use a placeholder if phone is not provided
            phone_contact = 'Not provided'
        elif not validate_phone_number(phone_contact):
            errors['phone_contact'] = 'Invalid phone number format'
        
        # Validate email
        email_contact = data.get('email_contact', '').strip()
        if not email_contact:
            errors['email_contact'] = 'Email address is required'
        elif not validate_email(email_contact):
            errors['email_contact'] = 'Invalid email address'
        
        # Validate location (latitude/longitude)
        try:
            latitude = float(data.get('latitude', 0))
            longitude = float(data.get('longitude', 0))
            if latitude == 0 and longitude == 0:
                errors['location'] = 'GPS location is required - click "Get My Location"'
        except (ValueError, TypeError):
            errors['location'] = 'Invalid GPS coordinates'
        
        # If there are validation errors, re-display form
        if errors:
            context = {
                'alert_types': EmergencyAlert.ALERT_TYPES,
                'priorities': EmergencyAlert.PRIORITY_CHOICES,
                'errors': errors,
                'form_data': data,
                'user_logged_in': request.session.get('user_logged_in', False),
            }
            messages.error(request, 'Please correct the highlighted errors')
            return render(request, 'emergency_app/create_alert.html', context)
        
        # Create alert
        alert = EmergencyAlert.objects.create(
            title=data.get('title'),
            description=data.get('description'),
            location=data.get('location'),
            latitude=latitude,
            longitude=longitude,
            alert_type=data.get('alert_type', 'other'),
            priority=data.get('priority', 'medium'),
            phone_contact=phone_contact,
            email_contact=email_contact,
            reported_by=request.user if request.user.is_authenticated else None,
            # Mark new alerts as active so they persist until responders respond
            status='active'
        )
        
        # Send notifications to responders
        NotificationService.notify_responders_of_alert(alert)
        
        # Auto-assign responders
        AssignmentService.auto_assign_responders(alert)
        # Update statistics after creating alert
        try:
            StatisticsService.update_daily_statistics()
        except Exception:
            # Don't break alert creation on stats failure
            pass

        # Broadcast new alert to WebSocket listeners (dashboard, alert page, responders)
        try:
            channel_layer = get_channel_layer()
            payload = {
                'id': alert.id,
                'title': alert.title,
                'priority': alert.priority,
                'status': alert.status,
                'location': alert.location,
                'alert_type': alert.alert_type,
                'description': alert.description,
                'latitude': alert.latitude,
                'longitude': alert.longitude,
                'phone_contact': alert.phone_contact,
                'email_contact': alert.email_contact,
                'created_at': alert.created_at.isoformat() if alert.created_at else None,
            }
            async_to_sync(channel_layer.group_send)('alerts', {
                'type': 'alert.message',
                'alert': {'type': 'created', 'alert': payload}
            })

            # Also send to the specific alert detail group
            async_to_sync(channel_layer.group_send)(f'alert_{alert.id}', {
                'type': 'alert.message',
                'alert': {'type': 'created', 'alert': payload}
            })
        except Exception as e:
            print('WebSocket broadcast error (create_alert):', str(e))
        
        messages.success(request, f'Alert "{alert.title}" created successfully! Responders are being notified.')
        return redirect('emergency_app:dashboard')
    
    # Pre-fill form with user information from login session
    form_data = {
        'reporter_name': request.session.get('user_name', ''),
        'email_contact': request.session.get('user_email', ''),
        'phone_contact': request.session.get('user_phone', ''),
    }
    
    context = {
        'alert_types': EmergencyAlert.ALERT_TYPES,
        'priorities': EmergencyAlert.PRIORITY_CHOICES,
        'form_data': form_data,
        'user_logged_in': request.session.get('user_logged_in', False),
    }
    return render(request, 'emergency_app/create_alert.html', context)


def responders_list(request):
    """List all responders with status."""
    responders = ResponderProfile.objects.all()
    
    # Filter by type
    responder_type = request.GET.get('type')
    if responder_type:
        responders = responders.filter(responder_type=responder_type)
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        responders = responders.filter(status=status)
    
    context = {
        'responders': responders,
        'responder_types': ResponderProfile.RESPONDER_TYPES,
        'statuses': ResponderProfile.STATUS_CHOICES,
        'selected_type': responder_type or '',
        'selected_status': status or '',
        # show default password in dev when enabled
        'show_default_password': getattr(settings, 'SHOW_DEFAULT_RESPONDER_PASSWORD', False),
        'default_responder_password': getattr(settings, 'DEFAULT_RESPONDER_PASSWORD', ''),
    }
    return render(request, 'emergency_app/responders_list.html', context)


def create_responder(request):
    """Create a new responder."""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip() or getattr(settings, 'DEFAULT_RESPONDER_PASSWORD', 'password123')
        responder_type = request.POST.get('responder_type', '').strip()
        badge_number = request.POST.get('badge_number', '').strip()
        phone = request.POST.get('phone', '').strip()
        station = request.POST.get('station', '').strip()

        # Basic validation
        create_errors = []
        if not username:
            create_errors.append('Username is required')
        if not badge_number:
            create_errors.append('Badge number is required')
        if not responder_type:
            create_errors.append('Responder type is required')

        if create_errors:
            for e in create_errors:
                messages.error(request, e)
            context = {
                'responder_types': ResponderProfile.RESPONDER_TYPES,
                'form_data': request.POST,
            }
            return render(request, 'emergency_app/create_responder.html', context)

        # Create or update User
        user, created_user = User.objects.get_or_create(username=username, defaults={
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
        })
        if created_user:
            user.set_password(password)
            user.save()
            messages.success(request, f'User {username} created')
        else:
            # Update basic fields if changed
            updated = False
            if first_name and user.first_name != first_name:
                user.first_name = first_name; updated = True
            if last_name and user.last_name != last_name:
                user.last_name = last_name; updated = True
            if email and user.email != email:
                user.email = email; updated = True
            if updated:
                user.save()
                messages.info(request, f'User {username} updated')

        # Check if badge_number is already in use by another responder
        existing_responder = ResponderProfile.objects.filter(badge_number=badge_number).exclude(user=user).first()
        if existing_responder:
            messages.error(request, f'Badge number {badge_number} is already in use by {existing_responder.user.get_full_name()}')
            context = {
                'responder_types': ResponderProfile.RESPONDER_TYPES,
                'form_data': request.POST,
            }
            return render(request, 'emergency_app/create_responder.html', context)

        # Create or update ResponderProfile
        responder, created_resp = ResponderProfile.objects.get_or_create(
            user=user,
            defaults={
                'responder_type': responder_type,
                'badge_number': badge_number,
                'phone': phone,
                'station': station,
                'status': 'available',
                'is_available': True,
            }
        )
        if created_resp:
            messages.success(request, f'Responder {badge_number} created successfully')
        else:
            # update profile fields
            updated = False
            if responder.responder_type != responder_type:
                responder.responder_type = responder_type; updated = True
            if responder.badge_number != badge_number:
                responder.badge_number = badge_number; updated = True
            if phone and responder.phone != phone:
                responder.phone = phone; updated = True
            if station and responder.station != station:
                responder.station = station; updated = True
            if updated:
                responder.save()
                messages.info(request, f'Responder {badge_number} updated')

        return redirect('emergency_app:responders_list')

    context = {
        'responder_types': ResponderProfile.RESPONDER_TYPES,
    }
    return render(request, 'emergency_app/create_responder.html', context)


def statistics(request):
    """View system statistics."""
    stats = Statistics.objects.last()
    alerts_by_priority = EmergencyAlert.objects.values('priority').annotate(count=Count('id'))
    
    context = {
        'statistics': stats,
        'priority_breakdown': list(alerts_by_priority),
        'total_alerts': EmergencyAlert.objects.count(),
    }
    return render(request, 'emergency_app/statistics.html', context)


# ============= RESPONDER PORTAL VIEWS =============

def responder_dashboard(request):
    """Responder's personal dashboard."""
    # Check if responder is logged in via session
    if not request.session.get('responder_logged_in'):
        messages.error(request, 'Please login as a responder first.')
        return redirect('emergency_app:responder_login')
    
    responder_id = request.session.get('responder_id')
    if not responder_id:
        return redirect('emergency_app:responder_login')
    
    try:
        responder = ResponderProfile.objects.get(id=responder_id)
    except ResponderProfile.DoesNotExist:
        messages.error(request, 'Responder profile not found.')
        return redirect('emergency_app:responder_login')
    
    # Get assigned alerts
    assigned = AlertAssignment.objects.filter(responder=responder)
    pending_assignments = assigned.filter(status__in=['assigned', 'acknowledged'])
    completed_assignments = assigned.filter(status='completed')
    
    context = {
        'responder': responder,
        'pending_assignments': pending_assignments,
        'completed_assignments': completed_assignments[:5],
        'assignment_count': pending_assignments.count(),
        'completion_rate': f"{(completed_assignments.count() / (assigned.count() or 1) * 100):.1f}%",
    }
    return render(request, 'emergency_app/responder_dashboard.html', context)


@login_required
def responder_assignments(request):
    """View all assignments for responder."""
    try:
        responder = request.user.responder_profile
    except ResponderProfile.DoesNotExist:
        return HttpResponse('Responder profile not found', status=404)
    
    assignments = AlertAssignment.objects.filter(responder=responder).select_related('alert')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        assignments = assignments.filter(status=status)
    
    paginator = Paginator(assignments.order_by('-assigned_at'), 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'assignments': page_obj.object_list,
        'responder': responder,
    }
    return render(request, 'emergency_app/responder_assignments.html', context)


@login_required
def responder_assignment_detail(request, assignment_id):
    """View assignment details."""
    try:
        responder = request.user.responder_profile
        assignment = AlertAssignment.objects.get(id=assignment_id, responder=responder)
    except (ResponderProfile.DoesNotExist, AlertAssignment.DoesNotExist):
        return HttpResponse('Assignment not found', status=404)
    
    context = {
        'assignment': assignment,
        'alert': assignment.alert,
        'responder': responder,
    }
    return render(request, 'emergency_app/responder_assignment_detail.html', context)


@login_required
def responder_notifications(request):
    """View responder notifications."""
    notifications = request.user.notifications.all().order_by('-sent_at')
    
    # Mark as read
    unread = notifications.filter(is_read=False)
    unread.update(is_read=True, read_at=timezone.now())
    
    paginator = Paginator(notifications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'notifications': page_obj.object_list,
    }
    return render(request, 'emergency_app/responder_notifications.html', context)


# ============= API ENDPOINTS =============

@require_http_methods(["GET", "POST"])
def api_alerts(request):
    """API: Get or create alerts."""
    if request.method == 'GET':
        qs = EmergencyAlert.objects.filter(is_active=True).order_by('-created_at')[:100]
        out = []
        for a in qs:
            out.append({
                'id': a.id,
                'title': a.title,
                'priority': a.priority,
                'status': a.status,
                'location': a.location,
                'alert_type': a.alert_type,
                'latitude': a.latitude,
                'longitude': a.longitude,
                'phone_contact': a.phone_contact,
                'email_contact': a.email_contact,
                'created_at': a.created_at.isoformat() if a.created_at else None,
                'description': a.description,
            })
        return JsonResponse(out, safe=False)
    
    elif request.method == 'POST':
        try:
            data = json.loads(request.body)
            alert = EmergencyAlert.objects.create(
                title=data['title'],
                description=data.get('description', ''),
                location=data.get('location', ''),
                alert_type=data.get('alert_type', 'other'),
                priority=data.get('priority', 'medium'),
            )
            NotificationService.notify_responders_of_alert(alert)
            AssignmentService.auto_assign_responders(alert)
            # Broadcast new alert to websocket listeners (so API-created alerts also update clients)
            try:
                channel_layer = get_channel_layer()
                payload = {
                    'id': alert.id,
                    'title': alert.title,
                    'priority': alert.priority,
                    'status': alert.status,
                    'location': alert.location,
                    'alert_type': alert.alert_type,
                    'description': alert.description,
                    'latitude': alert.latitude,
                    'longitude': alert.longitude,
                    'phone_contact': getattr(alert, 'phone_contact', None),
                    'email_contact': getattr(alert, 'email_contact', None),
                    'created_at': alert.created_at.isoformat() if alert.created_at else None,
                }
                async_to_sync(channel_layer.group_send)('alerts', {
                    'type': 'alert.message',
                    'alert': {'type': 'created', 'alert': payload}
                })
                async_to_sync(channel_layer.group_send)(f'alert_{alert.id}', {
                    'type': 'alert.message',
                    'alert': {'type': 'created', 'alert': payload}
                })
            except Exception as e:
                print('WebSocket broadcast error (api_alerts POST):', str(e))
            return JsonResponse({
                'id': alert.id,
                'message': 'Alert created successfully',
                'status': 'success'
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET", "PUT", "DELETE"])
def api_alert_detail(request, alert_id):
    """API: Get, update, or delete specific alert."""
    alert = get_object_or_404(EmergencyAlert, id=alert_id)
    
    if request.method == 'GET':
        # Include basic alert info plus current assignments for frontend polling
        assignments_qs = AlertAssignment.objects.filter(alert=alert).select_related('responder')
        assignments = []
        for a in assignments_qs:
            responder = a.responder
            assignments.append({
                'id': a.id,
                'responder_name': getattr(responder, 'name', None) or (responder.user.get_full_name() if hasattr(responder, 'user') else None),
                'responder_type': responder.get_responder_type_display() if hasattr(responder, 'get_responder_type_display') else None,
                'status': a.status,
                'assigned_at': a.assigned_at.isoformat() if a.assigned_at else None,
                'phone': getattr(responder, 'phone', None),
            })

        return JsonResponse({
            'id': alert.id,
            'title': alert.title,
            'description': alert.description,
            'status': alert.status,
            'priority': alert.priority,
            'location': alert.location,
            'alert_type': alert.alert_type,
            'latitude': alert.latitude,
            'longitude': alert.longitude,
            'phone_contact': alert.phone_contact,
            'email_contact': alert.email_contact,
            'created_at': alert.created_at.isoformat(),
            'updated_at': alert.updated_at.isoformat() if getattr(alert, 'updated_at', None) else None,
            'assignments': assignments,
        })
    
    elif request.method == 'PUT':
        try:
            data = json.loads(request.body)
            alert.status = data.get('status', alert.status)
            alert.priority = data.get('priority', alert.priority)
            alert.save()
            # Update statistics after alert update
            try:
                StatisticsService.update_daily_statistics()
            except Exception:
                pass
            return JsonResponse({'message': 'Alert updated', 'status': 'success'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    elif request.method == 'DELETE':
        alert.delete()
        return JsonResponse({'message': 'Alert deleted', 'status': 'success'})


@require_http_methods(["GET"])
def api_statistics(request):
    """API: Get system statistics."""
    try:
        # Compute up-to-date statistics from current DB state
        total_alerts = EmergencyAlert.objects.count()
        active_alerts = EmergencyAlert.objects.filter(status='active').count()
        resolved_alerts = EmergencyAlert.objects.filter(status='resolved').count()
        pending_alerts = EmergencyAlert.objects.filter(status='pending').count()

        # Priority breakdown
        priority_qs = EmergencyAlert.objects.values('priority').annotate(count=Count('id'))
        priority_breakdown = list(priority_qs)

        # Average response time from latest statistics record as fallback
        stats = Statistics.objects.last()
        average_response_time = stats.average_response_time if stats else 0

        return JsonResponse({
            'total_alerts': total_alerts,
            'active_alerts': active_alerts,
            'resolved_alerts': resolved_alerts,
            'pending_alerts': pending_alerts,
            'average_response_time': average_response_time,
            'priority_breakdown': priority_breakdown,
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def api_update_assignment_status(request, assignment_id):
    """API: Update assignment status."""
    try:
        responder = request.user.responder_profile
        assignment = AlertAssignment.objects.get(id=assignment_id, responder=responder)
        
        data = json.loads(request.body)
        new_status = data.get('status')
        
        AssignmentService.update_assignment_status(assignment_id, new_status)
        
        return JsonResponse({
            'message': f'Assignment status updated to {new_status}',
            'status': 'success'
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
@require_POST
def api_update_responder_location(request):
    """API: Update responder GPS location."""
    try:
        responder = request.user.responder_profile
        data = json.loads(request.body)
        
        latitude = float(data.get('latitude'))
        longitude = float(data.get('longitude'))
        
        LocationService.update_responder_location(responder, latitude, longitude)
        
        return JsonResponse({
            'message': 'Location updated',
            'status': 'success',
            'location': {
                'latitude': latitude,
                'longitude': longitude,
                'timestamp': timezone.now().isoformat()
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_POST
def api_notify_responders(request, alert_id):
    """API: Manually trigger responder notifications."""
    try:
        alert = get_object_or_404(EmergencyAlert, id=alert_id)
        NotificationService.notify_responders_of_alert(alert)
        return JsonResponse({
            'message': 'Notifications sent to responders',
            'status': 'success'
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_POST
def api_auto_assign(request, alert_id):
    """API: Auto-assign responders to alert."""
    try:
        alert = get_object_or_404(EmergencyAlert, id=alert_id)
        AssignmentService.auto_assign_responders(alert)
        assignments = AlertAssignment.objects.filter(alert=alert).count()
        return JsonResponse({
            'message': f'{assignments} responders assigned',
            'status': 'success',
            'assignments_count': assignments
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def api_responders(request):
    """API: Get available responders."""
    responder_type = request.GET.get('type')
    status = request.GET.get('status')
    # Optional comma-separated responder IDs to hide email for (e.g. ?hide_ids=3,5)
    hide_ids_param = request.GET.get('hide_ids')
    hide_ids = set()
    if hide_ids_param:
        try:
            hide_ids = set(int(x) for x in hide_ids_param.split(',') if x.strip())
        except ValueError:
            hide_ids = set()

    responders = ResponderProfile.objects.all()
    
    if responder_type:
        responders = responders.filter(responder_type=responder_type)
    if status:
        responders = responders.filter(status=status)
    
    data = []
    for r in responders:
        data.append({
            'id': r.id,
            'name': r.user.get_full_name(),
            'username': r.user.username,
            'badge_number': r.badge_number,
            'email': None if r.id in hide_ids else (r.user.email or ''),
            'type': r.get_responder_type_display(),
            'status': r.status,
            'is_available': r.is_available,
            'location': {
                'latitude': r.latitude,
                'longitude': r.longitude,
            } if r.latitude and r.longitude else None,
        })
    
    return JsonResponse(data, safe=False)


@require_http_methods(["GET"])
def api_nearby_alerts(request):
    """API: Find alerts near user's GPS location."""
    try:
        user_lat = float(request.GET.get('latitude'))
        user_lon = float(request.GET.get('longitude'))
        radius_km = float(request.GET.get('radius', 5))  # Default 5km radius
        
        alerts = EmergencyAlert.objects.filter(
            is_active=True,
            status__in=['pending', 'active']
        )
        
        nearby_alerts = []
        for alert in alerts:
            if alert.latitude and alert.longitude:
                distance = calculate_distance(
                    user_lat, user_lon,
                    alert.latitude, alert.longitude
                )
                if distance and distance <= radius_km:
                    nearby_alerts.append({
                        'id': alert.id,
                        'title': alert.title,
                        'description': alert.description[:100],
                        'alert_type': alert.get_alert_type_display(),
                        'priority': alert.priority,
                        'status': alert.status,
                        'location': alert.location,
                        'latitude': alert.latitude,
                        'longitude': alert.longitude,
                        'distance_km': round(distance, 2),
                        'created_at': alert.created_at.isoformat(),
                        'phone_contact': alert.phone_contact,
                        'reporter': alert.reported_by.get_full_name() if alert.reported_by else 'Anonymous',
                    })
        
        # Sort by distance
        nearby_alerts.sort(key=lambda x: x['distance_km'])
        
        return JsonResponse({
            'status': 'success',
            'count': len(nearby_alerts),
            'radius_km': radius_km,
            'alerts': nearby_alerts
        })
    except (ValueError, TypeError) as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@login_required
@require_http_methods(["GET"])
def api_responder_assignments(request):
    """API: Get responder's assignments."""
    try:
        responder = request.user.responder_profile
        assignments = AlertAssignment.objects.filter(responder=responder).values(
            'id', 'alert__title', 'status', 'assigned_at', 'eta_minutes'
        )
        return JsonResponse(list(assignments), safe=False)
    except ResponderProfile.DoesNotExist:
        return JsonResponse({'error': 'Responder profile not found'}, status=404)


@login_required
@require_http_methods(["GET"])
def api_responder_notifications(request):
    """API: Get responder's notifications."""
    notifications = request.user.notifications.values(
        'id', 'subject', 'message', 'sent_at', 'is_read', 'notification_type'
    ).order_by('-sent_at')[:20]
    return JsonResponse(list(notifications), safe=False)



def statistics(request):
    """View system statistics."""
    stats = Statistics.objects.last()
    alerts_by_priority = EmergencyAlert.objects.values('priority').annotate(count=Count('id'))
    
    context = {
        'statistics': stats,
        'priority_breakdown': list(alerts_by_priority),
        'total_alerts': EmergencyAlert.objects.count(),
    }
    return render(request, 'emergency_app/statistics.html', context)


# ============= API ENDPOINTS (OLD - TO BE REPLACED) =============
# These are legacy endpoints that have been superseded by the new API endpoints above

