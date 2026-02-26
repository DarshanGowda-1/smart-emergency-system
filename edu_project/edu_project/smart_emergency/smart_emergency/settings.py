"""
Django settings for smart_emergency project.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

# SECRET KEY from .env
SECRET_KEY = os.environ.get("SECRET_KEY")

# DEBUG from .env
DEBUG = os.environ.get("DEBUG", "True") == "True"

ALLOWED_HOSTS = ['*']


# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'channels',
    'emergency_app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'smart_emergency.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'smart_emergency.wsgi.application'

# Use Channels' ASGI application for WebSocket support in development
ASGI_APPLICATION = 'smart_emergency.asgi.application'

# Simple in-memory channel layer for development (not for production)
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    },
}

# Optional Redis-backed channel layer (recommended for production / multi-process).
# To enable, install `channels-redis` and uncomment the block below, then set
# `REDIS_URL` to your Redis instance (e.g. redis://localhost:6379/0)
#
# import os
# REDIS_URL = os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/0')
# CHANNEL_LAYERS = {
#     'default': {
#         'BACKEND': 'channels_redis.core.RedisChannelLayer',
#         'CONFIG': {
#             'hosts': [REDIS_URL],
#         },
#     },
# }


# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Email configuration (development defaults)
# In production, replace with SMTP, SendGrid, SES, etc.
DEFAULT_FROM_EMAIL = 'noreply@smart-emergency.local'

# Console backend for development (prints emails to console)
# Switch to SMTP below for actual email sending
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# SMTP Configuration - Uncomment and modify for actual email sending
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'  # or your SMTP server
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = 'your-email@gmail.com'
# EMAIL_HOST_PASSWORD = 'your-app-specific-password'

# Optional mapping to redirect responder email domains to centralized addresses.
# Example: {'station.example.com': ['ops@station.example.com'], 'example.org': 'dispatch@example.org'}
RESPONDER_EMAIL_DOMAIN_MAP = {}
# Development helper: default responder initial password (for sample responders)
DEFAULT_RESPONDER_PASSWORD = 'password123'
# Control whether to show the default responder password on the responders page (dev only)
SHOW_DEFAULT_RESPONDER_PASSWORD = True

# SMS Configuration (Twilio)
# Set these environment variables or replace with your Twilio credentials:
# TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')
# Enable SMS sending (set to False to disable SMS in development)
SMS_ENABLED = True
