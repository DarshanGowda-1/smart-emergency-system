from django.contrib import admin
from .models import (
    UserProfile, EmergencyAlert, ResponderProfile, AlertAssignment,
    Notification, ResponderLocation, Statistics
)
from django.contrib.auth.hashers import make_password


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_verified', 'created_at')
    list_filter = ('role', 'is_verified')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at',)


@admin.register(EmergencyAlert)
class EmergencyAlertAdmin(admin.ModelAdmin):
    list_display = ('title', 'alert_type', 'priority', 'status', 'location', 'created_at')
    list_filter = ('alert_type', 'priority', 'status', 'created_at')
    search_fields = ('title', 'description', 'location')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Alert Information', {
            'fields': ('title', 'description', 'alert_type', 'priority', 'status')
        }),
        ('Location', {
            'fields': ('location', 'latitude', 'longitude')
        }),
        ('Contact Information', {
            'fields': ('phone_contact', 'email_contact', 'reported_by')
        }),
        ('System', {
            'fields': ('is_active', 'notifications_sent', 'created_at', 'updated_at', 'resolved_at')
        }),
    )


@admin.register(ResponderProfile)
class ResponderProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'responder_type', 'badge_number', 'status', 'is_available')
    list_filter = ('responder_type', 'status', 'is_available')
    search_fields = ('user__first_name', 'user__last_name', 'badge_number')
    readonly_fields = ('last_location_update', 'created_at', 'updated_at')
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'badge_number', 'responder_type')
        }),
        ('Contact', {
            'fields': ('phone', 'station')
        }),
        ('Location', {
            'fields': ('latitude', 'longitude', 'last_location_update')
        }),
        ('Status', {
            'fields': ('status', 'is_available')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    # Allow admin to enter an alternate plaintext password; hash it on save if present.
    def save_model(self, request, obj, form, change):
        raw = getattr(obj, 'alternate_password', None)
        if raw:
            # if looks unhashed (not starting with algorithm name) then hash it
            if not isinstance(raw, str) or not raw.startswith('pbkdf2_'):
                try:
                    obj.alternate_password = make_password(raw)
                except Exception:
                    pass
        super().save_model(request, obj, form, change)


@admin.register(AlertAssignment)
class AlertAssignmentAdmin(admin.ModelAdmin):
    list_display = ('alert', 'responder', 'status', 'assigned_at', 'eta_minutes')
    list_filter = ('status', 'assigned_at')
    search_fields = ('alert__title', 'responder__user__first_name')
    readonly_fields = ('assigned_at', 'acknowledged_at', 'en_route_at', 'on_scene_at', 'completed_at')
    
    fieldsets = (
        ('Assignment', {
            'fields': ('alert', 'responder', 'status')
        }),
        ('Timeline', {
            'fields': ('assigned_at', 'acknowledged_at', 'en_route_at', 'on_scene_at', 'completed_at')
        }),
        ('Details', {
            'fields': ('eta_minutes', 'notes')
        }),
    )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'notification_type', 'channel', 'delivery_status', 'sent_at')
    list_filter = ('notification_type', 'channel', 'delivery_status', 'sent_at')
    search_fields = ('recipient__username', 'subject', 'message')
    readonly_fields = ('sent_at',)


@admin.register(ResponderLocation)
class ResponderLocationAdmin(admin.ModelAdmin):
    list_display = ('responder', 'latitude', 'longitude', 'timestamp')
    list_filter = ('timestamp', 'responder')
    readonly_fields = ('timestamp',)


@admin.register(Statistics)
class StatisticsAdmin(admin.ModelAdmin):
    list_display = ('date', 'total_alerts', 'active_alerts', 'resolved_alerts', 'average_response_time')
    list_filter = ('date',)
    readonly_fields = ('date',)
