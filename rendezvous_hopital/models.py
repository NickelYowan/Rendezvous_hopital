from django.db import models
from django.contrib.auth.models import AbstractUser

# ✅ Utilisateur personnalisé avec email unique
class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.username


# ✅ Patient avec toutes les infos personnelles
class Patient(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    prenom = models.CharField(max_length=100, null=True, blank=True)
    nom = models.CharField(max_length=100, null=True, blank=True)
    date_naissance = models.DateField(null=True, blank=True)
    SEXE_CHOICES = [
        ("M", "Homme"),
        ("F", "Femme"),
    ]
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES, null=True, blank=True)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    telephone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)

    def __str__(self):
        return f"{self.prenom or ''} {self.nom or ''}".strip()




class Agent(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    service = models.CharField(max_length=100, default="Guichet Unique")

    def __str__(self):
        return f"Agent {self.user.get_full_name()}"


class Admin(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, default="Superviseur")

    def __str__(self):
        return f"Admin {self.user.username}"


class ServiceHospitalier(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.nom


class Medecin(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    service = models.ForeignKey(ServiceHospitalier, on_delete=models.CASCADE)
    biographie = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to="medecins/", blank=True, null=True)
    heure_debut = models.TimeField(default="08:00")
    heure_fin = models.TimeField(default="17:00")

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} ({self.service.nom})"


# ✅ Table des créneaux pour gérer les disponibilités
class Creneau(models.Model):
    STATUT_CHOICES = [
        ("Libre", "Libre"),
        ("Réservé", "Réservé"),
        ("Annulé", "Annulé"),
    ]

    medecin = models.ForeignKey(Medecin, on_delete=models.CASCADE)
    date = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default="Libre")

    def __str__(self):
        return f"{self.medecin} - {self.date} {self.heure_debut}-{self.heure_fin} [{self.statut}]"


class Document(models.Model):
    fichier = models.FileField(upload_to="documents/")
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Document {self.id}"


# ✅ Rendez-vous avec cohérence totale
class RendezVous(models.Model):
    STATUT_CHOICES = [
        ("En cours", "En cours"),
        ("Payé", "Payé"),
        ("Présent", "Présent"),
        ("Annulé", "Annulé"),
        ("Terminé", "Terminé"),
        ("En cours de traitement", "En cours de traitement"),
        ("Créneau indisponible", "Créneau indisponible"),
    ]

    MOTIF_CHOICES = [
        ("Consultation", "Consultation"),
        ("Examens", "Examens"),
        ("Documents administratifs", "Documents administratifs"),
        ("Soins", "Soins"),
        ("Suivi", "Suivi"),
        ("Autre", "Autre"),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    motif = models.CharField(max_length=50, choices=MOTIF_CHOICES, default="Consultation")
    specialite = models.CharField(max_length=255, blank=True, null=True)
    creneau = models.ForeignKey(Creneau, on_delete=models.SET_NULL, null=True, blank=True)
    symptomes = models.TextField(blank=True, null=True)
    commentaire = models.TextField(blank=True, null=True)
    document = models.FileField(upload_to="documents/", blank=True, null=True)

    statut = models.CharField(max_length=30, choices=STATUT_CHOICES, default="En cours")

    def __str__(self):
        return f"Rendez-vous de {self.patient} ({self.specialite}) [{self.statut}]"


class Notification(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    message = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification pour {self.patient or 'Inconnu'}"
