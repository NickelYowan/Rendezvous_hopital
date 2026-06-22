#!/usr/bin/env python
import os
import sys
import psycopg2
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

def diagnose_postgres():
    print("=== DIAGNOSTIC POSTGRESQL ===")
    
    # Vérifier les variables d'environnement
    print("Variables d'environnement:")
    print(f"DB_NAME: rendezvous_db")
    print(f"DB_USER: postgres")
    print(f"DB_PASSWORD: {os.getenv('POSTGRES_PASSWORD', '101500NI')}")
    print(f"DB_HOST: localhost")
    print(f"DB_PORT: 5432")
    print()
    
    # Tester la connexion avec différentes méthodes
    connection_params = {
        'dbname': 'rendezvous_db',
        'user': 'postgres',
        'password': os.getenv('POSTGRES_PASSWORD', '101500NI'),
        'host': 'localhost',
        'port': '5432'
    }
    
    print("Test de connexion PostgreSQL...")
    
    try:
        # Essayer avec psycopg2 directement
        conn = psycopg2.connect(**connection_params)
        print("✅ Connexion réussie avec psycopg2!")
        conn.close()
        
        # Tester la création d'un utilisateur admin
        import django
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
        django.setup()
        
        from rendezvous_hopital.models import CustomUser
        
        # Vérifier si l'utilisateur admin existe
        admin_user = CustomUser.objects.filter(email='admin@test.com').first()
        if admin_user:
            print(f"✅ Utilisateur admin@test.com trouvé (ID: {admin_user.id})")
            print(f"   Actif: {admin_user.is_active}")
        else:
            print("❌ Utilisateur admin@test.com non trouvé")
            print("Création de l'utilisateur admin...")
            
            admin_user = CustomUser.objects.create_user(
                email='admin@test.com',
                password='admin123',
                first_name='Admin',
                last_name='Test',
                is_staff=True,
                is_superuser=True,
                role='admin'
            )
            print(f"✅ Utilisateur admin créé (ID: {admin_user.id})")
            
    except psycopg2.OperationalError as e:
        print(f"❌ Erreur de connexion PostgreSQL: {e}")
        print()
        print("Solutions possibles:")
        print("1. Vérifiez que PostgreSQL est en cours d'exécution")
        print("2. Vérifiez que la base de données 'rendezvous_db' existe")
        print("3. Vérifiez le mot de passe PostgreSQL")
        print("4. Essayez de redémarrer le service PostgreSQL")
        
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")

if __name__ == "__main__":
    diagnose_postgres()
