#!/usr/bin/env python
"""
Script de test pour l'envoi d'email
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from rendezvous_hopital.utils import generate_random_password, send_credentials_email, send_welcome_email

def test_password_generation():
    """Test la génération de mot de passe"""
    print("🔑 Test de génération de mot de passe...")
    password = generate_random_password()
    print(f"Mot de passe généré : {password}")
    print(f"Longueur : {len(password)}")
    print("✅ Génération de mot de passe réussie\n")

def test_credentials_email():
    """Test l'envoi d'email avec identifiants"""
    print("📧 Test d'envoi d'email avec identifiants...")
    
    # Remplacez par votre email de test
    test_email = "votre-email@test.com"
    test_name = "Utilisateur Test"
    test_password = "TestPassword123!"
    test_role = "medecin"
    
    success, message = send_credentials_email(
        user_email=test_email,
        user_name=test_name,
        password=test_password,
        role=test_role
    )
    
    if success:
        print(f"✅ Email envoyé avec succès à {test_email}")
    else:
        print(f"❌ Erreur lors de l'envoi : {message}")
    print()

def test_welcome_email():
    """Test l'envoi d'email de bienvenue"""
    print("👋 Test d'envoi d'email de bienvenue...")
    
    # Remplacez par votre email de test
    test_email = "votre-email@test.com"
    test_name = "Patient Test"
    
    success, message = send_welcome_email(
        user_email=test_email,
        user_name=test_name
    )
    
    if success:
        print(f"✅ Email de bienvenue envoyé avec succès à {test_email}")
    else:
        print(f"❌ Erreur lors de l'envoi : {message}")
    print()

def check_email_settings():
    """Vérifie la configuration email"""
    print("⚙️  Vérification de la configuration email...")
    from django.conf import settings
    
    print(f"EMAIL_BACKEND : {settings.EMAIL_BACKEND}")
    print(f"EMAIL_HOST : {settings.EMAIL_HOST}")
    print(f"EMAIL_PORT : {settings.EMAIL_PORT}")
    print(f"EMAIL_USE_TLS : {settings.EMAIL_USE_TLS}")
    print(f"EMAIL_HOST_USER : {'***' + settings.EMAIL_HOST_USER[-10:] if settings.EMAIL_HOST_USER else 'Non configuré'}")
    print(f"DEFAULT_FROM_EMAIL : {settings.DEFAULT_FROM_EMAIL}")
    
    if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
        print("⚠️  ATTENTION : EMAIL_HOST_USER ou EMAIL_HOST_PASSWORD n'est pas configuré")
        print("   Veuillez créer un fichier .env avec ces variables :\n")
        print("   EMAIL_HOST_USER=votre-email@gmail.com")
        print("   EMAIL_HOST_PASSWORD=votre-mot-de-passe-app")
        print("\n   Pour Gmail, utilisez un 'mot de passe d'application' :\n")
        print("   1. Activez la vérification en 2 étapes")
        print("   2. Allez dans : Compte Google → Sécurité → Mots de passe des applications")
        print("   3. Générez un mot de passe pour 'Cet application'")
        print("   4. Utilisez ce mot de passe dans EMAIL_HOST_PASSWORD")
        return False
    
    print("✅ Configuration email semble correcte\n")
    return True

if __name__ == "__main__":
    print("🚀 DÉMARRAGE DES TESTS D'EMAIL\n")
    
    # Vérifier la configuration
    if not check_email_settings():
        print("❌ Configurez les variables email avant de continuer")
        exit(1)
    
    # Tester la génération de mot de passe
    test_password_generation()
    
    # Tester l'envoi d'email (décommentez pour tester)
    # test_credentials_email()
    # test_welcome_email()
    
    print("🏁 TESTS TERMINÉS")
    print("\n📝 Pour tester l'envoi réel d'email :")
    print("1. Configurez vos variables dans .env")
    print("2. Modifiez 'votre-email@test.com' dans les fonctions de test")
    print("3. Décommentez les appels de fonction")
    print("4. Relancez le script")
