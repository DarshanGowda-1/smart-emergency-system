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
import logging

logger = logging.getLogger(__name__)
from .models import (
    EmergencyAlert, ResponderProfile, AlertAssignment, Statistics,
    UserProfile, Notification, ResponderLocation
)
from .services import (
    NotificationService, LocationService, AssignmentService,
    StatisticsService, APIIntegrationService
)


# ============= PUBLIC VIEWS =============

def dashboard(request):
    """Main emergency dashboard."""
    alerts = EmergencyAlert.objects.filter(is_active=True)
    
    context = {
        'title': 'Emergency Dashboard',
        'active_alerts': alerts.filter(status='active').count(),
        'pending_alerts': alerts.filter(status='pending').count(),
        'resolved_alerts': alerts.filter(status='resolved').count(),
        'critical_alerts': alerts.filter(priority='critical', status__in=['pending', 'active']).count(),
        'total_alerts': alerts.count(),
        'recent_alerts': alerts[:5],
        'status': 'Active' if alerts.filter(status='active').exists() else 'Operational',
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


def create_alert(request):
    """Create new emergency alert."""
    if request.method == 'POST':
        data = request.POST
        
        alert = EmergencyAlert.objects.create(
            title=data.get('title'),
            description=data.get('description'),
            location=data.get('location'),
            latitude=data.get('latitude', None),
            longitude=data.get('longitude', None),
            alert_type=data.get('alert_type', 'other'),
            priority=data.get('priority', 'medium'),
            phone_contact=data.get('phone_contact', ''),
            email_contact=data.get('email_contact', ''),
            reported_by=request.user if request.user.is_authenticated else None,
            status='pending'
        )
        
        # Send notifications to responders
        NotificationService.notify_responders_of_alert(alert)
        
        # Auto-assign responders
        AssignmentService.auto_assign_responders(alert)
        # Update statistics after creating alert
        try:
            StatisticsService.update_daily_statistics()
        except Exception:
            logger.exception('Failed to update statistics after creating alert')
        
        messages.success(request, f'Alert "{alert.title}" created successfully!')
        return redirect('emergency_app:alert_detail', alert_id=alert.id)
    
    context = {
        'alert_types': EmergencyAlert.ALERT_TYPES,
        'priorities': EmergencyAlert.PRIORITY_CHOICES,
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
    }
    return render(request, 'emergency_app/responders_list.html', context)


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

@login_required
def responder_dashboard(request):
    """Responder's personal dashboard."""
    try:
        responder = request.user.responder_profile
    except ResponderProfile.DoesNotExist:
        return render(request, 'emergency_app/error.html', {
            'message': 'Responder profile not found'
        })
    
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
        alerts = EmergencyAlert.objects.values(
            'id', 'title', 'priority', 'status', 'location', 'alert_type', 'created_at'
        )
        return JsonResponse(list(alerts), safe=False)
    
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
        return JsonResponse({
            'id': alert.id,
            'title': alert.title,
            'description': alert.description,
            'status': alert.status,
            'priority': alert.priority,
            'location': alert.location,
            'alert_type': alert.alert_type,
            'created_at': alert.created_at.isoformat(),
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
                logger.exception('Failed to update statistics after alert update')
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
        total_alerts = EmergencyAlert.objects.count()
        active_alerts = EmergencyAlert.objects.filter(status='active').count()
        resolved_alerts = EmergencyAlert.objects.filter(status='resolved').count()
        pending_alerts = EmergencyAlert.objects.filter(status='pending').count()

        priority_qs = EmergencyAlert.objects.values('priority').annotate(count=Count('id'))
        priority_breakdown = list(priority_qs)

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
        logger.exception('api_statistics error')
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
            'type': r.get_responder_type_display(),
            'status': r.status,
            'is_available': r.is_available,
            'location': {
                'latitude': r.latitude,
                'longitude': r.longitude,
            } if r.latitude and r.longitude else None,
        })
    
    return JsonResponse(data, safe=False)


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
