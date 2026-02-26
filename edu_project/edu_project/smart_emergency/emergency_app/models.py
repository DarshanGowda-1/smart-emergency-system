from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password


# ============= USER ROLES & PROFILES =============

class UserProfile(models.Model):
    """Extended user profile with roles."""
    USER_ROLES = [
        ('admin', 'Administrator'),
        ('dispatcher', 'Dispatcher'),
        ('responder', 'Responder'),
        ('public', 'Public User'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=USER_ROLES, default='public')
    phone = models.CharField(max_length=20, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


# ============= EMERGENCY ALERTS =============

class EmergencyAlert(models.Model):
    """Model for emergency alerts with real-world tracking."""
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('resolved', 'Resolved'),
        ('cancelled', 'Cancelled'),
    ]
    
    ALERT_TYPES = [
        ('medical', 'Medical Emergency'),
        ('fire', 'Fire'),
        ('accident', 'Accident/Traffic'),
        ('crime', 'Crime/Security'),
        ('hazmat', 'Hazardous Material'),
        ('other', 'Other'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES, default='medical')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Location data
    location = models.CharField(max_length=255)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    
    # Contact information
    phone_contact = models.CharField(max_length=20, null=True, blank=True)
    email_contact = models.EmailField(null=True, blank=True)
    reported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='alerts_reported')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Optional alternate password (hashed). Use `set_alternate_password()` to set.
    alternate_password = models.CharField(max_length=128, blank=True, null=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Notification tracking
    notifications_sent = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.priority.upper()}"
    
    def mark_resolved(self):
        self.status = 'resolved'
        self.resolved_at = timezone.now()
        self.save()
    
    def get_color_code(self):
        colors = {
            'low': '#2ecc71',
            'medium': '#f39c12',
            'high': '#e67e22',
            'critical': '#e74c3c',
        }
        return colors.get(self.priority, '#95a5a6')


# ============= RESPONDERS & TEAMS =============

class ResponderProfile(models.Model):
    """Responder user profile with location and status."""
    RESPONDER_TYPES = [
        ('ambulance', '🚑 Ambulance/Doctors'),
        ('fire', '🚒 Fire Department'),
        ('police', '🚓 Police'),
        ('hazmat', '⚠️ HazMat Team'),
        ('rescue', '🆘 Rescue Team'),
        ('volunteer', '👥 Volunteers'),
    ]
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('busy', 'Busy'),
        ('off_duty', 'Off Duty'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='responder_profile')
    responder_type = models.CharField(max_length=20, choices=RESPONDER_TYPES)
    badge_number = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=20)
    station = models.CharField(max_length=255, blank=True)
    
    # Location tracking
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    is_available = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Optional alternate password (hashed) specific to responder accounts
    alternate_password = models.CharField(max_length=128, blank=True, null=True)
    
    class Meta:
        ordering = ['responder_type', 'user__first_name']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_responder_type_display()}"
    
    def update_location(self, latitude, longitude):
        """Update responder GPS location."""
        self.latitude = latitude
        self.longitude = longitude
        self.last_location_update = timezone.now()
        self.save()

    def set_alternate_password(self, raw_password):
        """Set an alternate password for this responder (hashed)."""
        if not raw_password:
            self.alternate_password = None
        else:
            self.alternate_password = make_password(raw_password)
        self.save()

    def check_alternate_password(self, raw_password):
        """Verify a raw password against the stored alternate password hash."""
        if not self.alternate_password:
            return False
        try:
            return check_password(raw_password, self.alternate_password)
        except Exception:
            return False


# ============= ALERT ASSIGNMENTS & TRACKING =============

class AlertAssignment(models.Model):
    """Track alert assignments to responders."""
    STATUS_CHOICES = [
        ('assigned', 'Assigned'),
        ('acknowledged', 'Acknowledged'),
        ('en_route', 'En Route'),
        ('on_scene', 'On Scene'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    alert = models.ForeignKey(EmergencyAlert, on_delete=models.CASCADE, related_name='assignments')
    responder = models.ForeignKey(ResponderProfile, on_delete=models.CASCADE, related_name='assignments')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    
    # Timing
    assigned_at = models.DateTimeField(auto_now_add=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    en_route_at = models.DateTimeField(null=True, blank=True)
    on_scene_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Notes and ETA
    notes = models.TextField(blank=True)
    eta_minutes = models.IntegerField(null=True, blank=True)
    
    class Meta:
        unique_together = ['alert', 'responder']
        ordering = ['-assigned_at']
    
    def __str__(self):
        return f"{self.alert.title} - {self.responder.user.first_name}"
    
    def acknowledge(self):
        """Responder acknowledges assignment."""
        self.status = 'acknowledged'
        self.acknowledged_at = timezone.now()
        self.save()
    
    def mark_en_route(self):
        """Responder marks as en route."""
        self.status = 'en_route'
        self.en_route_at = timezone.now()
        self.save()
    
    def mark_on_scene(self):
        """Responder marks as on scene."""
        self.status = 'on_scene'
        self.on_scene_at = timezone.now()
        self.save()
    
    def complete(self):
        """Mark assignment as completed."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()


# ============= NOTIFICATIONS =============

class Notification(models.Model):
    """Track notifications sent to responders."""
    NOTIFICATION_TYPES = [
        ('alert_assigned', 'Alert Assigned'),
        ('alert_update', 'Alert Update'),
        ('status_change', 'Status Change'),
        ('urgent', 'Urgent'),
    ]
    
    DELIVERY_CHANNELS = [
        ('sms', 'SMS'),
        ('email', 'Email'),
        ('push', 'Push Notification'),
        ('in_app', 'In-App'),
    ]
    
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    alert = models.ForeignKey(EmergencyAlert, on_delete=models.CASCADE, null=True, blank=True)
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    channel = models.CharField(max_length=20, choices=DELIVERY_CHANNELS)
    
    subject = models.CharField(max_length=255)
    message = models.TextField()
    
    sent_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    is_read = models.BooleanField(default=False)
    delivery_status = models.CharField(max_length=50, default='pending')  # pending, sent, failed
    
    class Meta:
        ordering = ['-sent_at']
    
    def __str__(self):
        return f"{self.notification_type} to {self.recipient.username}"


# ============= LOCATION TRACKING =============

class ResponderLocation(models.Model):
    """Track responder movements (GPS history)."""
    responder = models.ForeignKey(ResponderProfile, on_delete=models.CASCADE, related_name='locations')
    latitude = models.FloatField()
    longitude = models.FloatField()
    accuracy = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['responder']),
        ]
    
    def __str__(self):
        return f"{self.responder} at {self.timestamp}"


# ============= STATISTICS =============

class Statistics(models.Model):
    """System statistics and metrics."""
    date = models.DateField(auto_now_add=True, unique=True)
    total_alerts = models.IntegerField(default=0)
    active_alerts = models.IntegerField(default=0)
    resolved_alerts = models.IntegerField(default=0)
    average_response_time = models.IntegerField(default=0)  # in minutes
    
    class Meta:
        verbose_name = 'Statistic'
        verbose_name_plural = 'Statistics'
        ordering = ['-date']
    
    def __str__(self):
        return f"Statistics - {self.date}"
    total_alerts = models.IntegerField(default=0)
    active_alerts = models.IntegerField(default=0)
    resolved_alerts = models.IntegerField(default=0)
    average_response_time = models.IntegerField(default=0)  # in minutes
    
    class Meta:
        verbose_name = 'Statistic'
        verbose_name_plural = 'Statistics'
        ordering = ['-date']
    
    def __str__(self):
        return f"Statistics - {self.date}"
