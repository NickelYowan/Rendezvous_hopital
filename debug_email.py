#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.serializers import UserSerializer
from rendezvous_hopital.models import ServiceHospitalier

def debug_user_creation():
    print("=== DEBUG EMAIL CREATION ===")
    
    data = {
        'email': 'debugtest123@example.com',
        'first_name': 'Debug',
        'last_name': 'Email',
        'role': 'medecin',
        'service_id': 1
    }
    
    print(f"Data: {data}")
    
    serializer = UserSerializer(data=data)
    print(f"Serializer valid: {serializer.is_valid()}")
    
    if serializer.is_valid():
        print("Creating user...")
        user = serializer.save()
        print(f"User created: {user.email}")
        print(f"Success message: {getattr(user, 'success_message', 'No message')}")
    else:
        print(f"Errors: {serializer.errors}")

if __name__ == "__main__":
    debug_user_creation()
