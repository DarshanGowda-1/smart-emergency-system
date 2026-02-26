from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import ResponderProfile


@receiver(post_save, sender=ResponderProfile)
def responder_profile_saved(sender, instance, created, **kwargs):
    """Broadcast responder creation/updates to the 'alerts' channel group so
    clients (including the responders page) can refresh their lists.
    """
    try:
        channel_layer = get_channel_layer()
        payload = {
            'type': 'alert_message',
            'alert': {
                'responder_event': 'created' if created else 'updated',
                'badge_number': instance.badge_number,
                'name': instance.user.get_full_name(),
                'responder_type': instance.responder_type,
            }
        }
        async_to_sync(channel_layer.group_send)('alerts', payload)
    except Exception:
        # Avoid raising on signal handlers; failing silently is acceptable here
        pass
