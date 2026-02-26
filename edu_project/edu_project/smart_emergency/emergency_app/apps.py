from django.apps import AppConfig


class EmergencyAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'emergency_app'
    verbose_name = 'Emergency Management'
    
    def ready(self):
        # Ensure signal handlers are registered when the app is ready
        try:
            from . import signals  # noqa: F401
        except Exception:
            # Import errors should not break app startup; log if needed
            pass
