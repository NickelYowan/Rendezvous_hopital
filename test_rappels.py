#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import RendezVous, Creneau, CustomUser, Medecin
from datetime import date, timedelta

def verifier_rappels():
    print("🏥 VÉRIFICATION DU SYSTÈME DE RAPPELS 24H")
    print("=" * 50)
    
    # Date de demain (24h avant)
    demain = date.today() + timedelta(days=1)
    print(f"📅 Date cible: {demain.strftime('%d/%m/%Y')}")
    
    # Récupérer les rendez-vous confirmés pour demain
    rdvs_demain = RendezVous.objects.filter(creneau__date=demain, statut='Confirmé')
    print(f"📋 Rendez-vous confirmés pour demain: {rdvs_demain.count()}")
    
    if rdvs_demain.exists():
        print("\n✅ Rendez-vous trouvés:")
        for rdv in rdvs_demain:
            email = rdv.reservant.email if rdv.reservant else rdv.email_patient
            nom = rdv.reservant.get_full_name() if rdv.reservant else rdv.nom_patient
            print(f"  • {nom} ({email}) - {rdv.creneau.heure_debut} avec Dr. {rdv.creneau.medecin.user.get_full_name()}")
        return True
    else:
        print("\n❌ Aucun rendez-vous confirmé pour demain")
        return False

def creer_rdv_test():
    print("\n🔧 CRÉATION D'UN RENDEZ-VOUS DE TEST")
    print("=" * 50)
    
    try:
        # Récupérer le patient test
        patient = CustomUser.objects.get(email='patient@test.com')
        print(f"✅ Patient trouvé: {patient.get_full_name()}")
        
        # Récupérer un médecin
        medecin = Medecin.objects.first()
        if not medecin:
            print("❌ Aucun médecin trouvé")
            return False
            
        print(f"✅ Médecin trouvé: Dr. {medecin.user.get_full_name()}")
        
        # Date de demain
        demain = date.today() + timedelta(days=1)
        
        # Créer un créneau pour demain
        creneau, created = Creneau.objects.get_or_create(
            medecin=medecin,
            date=demain,
            heure_debut='10:00',
            defaults={
                'heure_fin': '10:30',
                'statut': 'Pris'
            }
        )
        
        if created:
            print("✅ Créneau créé pour demain 10:00")
        else:
            print("✅ Créneau existant utilisé")
        
        # Créer le rendez-vous
        rdv = RendezVous.objects.create(
            reservant=patient,
            creneau=creneau,
            statut='Confirmé',
            specialite='Test rappel automatique'
        )
        
        print("✅ Rendez-vous de test créé:")
        print(f"   Patient: {patient.get_full_name()} ({patient.email})")
        print(f"   Date: {demain.strftime('%d/%m/%Y')}")
        print(f"   Heure: 10:00")
        print(f"   Médecin: Dr. {medecin.user.get_full_name()}")
        print(f"   Service: {medecin.service.nom}")
        
        return True
        
    except CustomUser.DoesNotExist:
        print("❌ Patient test non trouvé (patient@test.com)")
        return False
    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
        return False

if __name__ == "__main__":
    # Vérifier d'abord s'il y a des rendez-vous
    if not verifier_rappels():
        # Si aucun, en créer un de test
        if creer_rdv_test():
            print("\n🔄 Nouvelle vérification...")
            verifier_rappels()
    
    print("\n🎯 POUR TESTER LES RAPPELS:")
    print("Exécutez: python manage.py rappel_rdv")
