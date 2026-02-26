"""
Notification and integration services for emergency management system.
"""

from django.core.mail import send_mail
from django.conf import settings
from .models import Notification, AlertAssignment, ResponderProfile, EmergencyAlert
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class NotificationService:
    """Handle all notification delivery."""
    
    @staticmethod
    def send_sms(phone_number, message):
        """
        Send SMS notification via Twilio.
        """
        try:
            # Check if SMS is enabled
            if not settings.SMS_ENABLED:
                logger.info(f"SMS disabled. Would send to {phone_number}: {message}")
                return True
            
            # Check if Twilio is configured
            if settings.TWILIO_ACCOUNT_SID == 'your_account_sid':
                logger.warning(f"Twilio not configured. SMS not sent to {phone_number}")
                return False
            
            from twilio.rest import Client
            
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            sms = client.messages.create(
                to=phone_number,
                from_=settings.TWILIO_PHONE_NUMBER,
                body=message
            )
            
            logger.info(f"SMS sent successfully to {phone_number}. SID: {sms.sid}")
            return True
        except Exception as e:
            logger.error(f"SMS delivery failed to {phone_number}: {str(e)}")
            return False
    
    @staticmethod
    def send_email(email, subject, message):
        """Send email notification."""
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email] if isinstance(email, str) else list(email),
                fail_silently=False,
            )
            logger.info(f"Email sent to {email}: {subject}")
            return True
        except Exception as e:
            logger.error(f"Email delivery failed: {str(e)}")
            return False

    @staticmethod
    def _resolve_email_recipients(user_email):
        """Return list of email recipients based on the user's email domain and settings mapping.

        If settings.RESPONDER_EMAIL_DOMAIN_MAP is provided as a dict mapping domain->recipient or
        domain->list_of_recipients, those addresses will be used instead of the user's email.
        Otherwise the user's email is returned as the sole recipient.
        """
        try:
            domain_map = getattr(settings, 'RESPONDER_EMAIL_DOMAIN_MAP', {}) or {}
            if not user_email:
                return []
            domain = user_email.split('@')[-1].lower()
            mapped = domain_map.get(domain)
            if not mapped:
                return [user_email]
            if isinstance(mapped, str):
                return [mapped]
            return list(mapped)
        except Exception:
            return [user_email] if user_email else []
    
    @staticmethod
    def send_push_notification(user, title, message):
        """
        Send push notification to app.
        In production, integrate with Firebase Cloud Messaging.
        """
        try:
            # Placeholder for push notification service
            logger.info(f"Push notification to {user.username}: {title}")
            return True
        except Exception as e:
            logger.error(f"Push notification failed: {str(e)}")
            return False
    
    @staticmethod
    def notify_responders_of_alert(alert):
        """
        Send alert notifications to appropriate responders via email and SMS.
        """
        # Get responders of matching type
        responder_type_map = {
            'medical': 'ambulance',
            'fire': 'fire',
            'accident': ['ambulance', 'police', 'fire'],
            'crime': 'police',
            'hazmat': 'hazmat',
            'other': [],  # For other alert types, notify all responder types
        }
        
        responder_types = responder_type_map.get(alert.alert_type, [])
        if isinstance(responder_types, str):
            responder_types = [responder_types]
        
        # If no specific types found, get all responders
        if not responder_types:
            relevant_responders = ResponderProfile.objects.all()
        else:
            # Find all responders of matching types (not just available)
            relevant_responders = ResponderProfile.objects.filter(
                responder_type__in=responder_types
            )
        
        # Send notifications to all relevant responders
        for responder in relevant_responders:
            user = responder.user
            
            # Build comprehensive alert message
            message = f"""
======================================
🚨 NEW EMERGENCY ALERT 🚨
======================================

Alert Title: {alert.title}
Priority: {alert.get_priority_display()}
Type: {alert.get_alert_type_display()}
Location: {alert.location}

Coordinates: Latitude {alert.latitude}, Longitude {alert.longitude}

Description:
{alert.description}

Reporter Contact:
Email: {alert.email_contact}
Phone: {alert.phone_contact}

Created: {alert.created_at.strftime('%Y-%m-%d %H:%M:%S')}

PLEASE ACKNOWLEDGE AND RESPOND IMMEDIATELY.
======================================
            """.strip()
            
            # Send via EMAIL (primary for immediate notification)
            if user.email:
                recipients = NotificationService._resolve_email_recipients(user.email)
                if recipients:
                    email_subject = f"🚨 ALERT: {alert.title} - {alert.get_priority_display().upper()}"
                    if NotificationService.send_email(recipients, email_subject, message):
                        # Log successful email notification
                        Notification.objects.create(
                            recipient=user,
                            alert=alert,
                            notification_type='alert_assigned',
                            channel='email',
                            subject=email_subject,
                            message=message,
                            delivery_status='sent'
                        )
                        logger.info(f"Email alert notification sent to {recipients} for alert {alert.id}")
                    else:
                        # Log failed email
                        Notification.objects.create(
                            recipient=user,
                            alert=alert,
                            notification_type='alert_assigned',
                            channel='email',
                            subject=email_subject,
                            message=message,
                            delivery_status='failed'
                        )
                        logger.error(f"Failed to send email alert notification to {recipients} for alert {alert.id}")
            
            # Send via SMS if phone available
            if responder.phone:
                sms_message = f"🚨 ALERT: {alert.title} ({alert.get_priority_display()}) at {alert.location}. Details: {alert.description[:80]}..."
                if NotificationService.send_sms(responder.phone, sms_message):
                    Notification.objects.create(
                        recipient=user,
                        alert=alert,
                        notification_type='alert_assigned',
                        channel='sms',
                        subject=f"ALERT: {alert.title}",
                        message=sms_message,
                        delivery_status='sent'
                    )
                    logger.info(f"SMS alert notification sent to {responder.phone} for alert {alert.id}")
                else:
                    Notification.objects.create(
                        recipient=user,
                        alert=alert,
                        notification_type='alert_assigned',
                        channel='sms',
                        subject=f"ALERT: {alert.title}",
                        message=sms_message,
                        delivery_status='failed'
                    )
                    logger.error(f"Failed to send SMS alert notification to {responder.phone} for alert {alert.id}")
            
            # Send push notification
            NotificationService.send_push_notification(
                user,
                f"New Alert: {alert.title}",
                f"{alert.get_priority_display()} priority - {alert.location}"
            )
        
        # Mark that notifications have been sent
        alert.notifications_sent = True
        alert.save()
    
    @staticmethod
    def notify_assignment_status_change(assignment):
        """Notify relevant parties of assignment status change."""
        user = assignment.responder.user
        alert = assignment.alert
        
        message = f"""
ASSIGNMENT UPDATE: {assignment.status.upper()}
Alert: {alert.title}
Location: {alert.location}
Status updated at: {assignment.assigned_at.strftime('%H:%M:%S')}
        """.strip()
        
        # Create and send notification
        notification = Notification.objects.create(
            recipient=user,
            alert=alert,
            notification_type='status_change',
            channel='in_app',
            subject=f"Assignment Status: {assignment.status.upper()}",
            message=message,
            delivery_status='sent'
        )
        
        # Send SMS if critical
        if alert.priority in ['high', 'critical']:
            if assignment.responder.phone:
                NotificationService.send_sms(assignment.responder.phone, message)


