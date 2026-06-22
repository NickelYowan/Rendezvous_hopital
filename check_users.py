#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import CustomUser
from rendezvous_hopital.serializers import UserSerializer

print("Vérification des utilisateurs dans la base de données:")
users = CustomUser.objects.all()
for u in users:
    print(f"- {u.first_name} {u.last_name} ({u.email}) - Role: {u.role}")

print("\nVérification des données retournées par l'API:")
serializer = UserSerializer(users, many=True)
for u in serializer.data:
    print(f"- {u['first_name']} {u['last_name']} ({u['email']}) - Role: {u['role']}")
