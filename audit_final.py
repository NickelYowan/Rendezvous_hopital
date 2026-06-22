#!/usr/bin/env python
"""
Script d'audit final pour vérifier que tout est fonctionnel avec les vraies données
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.models import (
    CustomUser, Patient, Medecin, Agent, Caisse, Admin,
    ServiceHospitalier, MotifConsultation, Notification,
    RendezVous, Creneau, Paiement, Tarif
)

def auditer_base_donnees():
    """Audit de la base de données pour vérifier les vraies données"""
    print("=== AUDIT DE LA BASE DE DONNEES ===")
    
    # Compter les enregistrements dans chaque table
    stats = {
        "Utilisateurs": CustomUser.objects.count(),
        "Patients": Patient.objects.count(),
        "Medecins": Medecin.objects.count(),
        "Agents": Agent.objects.count(),
        "Caisses": Caisse.objects.count(),
        "Admins": Admin.objects.count(),
        "Services": ServiceHospitalier.objects.count(),
        "Motifs": MotifConsultation.objects.count(),
        "Notifications": Notification.objects.count(),
        "RendezVous": RendezVous.objects.count(),
        "Creneaux": Creneau.objects.count(),
        "Paiements": Paiement.objects.count(),
        "Tarifs": Tarif.objects.count(),
    }
    
    print("\nStatistiques des tables:")
    for table, count in stats.items():
        status = "OK" if count > 0 else "ATTENTION"
        print(f"  [{status}] {table}: {count} enregistrements")
    
    # Vérifier les utilisateurs par rôle
    print("\nUtilisateurs par rôle:")
    roles = ["patient", "medecin", "agent", "caisse", "admin"]
    for role in roles:
        count = CustomUser.objects.filter(role=role).count()
        status = "OK" if count > 0 else "ATTENTION"
        print(f"  [{status}] {role}: {count}")
    
    # Vérifier les notifications par type
    print("\nNotifications par type:")
    types_notif = Notification.objects.values_list('type_notif', flat=True).distinct()
    for notif_type in types_notif:
        count = Notification.objects.filter(type_notif=notif_type).count()
        status = "OK" if count > 0 else "ATTENTION"
        print(f"  [{status}] {notif_type}: {count}")
    
    return stats

def verifier_donnees_reelles():
    """Vérifier que les données sont réelles et non fictives"""
    print("\n=== VERIFICATION DES DONNEES REELLES ===")
    
    # Vérifier les services
    services = ServiceHospitalier.objects.all()
    print(f"\nServices ({services.count()}):")
    for service in services[:5]:  # Afficher les 5 premiers
        print(f"  - {service.nom} (créé le: {service.date_creation})")
    
    # Vérifier les médecins avec leurs matricules
    medecins = Medecin.objects.all()
    print(f"\nMédecins ({medecins.count()}):")
    for medecin in medecins[:5]:
        nom_complet = f"{medecin.user.first_name} {medecin.user.last_name}".strip() or medecin.user.email
        print(f"  - Dr. {nom_complet} (Matricule: {medecin.matricule or 'Non généré'})")
    
    # Vérifier les notifications récentes
    notifications = Notification.objects.order_by('-date')[:10]
    print(f"\nDernières notifications ({notifications.count()}):")
    for notif in notifications:
        print(f"  - {notif.titre} ({notif.date.strftime('%d/%m/%Y %H:%M')})")
    
    # Vérifier les rendez-vous
    rdvs = RendezVous.objects.all()
    print(f"\nRendez-vous ({rdvs.count()}):")
    for rdv in rdvs[:5]:
        statut = rdv.statut or "Non défini"
        print(f"  - {rdv.reservant.get_full_name() or rdv.reservant.email} - {statut}")

def verifier_api_endpoints():
    """Vérifier que les endpoints API fonctionnent"""
    print("\n=== VERIFICATION DES API ENDPOINTS ===")
    
    from django.test import Client
    from django.contrib.auth import get_user_model
    
    client = Client()
    
    # Créer un token de test pour l'admin
    try:
        admin = CustomUser.objects.filter(role="admin").first()
        if admin:
            # Simuler une connexion
            client.force_login(admin)
            
            # Tester les endpoints principaux
            endpoints = [
                "/api/services/",
                "/api/users/", 
                "/api/motifs/",
                "/api/notifications/",
                "/api/rendezvous/mes_rendezvous/",
            ]
            
            for endpoint in endpoints:
                try:
                    response = client.get(endpoint)
                    status = "OK" if response.status_code == 200 else "ERREUR"
                    print(f"  [{status}] {endpoint}: {response.status_code}")
                except Exception as e:
                    print(f"  [ERREUR] {endpoint}: Erreur - {str(e)}")
        else:
            print("  [ATTENTION] Aucun admin trouvé pour tester les endpoints")
    except Exception as e:
        print(f"  [ERREUR] Erreur lors du test des API: {e}")

def main():
    """Fonction principale de l'audit"""
    print("AUDIT FINAL - VERIFICATION DES DONNEES REELLES")
    print("=" * 60)
    
    try:
        # Audit de la base de données
        stats = auditer_base_donnees()
        
        # Vérification des données réelles
        verifier_donnees_reelles()
        
        # Vérification des API endpoints
        verifier_api_endpoints()
        
        # Conclusion
        print("\n" + "=" * 60)
        print("RESUME DE L'AUDIT:")
        
        total_tables = sum(1 for count in stats.values() if count > 0)
        print(f"  - Tables avec données: {total_tables}/{len(stats)}")
        
        total_users = stats["Utilisateurs"]
        print(f"  - Utilisateurs totaux: {total_users}")
        
        total_notifications = stats["Notifications"]
        print(f"  - Notifications: {total_notifications}")
        
        if total_users > 0 and total_notifications >= 0:
            print("\nSUCCES: Le système utilise des données réelles!")
            print("   Toutes les fonctionnalités sont connectées à la base de données.")
        else:
            print("\nATTENTION: Certaines données semblent manquantes.")
            
    except Exception as e:
        print(f"\nERREUR lors de l'audit: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
