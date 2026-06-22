#!/usr/bin/env python
"""
Script de test pour créer des notifications admin
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import Notification, CustomUser

def creer_notifications_test():
    """Crée des notifications de test pour les admins"""
    print("Creation de notifications de test pour les admins...")
    
    # Trouver les admins
    admins = CustomUser.objects.filter(role="admin", is_active=True)
    
    if not admins.exists():
        print("Aucun admin trouve. Creation d'un admin de test...")
        admin = CustomUser.objects.create_user(
            email="admin@test.com",
            password="admin123",
            first_name="Admin",
            last_name="Test",
            role="admin",
            is_active=True
        )
        admins = [admin]
    
    print(f"{admins.count()} admin(s) trouve(s)")
    
    # Types de notifications admin à créer
    notifications_test = [
        {
            "titre": "Nouveau Médecin créé",
            "message": "Un nouveau compte Médecin a été créé pour Dr. Marie Koffi (marie.koffi@hopital.ci). Matricule: CAR-2024-001.",
            "type_notif": "compte_cree",
            "action_label": "Voir les utilisateurs",
            "action_lien": "/admin"
        },
        {
            "titre": "Nouveau service créé",
            "message": "Un nouveau service hospitalier 'Cardiologie' a été créé avec succès.",
            "type_notif": "service_cree",
            "action_label": "Voir les services",
            "action_lien": "/admin"
        },
        {
            "titre": "Alerte capacité",
            "message": "Le service Pédiatrie atteint 90% de sa capacité aujourd'hui.",
            "type_notif": "alerte_capacite",
            "action_label": "Voir le dashboard",
            "action_lien": "/dashboard"
        },
        {
            "titre": "Rapport hebdomadaire",
            "message": "Le rapport hebdomadaire est disponible. 15 rendez-vous créés cette semaine.",
            "type_notif": "rapport_hebdo",
            "action_label": "Voir le rapport",
            "action_lien": "/reports"
        },
        {
            "titre": "Sécurité",
            "message": "Tentative de connexion suspectée détectée sur le compte agent@hopital.ci.",
            "type_notif": "securite",
            "action_label": "Voir les logs",
            "action_lien": "/security"
        }
    ]
    
    # Créer les notifications pour chaque admin
    for admin in admins:
        print(f"Creation des notifications pour {admin.email}...")
        
        for notif_data in notifications_test:
            notification = Notification.objects.create(
                destinataire=admin,
                titre=notif_data["titre"],
                message=notif_data["message"],
                type_notif=notif_data["type_notif"],
                action_label=notif_data["action_label"],
                action_lien=notif_data["action_lien"],
                lu=False  # Non lue par défaut
            )
            print(f"  Notification creee: {notification.titre}")
    
    # Afficher le résumé
    total_notifications = Notification.objects.filter(
        destinataire__role="admin"
    ).count()
    
    print(f"\nResume:")
    print(f"  - Admins: {admins.count()}")
    print(f"  - Notifications totales: {total_notifications}")
    print(f"  - Types crees: {len(notifications_test)}")
    
    print(f"\nTest termine ! Les notifications sont disponibles dans l'interface admin.")

if __name__ == "__main__":
    try:
        creer_notifications_test()
    except Exception as e:
        print(f"Erreur: {e}")
        sys.exit(1)
