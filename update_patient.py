#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import CustomUser, Patient

print("Mise à jour du patient existant...")

u = CustomUser.objects.filter(role='patient').first()
if u:
    u.first_name = 'Marie'
    u.last_name = 'Kone'
    u.save()
    
    p = Patient.objects.filter(user=u).first()
    if p:
        p.username = 'Marie Kone'
        p.save()
    
    print(f"Patient mis à jour: {u.first_name} {u.last_name} ({u.email})")
else:
    print("Aucun patient trouvé")
