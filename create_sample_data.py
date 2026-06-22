#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import CustomUser, Service, MotifConsultation

def create_sample_data():
    print("=== CREATION DES DONNEES DE BASE ===")
    
    # Créer les services
    services_data = [
        {"nom": "Cardiologie", "description": "Service des maladies cardiaques"},
        {"nom": "Pédiatrie", "description": "Service des soins pédiatriques"},
        {"nom": "Radiologie", "description": "Service d'imagerie médicale"},
        {"nom": "Urgences", "description": "Service des urgences 24h/24"},
        {"nom": "Laboratoire", "description": "Service d'analyses médicales"},
    ]
    
    print("Création des services...")
    for service_data in services_data:
        service, created = Service.objects.get_or_create(
            nom=service_data["nom"],
            defaults={"description": service_data["description"]}
        )
        if created:
            print(f"  ✅ Service créé: {service.nom}")
        else:
            print(f"  ⚠️ Service existant: {service.nom}")
    
    # Créer les utilisateurs de base
    users_data = [
        {
            "email": "medecin@test.com",
            "password": "password123",
            "first_name": "Dr. Marie",
            "last_name": "Dupont",
            "role": "medecin",
            "service": "Cardiologie"
        },
        {
            "email": "agent@test.com",
            "password": "password123",
            "first_name": "Jean",
            "last_name": "Martin",
            "role": "agent",
            "poste": "Accueil principal"
        },
        {
            "email": "caisse@test.com",
            "password": "password123",
            "first_name": "Sophie",
            "last_name": "Bernard",
            "role": "caisse",
            "poste": "Caisse principale"
        },
        {
            "email": "patient@test.com",
            "password": "password123",
            "first_name": "Pierre",
            "last_name": "Durand",
            "role": "patient"
        },
    ]
    
    print("\nCréation des utilisateurs...")
    for user_data in users_data:
        # Vérifier si l'utilisateur existe déjà
        existing_user = CustomUser.objects.filter(email=user_data["email"]).first()
        if existing_user:
            print(f"  ⚠️ Utilisateur existant: {user_data['email']}")
            continue
        
        # Créer l'utilisateur
        user = CustomUser.objects.create_user(
            email=user_data["email"],
            password=user_data["password"],
            first_name=user_data["first_name"],
            last_name=user_data["last_name"],
            role=user_data["role"]
        )
        
        # Créer le profil associé selon le rôle
        if user_data["role"] == "medecin":
            service = Service.objects.get(nom=user_data["service"])
            from rendezvous_hopital.models import Medecin
            Medecin.objects.create(
                user=user,
                specialite="Cardiologue",
                service=service
            )
            print(f"  ✅ Médecin créé: {user.email}")
            
        elif user_data["role"] == "agent":
            from rendezvous_hopital.models import Agent
            Agent.objects.create(
                user=user,
                poste=user_data["poste"]
            )
            print(f"  ✅ Agent créé: {user.email}")
            
        elif user_data["role"] == "caisse":
            from rendezvous_hopital.models import Caisse
            Caisse.objects.create(
                user=user,
                poste=user_data["poste"]
            )
            print(f"  ✅ Caisse créé: {user.email}")
            
        elif user_data["role"] == "patient":
            from rendezvous_hopital.models import Patient
            Patient.objects.create(
                user=user,
                username=f"{user.first_name} {user.last_name}"
            )
            print(f"  ✅ Patient créé: {user.email}")
    
    # Créer les motifs de consultation
    motifs_data = [
        {"nom": "Consultation générale", "description": "Consultation de routine"},
        {"nom": "Urgence", "description": "Cas urgent nécessitant une attention immédiate"},
        {"nom": "Contrôle post-opératoire", "description": "Suivi après une intervention chirurgicale"},
        {"nom": "Vaccination", "description": "Administration de vaccins"},
        {"nom": "Analyse de sang", "description": "Prise de sang pour analyses"},
        {"nom": "Radiographie", "description": "Examen radiologique"},
        {"nom": "Échographie", "description": "Examen par ultrasons"},
        {"nom": "Consultation spécialisée", "description": "Consultation avec un spécialiste"},
    ]
    
    print("\nCréation des motifs de consultation...")
    for motif_data in motifs_data:
        motif, created = MotifConsultation.objects.get_or_create(
            nom=motif_data["nom"],
            defaults={"description": motif_data["description"]}
        )
        if created:
            print(f"  ✅ Motif créé: {motif.nom}")
        else:
            print(f"  ⚠️ Motif existant: {motif.nom}")
    
    print("\n=== RÉCAPITULATIF ===")
    print(f"Services: {Service.objects.count()}")
    print(f"Utilisateurs: {CustomUser.objects.count()}")
    print(f"Motifs: {MotifConsultation.objects.count()}")
    print("\n✅ Données de base créées avec succès!")
    
    print("\n=== IDENTIFIANTS POUR TESTS ===")
    print("Admin: admin@test.com / admin123")
    print("Médecin: medecin@test.com / password123")
    print("Agent: agent@test.com / password123")
    print("Caisse: caisse@test.com / password123")
    print("Patient: patient@test.com / password123")

if __name__ == "__main__":
    create_sample_data()
