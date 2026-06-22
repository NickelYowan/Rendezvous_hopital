#!/usr/bin/env python
import os
import sys

# Solution: utiliser une connexion directe sans psycopg2 pour créer l'admin
def create_admin_direct():
    print("=== CREATION ADMIN DIRECT ===")
    
    # Modifier temporairement les settings pour utiliser SQLite
    settings_content = '''
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-kubl(f95iu90=-e@n0)3&vfonnz&u)*21=(#$#^%%07a4+&7ob')
DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# Base de données SQLite temporaire
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'temp_admin.sqlite3',
    }
}

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework.authtoken',
    'dj_rest_auth',
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
    'corsheaders',
    'rendezvous_hopital',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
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
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'rendezvous_hopital.wsgi.application'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Abidjan'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'rendezvous_hopital.CustomUser'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

SITE_ID = 1
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_EMAIL_VERIFICATION = 'none'
OLD_PASSWORD_FIELD_ENABLED = True
'''
    
    # Écrire les settings temporaires
    temp_settings_path = 'temp_settings.py'
    with open(temp_settings_path, 'w', encoding='utf-8') as f:
        f.write(settings_content)
    
    os.environ['DJANGO_SETTINGS_MODULE'] = 'temp_settings'
    
    import django
    django.setup()
    
    # Créer les tables
    from django.core.management import execute_from_command_line
    execute_from_command_line(['manage.py', 'migrate', '--run-syncdb'])
    
    # Créer l'admin
    from rendezvous_hopital.models import CustomUser
    
    admin_user = CustomUser.objects.create_user(
        email='admin@test.com',
        password='admin123',
        first_name='Admin',
        last_name='Test',
        is_staff=True,
        is_superuser=True,
        role='admin'
    )
    
    print(f"✅ Admin créé: {admin_user.email} (ID: {admin_user.id})")
    
    # Nettoyer
    os.remove(temp_settings_path)
    if os.path.exists('temp_admin.sqlite3'):
        os.remove('temp_admin.sqlite3')
    
    print("✅ Création admin terminée")

if __name__ == "__main__":
    create_admin_direct()
