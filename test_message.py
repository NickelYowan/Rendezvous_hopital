#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.serializers import UserSerializer

def test_user_creation():
    data = {
        'email': 'testfinal@example.com',
        'first_name': 'Test',
        'last_name': 'Final',
        'role': 'medecin',
        'service_id': 1
    }
    
    serializer = UserSerializer(data=data)
    if serializer.is_valid():
        user = serializer.save()
        print(f'Utilisateur créé: {user.email}')
        message = getattr(user, 'success_message', 'Message non défini')
        print(f'Message de succès: {message}')
    else:
        print('Erreurs:', serializer.errors)

if __name__ == "__main__":
    test_user_creation()
