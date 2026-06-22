#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import CustomUser, Patient

print("Correction des noms des patients existants...")

patients = Patient.objects.all()
for patient in patients:
    user = patient.user
    if user.first_name or user.last_name:
        new_username = f"{user.first_name} {user.last_name}".strip()
        if new_username and new_username != patient.username:
            print(f"Mise à jour: {patient.username} -> {new_username}")
            patient.username = new_username
            patient.save()
        else:
            print(f"Patient {user.email} n'a pas de nom complet")
    else:
        print(f"Patient {user.email} n'a pas de first_name/last_name")

print("Correction terminée!")