class LocationService:
    """Handle GPS and location tracking."""
    
    @staticmethod
    def update_responder_location(responder, latitude, longitude):
        """Update responder GPS location and track history."""
        from .models import ResponderLocation
        
        # Update current location
        responder.update_location(latitude, longitude)
        
        # Record in location history
        ResponderLocation.objects.create(
            responder=responder,
            latitude=latitude,
            longitude=longitude
        )
    
    @staticmethod
    def get_distance(lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates (simplified)."""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371  # Earth's radius in km
        lat1_rad = radians(lat1)
        lat2_rad = radians(lat2)
        delta_lat = radians(lat2 - lat1)
        delta_lon = radians(lon2 - lon1)
        
        a = sin(delta_lat/2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(delta_lon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance = R * c
        
        return distance
    
    @staticmethod
    def find_nearest_responders(alert, responder_type, count=3):
        """Find nearest available responders to alert location."""
        if not alert.latitude or not alert.longitude:
            return ResponderProfile.objects.filter(
                responder_type=responder_type,
                is_available=True
            )[:count]
        
        # First, try to find responders with GPS data
        responders_with_gps = ResponderProfile.objects.filter(
            responder_type=responder_type,
            is_available=True,
            latitude__isnull=False,
            longitude__isnull=False
        )
        
        # Calculate distances and sort
        responders_with_distance = []
        for responder in responders_with_gps:
            distance = LocationService.get_distance(
                alert.latitude,
                alert.longitude,
                responder.latitude,
                responder.longitude
            )
            responders_with_distance.append((responder, distance))
        
        responders_with_distance.sort(key=lambda x: x[1])
        result = [r[0] for r in responders_with_distance[:count]]
        
        # If we couldn't find enough responders with GPS, add available responders without GPS
        if len(result) < count:
            responders_without_gps = ResponderProfile.objects.filter(
                responder_type=responder_type,
                is_available=True,
                latitude__isnull=True,
                longitude__isnull=True
            ).exclude(id__in=[r.id for r in result])
            
            remaining_count = count - len(result)
            result.extend(responders_without_gps[:remaining_count])
        
        return result


class AssignmentService:
    """Handle alert assignments to responders."""
    
    @staticmethod
    def auto_assign_responders(alert):
        """
        Automatically assign nearest available responders.
        """
        # Determine responder types needed
        responder_type_map = {
            'medical': ['ambulance'],
            'fire': ['fire'],
            'accident': ['ambulance', 'police', 'fire'],
            'crime': ['police'],
            'hazmat': ['hazmat', 'fire'],
        }
        
        types_needed = responder_type_map.get(alert.alert_type, [])
        
        for responder_type in types_needed:
            # Find nearest responders
            nearest = LocationService.find_nearest_responders(
                alert,
                responder_type,
                count=2  # Assign 2 responders of each type
            )
            
            for responder in nearest:
                # Create assignment
                assignment, created = AlertAssignment.objects.get_or_create(
                    alert=alert,
                    responder=responder,
                    defaults={'status': 'assigned'}
                )
                
                if created:
                    # Notify responder
                    NotificationService.notify_assignment_status_change(assignment)
        # Update statistics after auto-assignment to reflect current state
        try:
            StatisticsService.update_daily_statistics()
        except Exception:
            logger.exception('Failed to update statistics after auto assignment')
    
    @staticmethod
    def update_assignment_status(assignment_id, new_status):
        """Update assignment status and notify parties."""
        assignment = AlertAssignment.objects.get(id=assignment_id)
        assignment.status = new_status
        
        if new_status == 'acknowledged':
            assignment.acknowledge()
        elif new_status == 'en_route':
            assignment.mark_en_route()
        elif new_status == 'on_scene':
            assignment.mark_on_scene()
        elif new_status == 'completed':
            assignment.complete()
        
        assignment.save()
        NotificationService.notify_assignment_status_change(assignment)
        # Update statistics after assignment status change
        try:
            StatisticsService.update_daily_statistics()
        except Exception:
            logger.exception('Failed to update statistics after assignment status change')

        return assignment


class StatisticsService:
    """Generate system statistics and reports."""
    
    @staticmethod
    def update_daily_statistics():
        """Update daily statistics."""
        from .models import Statistics
        from django.utils.timezone import now
        
        today = now().date()
        
        total_alerts = EmergencyAlert.objects.filter(created_at__date=today).count()
        active_alerts = EmergencyAlert.objects.filter(
            status='active',
            created_at__date=today
        ).count()
        resolved_alerts = EmergencyAlert.objects.filter(
            status='resolved',
            created_at__date=today
        ).count()
        
        # Calculate average response time
        assignments = AlertAssignment.objects.filter(
            assigned_at__date=today,
            acknowledged_at__isnull=False
        )
        
        if assignments.exists():
            total_time = sum([
                (a.acknowledged_at - a.assigned_at).total_seconds() / 60
                for a in assignments
            ])
            average_response_time = int(total_time / assignments.count())
        else:
            average_response_time = 0
        
        stats, created = Statistics.objects.get_or_create(
            date=today,
            defaults={
                'total_alerts': total_alerts,
                'active_alerts': active_alerts,
                'resolved_alerts': resolved_alerts,
                'average_response_time': average_response_time,
            }
        )
        
        if not created:
            stats.total_alerts = total_alerts
            stats.active_alerts = active_alerts
            stats.resolved_alerts = resolved_alerts
            stats.average_response_time = average_response_time
            stats.save()
        
        return stats


class APIIntegrationService:
    """Integrate with external systems and APIs."""
    
    @staticmethod
    def send_to_hospital_system(alert):
        """Send alert to hospital management system."""
        # Placeholder for hospital API integration
        logger.info(f"Alert sent to hospital system: {alert.title}")
    
    @staticmethod
    def send_to_police_dispatch(alert):
        """Send alert to police dispatch system."""
        # Placeholder for police dispatch API integration
        logger.info(f"Alert sent to police dispatch: {alert.title}")
    
    @staticmethod
    def send_to_fire_department(alert):
        """Send alert to fire department system."""
        # Placeholder for fire department API integration
        logger.info(f"Alert sent to fire department: {alert.title}")
    
    @staticmethod
    def sync_external_alert(external_id, alert_data):
        """Sync alert data from external systems."""
        # Check if alert already exists
        try:
            alert = EmergencyAlert.objects.get(external_id=external_id)
            # Update existing alert
            for key, value in alert_data.items():
                setattr(alert, key, value)
            alert.save()
        except EmergencyAlert.DoesNotExist:
            # Create new alert
            alert = EmergencyAlert.objects.create(**alert_data)
        
        return alert
