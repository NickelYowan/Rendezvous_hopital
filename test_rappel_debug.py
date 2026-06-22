#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import RendezVous
from datetime import date, timedelta
from django.core.mail import send_mail

print("DEBUG COMMANDE RAPPEL")
print("=" * 40)

# Date de demain
target_date = date.today() + timedelta(days=1)
print(f"Date cible: {target_date}")

# Récupérer les rendez-vous
rdvs = RendezVous.objects.filter(creneau__date=target_date, statut="Confirmé")
print(f"Rendez-vous trouvés: {rdvs.count()}")

for rdv in rdvs:
    print(f"\nRendez-vous: {rdv.id}")
    print(f"  - Réservant: {rdv.reservant}")
    print(f"  - Email réservant: {rdv.reservant.email if rdv.reservant else 'None'}")
    print(f"  - email_patient: {rdv.email_patient}")
    print(f"  - nom_patient: {rdv.nom_patient}")
    
    # Utiliser l'email du réservant
    email_patient = rdv.reservant.email if rdv.reservant else rdv.email_patient
    nom_patient = rdv.reservant.get_full_name() if rdv.reservant else rdv.nom_patient
    
    print(f"  - Email utilisé: {email_patient}")
    print(f"  - Nom utilisé: {nom_patient}")
    
    if email_patient:
        message = f"Bonjour {nom_patient},\n\nRappel de votre rendez-vous demain à {rdv.creneau.heure_debut}."
        
        try:
            result = send_mail(
                subject="RAPPEL : Votre rendez-vous médical demain",
                message=message,
                from_email="nickely828@gmail.com",
                recipient_list=[email_patient],
                fail_silently=False,
            )
            print(f"  - Email envoyé avec succès: {result}")
        except Exception as e:
            print(f"  - Erreur envoi: {e}")
    else:
        print("  - Pas d'email disponible")
