"""
Utils pour l'application Rendez-vous Hôpital
"""
import random
import string
from django.core.mail import send_mail
from django.conf import settings


def generate_random_password(length=12):
    """
    Génère un mot de passe aléatoire sécurisé
    """
    # Caractères possibles
    lowercase = string.ascii_lowercase
    uppercase = string.ascii_uppercase
    digits = string.digits
    special = "!@#$%^&*"
    
    # S'assurer qu'il y a au moins un caractère de chaque type
    password = [
        random.choice(lowercase),
        random.choice(uppercase),
        random.choice(digits),
        random.choice(special)
    ]
    
    # Remplir le reste avec des caractères aléatoires
    all_chars = lowercase + uppercase + digits + special
    for _ in range(length - 4):
        password.append(random.choice(all_chars))
    
    # Mélanger le mot de passe
    random.shuffle(password)
    return ''.join(password)


def send_credentials_email(user_email, user_name, password, role):
    """
    Envoie un email avec les identifiants de connexion
    
    Args:
        user_email: Email de l'utilisateur
        user_name: Nom complet de l'utilisateur
        password: Mot de passe généré
        role: Rôle de l'utilisateur
    """
    subject = f"Activation de votre compte - {user_name} - Hôpital Rendezvous"
    
    # URL du frontend (à adapter selon votre configuration)
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
    
    message = f"""Cher {user_name},

Nous sommes ravis de vous informer que votre compte professionnel a été activé au sein de notre établissement.

IDENTIFIANTS DE CONNEXION
=========================
Email : {user_email}
Mot de passe : {password}
Rôle : {role.title()}

ACCÈS À VOTRE ESPACE
====================
{frontend_url}

INSTRUCTIONS IMPORTANTES
========================
1. Connectez-vous dès réception de cet email
2. Modifiez votre mot de passe lors de votre première connexion
3. Gardez vos identifiants confidentiels

ASSISTANCE
==========
Pour toute assistance technique, contactez notre équipe administrative.

Cordialement,
L'équipe de direction
Hôpital Rendezvous
Service des Systèmes d'Information
"""
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
        return True, "Email envoyé avec succès"
    except Exception as e:
        return False, f"Erreur lors de l'envoi de l'email: {str(e)}"


def send_welcome_email(user_email, user_name):
    """
    Envoie un email de bienvenue aux patients qui s'inscrivent eux-mêmes
    """
    subject = "Bienvenue à l'Hôpital Rendezvous"
    
    frontend_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
    
    message = f"""
Bonjour {user_name},

Bienvenue à l'Hôpital Rendezvous !

Votre compte a été créé avec succès. Vous pouvez maintenant :
📅 Prendre rendez-vous en ligne
👋 Consulter vos rendez-vous
📋 Gérer vos informations personnelles

🔗 Accéder à votre espace : {frontend_url}

Si vous avez des questions, n'hésitez pas à nous contacter.

Cordialement,
L'équipe de l'Hôpital Rendezvous
"""
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=False,
        )
        return True, "Email de bienvenue envoyé"
    except Exception as e:
        return False, f"Erreur lors de l'envoi de l'email: {str(e)}"
