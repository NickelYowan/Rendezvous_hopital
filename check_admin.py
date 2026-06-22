#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import CustomUser

def check_admin_user():
    print("=== VERIFICATION UTILISATEUR ADMIN ===")
    try:
        users = CustomUser.objects.filter(email='admin@test.com')
        print(f"Utilisateurs trouves: {users.count()}")
        
        for u in users:
            print(f"ID: {u.id}")
            print(f"Email: {u.email}")
            print(f"Actif: {u.is_active}")
            print(f"Staff: {u.is_staff}")
            print(f"Admin: {u.is_superuser}")
            print(f"Role: {getattr(u, 'role', 'Non defini')}")
            print("---")
            
        if users.count() == 0:
            print("ATTENTION: Aucun utilisateur admin@test.com trouve!")
            print("Creation d'un nouvel admin...")
            
            admin = CustomUser.objects.create_user(
                email='admin@test.com',
                password='admin123',
                first_name='Admin',
                last_name='Test',
                is_staff=True,
                is_superuser=True,
                role='admin'
            )
            print(f"Admin cree avec ID: {admin.id}")
            
    except Exception as e:
        print(f"Erreur: {e}")

if __name__ == "__main__":
    check_admin_user()
