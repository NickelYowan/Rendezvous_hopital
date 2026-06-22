#!/usr/bin/env python
import os
import sys
import psycopg2
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

def fix_postgres_connection():
    print("=== REPARATION CONNEXION POSTGRESQL ===")
    
    # Essayer différentes configurations de connexion
    configs = [
        # Configuration 1: avec client_encoding
        {
            'dbname': 'rendezvous_db',
            'user': 'postgres',
            'password': os.getenv('POSTGRES_PASSWORD', 'password123'),
            'host': 'localhost',
            'port': '5432',
            'client_encoding': 'UTF8'
        },
        # Configuration 2: avec DSN string
        "postgresql://postgres:password123@localhost:5432/rendezvous_db",
        # Configuration 3: sans host (connexion locale)
        {
            'dbname': 'rendezvous_db',
            'user': 'postgres',
            'password': os.getenv('POSTGRES_PASSWORD', 'password123'),
        }
    ]
    
    for i, config in enumerate(configs, 1):
        print(f"\nTest configuration {i}...")
        try:
            if isinstance(config, str):
                conn = psycopg2.connect(config)
            else:
                conn = psycopg2.connect(**config)
            print(f"✅ Configuration {i} reussie!")
            
            # Créer l'utilisateur admin si besoin
            try:
                import django
                os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
                django.setup()
                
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
                    print(f"✅ Admin cree (ID: {admin_user.id})")
                    
            except Exception as django_error:
                print(f"Erreur Django: {django_error}")
            
            conn.close()
            return True
            
        except Exception as e:
            print(f"❌ Configuration {i} echouee: {e}")
    
    print("\n=== SOLUTIONS MANUELLES ===")
    print("1. Redemarrez le service PostgreSQL:")
    print("   - Services PostgreSQL (rechercher dans services Windows)")
    print("   - Ou: net stop postgresql-x64-14 && net start postgresql-x64-14")
    print("\n2. Verifiez que la base de donnees existe:")
    print("   - psql -U postgres -c 'CREATE DATABASE rendezvous_db;'")
    print("\n3. Verifiez le mot de passe PostgreSQL:")
    print("   - psql -U postgres -c '\\l'")
    
    return False

if __name__ == "__main__":
    fix_postgres_connection()
