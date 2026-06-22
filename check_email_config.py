#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from django.conf import settings

def check_config():
    print("=== VERIFICATION CONFIGURATION EMAIL ===")
    print(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"EMAIL_HOST: {settings.EMAIL_HOST}")
    print(f"EMAIL_PORT: {settings.EMAIL_PORT}")
    print(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
    print(f"EMAIL_HOST_PASSWORD: {'***CONFIGURE***' if not settings.EMAIL_HOST_PASSWORD else '***SET***'}")
    print(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
    
    if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
        print("\n!!! ATTENTION : Configuration SMTP incomplete !!!")
        print("Veuillez creer un fichier .env avec:")
        print("EMAIL_HOST_USER=votre-email@gmail.com")
        print("EMAIL_HOST_PASSWORD=votre-mot-de-passe-application")
        return False
    
    print("\n=== Configuration SMTP OK ===")
    return True

def test_send_email():
    print("\n=== TEST ENVOI EMAIL ===")
    from django.core.mail import send_mail
    
    try:
        result = send_mail(
            subject="Test Email - Hopital Rendezvous",
            message="Ceci est un test d'envoi d'email depuis le backend.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_HOST_USER],  # Envoyer à soi-même pour tester
            fail_silently=False,
        )
        print(f"Email envoye avec succes! Resultat: {result}")
        return True
    except Exception as e:
        print(f"ERREUR lors de l'envoi: {e}")
        print("\n=== SOLUTIONS POSSIBLES ===")
        print("1. Pour Gmail: activez la verification en 2 etapes")
        print("2. Generez un mot de passe d'application")
        print("3. Utilisez ce mot de passe dans EMAIL_HOST_PASSWORD")
        print("4. Verifiez que EMAIL_HOST_USER est correct")
        return False

if __name__ == "__main__":
    if check_config():
        test_send_email()
