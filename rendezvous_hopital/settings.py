"""
Django settings for rendezvous_hopital project.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / '.env')

# ⚠️ En production, mets ce secret dans une variable d’environnement
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY')

DEBUG = os.getenv('DEBUG', 'False') == 'True'

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Applications
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # REST
    'rest_framework',
    'rest_framework.authtoken',
    'rest_framework_simplejwt',

    # Auth social
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'allauth.socialaccount.providers.google',
    'dj_rest_auth',
    'dj_rest_auth.registration',

    # WebSocket - Désactivé pour runserver simple
    # 'channels',

    # Ton app
    'rendezvous_hopital',

    # CORS
    'corsheaders',
]

SITE_ID = 1

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # ← ajouté en premier
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'allauth.account.middleware.AccountMiddleware',  # ← ajouté pour corriger l'erreur
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'rendezvous_hopital.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'rendezvous_hopital.wsgi.application'

# Base de données
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'rendezvous_db'),
        'USER': os.getenv('DB_USER', 'postgres'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
        'OPTIONS': {
            'client_encoding': 'UTF8',
        },
    }
}

# Validation des mots de passe
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.TokenAuthentication',   # ✅ pour dj-rest-auth
        'rest_framework_simplejwt.authentication.JWTAuthentication',  # ✅ pour JWT
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 15,
}

# Utilisateur personnalisé
AUTH_USER_MODEL = 'rendezvous_hopital.CustomUser'

# Email pour mot de passe oublié
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'noreply@hopital.ci')
EMAIL_TIMEOUT = 30

# Google OAuth2
SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'APP': {
            'client_id': os.getenv('GOOGLE_CLIENT_ID', 'TON_CLIENT_ID'),
            'secret': os.getenv('GOOGLE_CLIENT_SECRET', 'TON_SECRET'),
            'key': ''
        }
    }
}

DJANGO_REST_AUTH = {
    'PASSWORD_RESET_CONFIRM_URL': os.getenv('FRONTEND_URL', 'http://localhost:3000') + '/reset-password?uid={uid}&token={token}'
}

# CORS configuration
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
]

# Authentification par email (nouvelle syntaxe allauth)
ACCOUNT_LOGIN_METHODS = {"email"}  # connexion avec email uniquement
ACCOUNT_SIGNUP_FIELDS = ["email*", "password1*", "password2*"]  # champs requis à l'inscription
ACCOUNT_USER_MODEL_USERNAME_FIELD = None  # pas de champ username dans CustomUser
ACCOUNT_UNIQUE_EMAIL = True  # email doit être unique

# ✅ Configuration des serializers dj-rest-auth
REST_AUTH = {
    'REGISTER_SERIALIZER': 'rendezvous_hopital.serializers.CustomRegisterSerializer',
    'TOKEN_SERIALIZER': 'rendezvous_hopital.serializers.CustomTokenSerializer',
    'USER_DETAILS_SERIALIZER': 'rendezvous_hopital.serializers.UserSerializer',
}


# 🚀 Configuration ASGI pour Channels (WebSocket) - DÉSACTIVÉ pour runserver
# ASGI_APPLICATION = 'rendezvous_hopital.asgi.application'
# CHANNEL_LAYERS = {
#     'default': {
#         'BACKEND': 'channels.layers.InMemoryChannelLayer'
#     },
# }
