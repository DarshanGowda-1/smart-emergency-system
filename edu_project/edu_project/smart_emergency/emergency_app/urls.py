from django.urls import path
from . import views

app_name = 'emergency_app'

urlpatterns = [
    # ===== AUTHENTICATION =====
    # Updated to match the session-based login/logout logic
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('responder-login/', views.responder_login, name='responder_login'),
    path('responder-logout/', views.responder_logout, name='responder_logout'),
    
    # ===== PUBLIC & MANAGEMENT PAGES =====
    # These views now strictly enforce 'is_active=True' filtering
    path('', views.dashboard, name='dashboard'),
    path('alerts/', views.alerts_list, name='alerts_list'),
    path('alert/<int:alert_id>/', views.alert_detail, name='alert_detail'),
    path('alert/create/', views.create_alert, name='create_alert'),
    path('responders/', views.responders_list, name='responders_list'),
    path('responder/create/', views.create_responder, name='create_responder'),
    path('statistics/', views.statistics, name='statistics'),
    
    # ===== RESPONDER PORTAL =====
    # Views required for the dedicated responder interface
    path('responder/dashboard/', views.responder_dashboard, name='responder_dashboard'),
    path('responder/assignments/', views.responder_assignments, name='responder_assignments'),
    path('responder/assignment/<int:assignment_id>/', views.responder_assignment_detail, name='responder_assignment_detail'),
    path('responder/notifications/', views.responder_notifications, name='responder_notifications'),
    
    # ===== PUBLIC APIs =====
    # Updated to include nearby alert detection and status checks
    path('api/alerts/', views.api_alerts, name='api_alerts'),
    path('api/alert/<int:alert_id>/', views.api_alert_detail, name='api_alert_detail'),
    path('api/responders/', views.api_responders, name='api_responders'),
    path('api/nearby-alerts/', views.api_nearby_alerts, name='api_nearby_alerts'),
    path('api/statistics/', views.api_statistics, name='api_statistics'),
    path('api/alert/<int:alert_id>/notify/', views.api_notify_responders, name='api_notify_responders'),
    path('api/alert/<int:alert_id>/auto-assign/', views.api_auto_assign, name='api_auto_assign'),
    
    # ===== RESPONDER APIs =====
    # Critical for mobile responder updates and GPS tracking
    path('api/responder/assignments/', views.api_responder_assignments, name='api_responder_assignments'),
    path('api/responder/notifications/', views.api_responder_notifications, name='api_responder_notifications'),
    path('api/responder/assignment/<int:assignment_id>/status/', views.api_update_assignment_status, name='api_update_assignment_status'),
    path('api/responder/location/', views.api_update_responder_location, name='api_update_responder_location'),
]