#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

def test_email():
    print("=== TEST ENVOI EMAIL ===")
    print(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
    print(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
    
    try:
        result = send_mail(
            subject='Test Email - Hopital Rendezvous',
            message='Ceci est un test d\'envoi d\'email depuis Django.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_HOST_USER],
            fail_silently=False,
        )
        print(f"✅ Email envoye avec succes! Resultat: {result}")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi: {e}")
        return False

if __name__ == "__main__":
    test_email()
