import os, sys
proj = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, proj)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_emergency.settings')
import sys
print('CWD', os.getcwd())
print('proj', proj)
print('sys.path[0]', sys.path[0])
print('contents', os.listdir(proj))
# Ensure inner project package path is on sys.path so 'smart_emergency.settings' can be imported
inner = os.path.join(proj, 'smart_emergency')
if inner not in sys.path:
    sys.path.insert(0, inner)
print('sys.path now[0]', sys.path[0])
print('inner contents', os.listdir(inner))
import django
django.setup()
from emergency_app.models import EmergencyAlert

a = EmergencyAlert.objects.create(
    title='Script Alert',
    description='Created by automation script',
    location='Scripted Location',
    alert_type='medical',
    priority='critical',
    status='pending'
)
print('CREATED', a.id)
