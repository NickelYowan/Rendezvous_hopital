#!/usr/bin/env python
import os
import sys
import locale

# Forcer l'encodage UTF-8
os.environ['PYTHONIOENCODING'] = 'utf-8'

if sys.platform == 'win32':
    # Configuration pour Windows
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())

def fix_encoding_and_create_admin():
    print("=== CORRECTION ENCODAGE + CREATION ADMIN ===")
    
    # Modifier les settings pour corriger l'encodage PostgreSQL
    settings_file = 'rendezvous_hopital/settings.py'
    
    # Lire le fichier actuel
    with open(settings_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Ajouter la configuration OPTIONS pour PostgreSQL
    new_db_config = '''DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'rendezvous_db',
        'USER': 'postgres',
        'PASSWORD': os.getenv('POSTGRES_PASSWORD', '101500NI'),
        'HOST': 'localhost',
        'PORT': '5432',
        'OPTIONS': {
            'client_encoding': 'UTF8',
        },
    }
}'''
    
    # Remplacer la configuration DATABASES
    import re
    db_pattern = r'DATABASES = \{[^}]+\}'
    content = re.sub(db_pattern, new_db_config, content, flags=re.DOTALL)
    
    # Écrire le fichier modifié
    with open(settings_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("Configuration PostgreSQL mise a jour avec client_encoding UTF-8")
    
    # Maintenant tester la connexion et créer l'admin
    try:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
        
        import django
        django.setup()
        
        # Tester la connexion à la base de données
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            print("✅ Connexion PostgreSQL reussie!")
        
        # Créer l'utilisateur admin
        from rendezvous_hopital.models import CustomUser
        
        admin_user = CustomUser.objects.filter(email='admin@test.com').first()
        if admin_user:
            print(f"✅ Utilisateur admin@test.com existe (ID: {admin_user.id})")
            print(f"   Actif: {admin_user.is_active}")
        else:
            print("Creation de l'utilisateur admin...")
            admin_user = CustomUser.objects.create_user(
                email='admin@test.com',
                password='admin123',
                first_name='Admin',
                last_name='Test',
                is_staff=True,
                is_superuser=True,
                role='admin'
            )
            print(f"✅ Admin cree avec succes (ID: {admin_user.id})")
            
        print()
        print("✅ Vous pouvez maintenant vous connecter avec:")
        print("   Email: admin@test.com")
        print("   Mot de passe: admin123")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print()
        print("Solution alternative:")
        print("1. Redemarrez le service PostgreSQL")
        print("2. Verifiez que la base de donnees 'rendezvous_db' existe")
        print("3. Essayez: psql -U postgres -c 'CREATE DATABASE rendezvous_db;'")

if __name__ == "__main__":
    fix_encoding_and_create_admin()
