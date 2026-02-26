"""
WSGI config for smart_emergency project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')

application = get_wsgi_application()
