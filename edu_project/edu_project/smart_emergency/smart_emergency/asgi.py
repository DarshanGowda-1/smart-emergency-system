import os
import django
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application
import emergency_app.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
django.setup()

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(
            emergency_app.routing.websocket_urlpatterns
        )
    ),
})
