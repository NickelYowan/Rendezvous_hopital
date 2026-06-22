#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import ServiceHospitalier, MotifConsultation, CustomUser

def create_data():
    print("Creating services...")
    services = [
        {'nom': 'Cardiologie', 'description': 'Service des maladies cardiaques'},
        {'nom': 'Pediatrie', 'description': 'Service des soins pediatriques'},
        {'nom': 'Radiologie', 'description': 'Service d\'imagerie medicale'},
        {'nom': 'Urgences', 'description': 'Service des urgences 24h/24'},
        {'nom': 'Laboratoire', 'description': 'Service d\'analyses medicales'}
    ]
    
    for service_data in services:
        service, created = ServiceHospitalier.objects.get_or_create(
            nom=service_data['nom'],
            defaults={'description': service_data['description']}
        )
        status = "Created" if created else "Exists"
        print(f"  Service {service_data['nom']}: {status}")
    
    print("Creating motifs...")
    motifs = [
        {'nom': 'Consultation generale', 'description': 'Consultation de routine'},
        {'nom': 'Urgence', 'description': 'Cas urgent necessitant une attention immediate'},
        {'nom': 'Controle post-operatoire', 'description': 'Suivi apres une intervention chirurgicale'},
        {'nom': 'Vaccination', 'description': 'Administration de vaccins'},
        {'nom': 'Analyse de sang', 'description': 'Prise de sang pour analyses'},
        {'nom': 'Radiographie', 'description': 'Examen radiologique'},
        {'nom': 'Echographie', 'description': 'Examen par ultrasons'},
        {'nom': 'Consultation specialisee', 'description': 'Consultation avec un specialiste'}
    ]
    
    for motif_data in motifs:
        motif, created = MotifConsultation.objects.get_or_create(
            nom=motif_data['nom'],
            defaults={'description': motif_data['description']}
        )
        status = "Created" if created else "Exists"
        print(f"  Motif {motif_data['nom']}: {status}")
    
    print(f"\nSummary:")
    print(f"  Services: {ServiceHospitalier.objects.count()}")
    print(f"  Motifs: {MotifConsultation.objects.count()}")
    print(f"  Users: {CustomUser.objects.count()}")
    print(f"  Admin user: admin@test.com / admin123")

if __name__ == "__main__":
    create_data()
