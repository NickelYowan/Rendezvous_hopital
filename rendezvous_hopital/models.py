from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L email est obligatoire")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser doit avoir is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser doit avoir is_superuser=True.")
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    username = None
    email = models.EmailField(unique=True)

    ROLE_CHOICES = [
        ("patient", "Patient"),
        ("medecin", "Medecin"),
        ("agent", "Agent"),
        ("caisse", "Caisse"),
        ("admin", "Administrateur"),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="patient")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return f"{self.email} ({self.role})"


class Patient(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    username = models.CharField(max_length=150, unique=True)
    prenom = models.CharField(max_length=100, null=True, blank=True)
    nom = models.CharField(max_length=100, null=True, blank=True)
    date_naissance = models.DateField(null=True, blank=True)
    SEXE_CHOICES = [("M", "Homme"), ("F", "Femme")]
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES, null=True, blank=True)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    telephone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    groupe_sanguin = models.CharField(max_length=5, blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    antecedents = models.TextField(blank=True, null=True)
    contact_urgence = models.CharField(max_length=255, blank=True, null=True)
    photo = models.ImageField(upload_to="patients/", blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.user.email})"


@receiver(post_save, sender=CustomUser)
def create_patient_profile(sender, instance, created, **kwargs):
    if created and instance.role == "patient":
        if not Patient.objects.filter(user=instance).exists():
            Patient.objects.create(user=instance, username=f"user_{instance.id}")


class Agent(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    nom_complet = models.CharField(max_length=150, blank=True, null=True)
    poste = models.CharField(max_length=100, default="Agent d accueil")
    matricule = models.CharField(max_length=50, blank=True, null=True)
    grade = models.CharField(max_length=100, blank=True, null=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    photo = models.ImageField(upload_to="agents/", blank=True, null=True)
    date_embauche = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Agent {self.nom_complet or self.user.email}"


class Caisse(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    nom_complet = models.CharField(max_length=150, blank=True, null=True)
    poste = models.CharField(max_length=100, default="Caissier")
    matricule = models.CharField(max_length=50, blank=True, null=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    photo = models.ImageField(upload_to="caisse/", blank=True, null=True)
    date_embauche = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Caisse {self.nom_complet or self.user.email}"


class Admin(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    role = models.CharField(max_length=50, default="Superviseur")

    def __str__(self):
        return f"Admin {self.user.email}"


class ServiceHospitalier(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.nom


class Tarif(models.Model):
    CATEGORIE_CHOICES = [
        ("Consultation", "Consultation"),
        ("Specialite", "Specialite"),
        ("Examens", "Examens"),
        ("Chirurgie", "Chirurgie"),
        ("Urgence", "Urgence"),
        ("Autre", "Autre"),
    ]
    service = models.CharField(max_length=100, unique=True)
    montant = models.PositiveIntegerField()
    categorie = models.CharField(max_length=50, choices=CATEGORIE_CHOICES, default="Specialite")

    def __str__(self):
        return f"{self.service} - {self.montant} FCFA"


class Medecin(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    service = models.ForeignKey(ServiceHospitalier, on_delete=models.CASCADE)
    biographie = models.TextField(blank=True, null=True)
    photo = models.ImageField(upload_to="medecins/", blank=True, null=True)
    heure_debut = models.TimeField(default="08:00")
    heure_fin = models.TimeField(default="17:00")
    duree_consultation = models.CharField(max_length=10, default="30 min")
    grade = models.CharField(max_length=100, blank=True, null=True)
    matricule = models.CharField(max_length=50, blank=True, null=True)
    date_embauche = models.DateField(null=True, blank=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    bureau = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} ({self.service.nom})"


class HoraireMedecin(models.Model):
    JOURS = [
        ("lundi", "Lundi"), ("mardi", "Mardi"), ("mercredi", "Mercredi"),
        ("jeudi", "Jeudi"), ("vendredi", "Vendredi"), ("samedi", "Samedi"),
    ]
    medecin = models.ForeignKey(Medecin, on_delete=models.CASCADE, related_name="horaires")
    jour = models.CharField(max_length=10, choices=JOURS)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    actif = models.BooleanField(default=True)

    class Meta:
        unique_together = ("medecin", "jour")

    def __str__(self):
        return f"{self.medecin} - {self.jour} {self.heure_debut}-{self.heure_fin}"


class Creneau(models.Model):
    STATUT_CHOICES = [("Libre", "Libre"), ("Reserve", "Reserve"), ("Annule", "Annule")]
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


class MotifConsultation(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateField(auto_now_add=True)
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Motif de consultation"
        verbose_name_plural = "Motifs de consultation"
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class RendezVous(models.Model):
    STATUT_CHOICES = [
        ("Confirme", "Confirme"),
        ("En cours", "En cours"),
        ("Paye", "Paye"),
        ("Present", "Present"),
        ("En cours de consultation", "En cours de consultation"),
        ("Annule", "Annule"),
        ("Termine", "Termine"),
        ("En cours de traitement", "En cours de traitement"),
        ("Creneau indisponible", "Creneau indisponible"),
    ]

    
    TYPE_RDV_CHOICES = [
        ("normal", "Normal"),
        ("continuation", "Continuation"),
        ("auto", "Attribution automatique"),
        ("passation", "Passation externe"),
    ]

    reservant = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name="rendezvous_reserves")
    medecin = models.ForeignKey(Medecin, on_delete=models.SET_NULL, null=True, blank=True, related_name="rendezvous")
    nom_patient = models.CharField(max_length=100, null=True, blank=True)
    date_naissance_patient = models.DateField(null=True, blank=True)
    sexe_patient = models.CharField(max_length=1, choices=[("M", "Homme"), ("F", "Femme")], null=True, blank=True)
    adresse_patient = models.CharField(max_length=255, blank=True, null=True)
    telephone_patient = models.CharField(max_length=20, blank=True, null=True)
    email_patient = models.EmailField(blank=True, null=True)

    motif = models.ForeignKey(MotifConsultation, on_delete=models.SET_NULL, null=True, blank=True, related_name="rendezvous")
    specialite = models.CharField(max_length=255, blank=True, null=True)
    creneau = models.ForeignKey(Creneau, on_delete=models.SET_NULL, null=True, blank=True)
    date_proposee = models.DateField(null=True, blank=True)
    heure_proposee = models.TimeField(null=True, blank=True)
    symptomes = models.TextField(blank=True, null=True)
    commentaire = models.TextField(blank=True, null=True)
    document = models.FileField(upload_to="documents/", blank=True, null=True)

    type_rdv = models.CharField(max_length=20, choices=TYPE_RDV_CHOICES, default="normal")
    pris_par_medecin = models.BooleanField(default=False)
    medecin_continue = models.CharField(max_length=5, blank=True, null=True)
    service_accueil = models.CharField(max_length=100, blank=True, null=True)
    motif_passation = models.TextField(blank=True, null=True)

    statut = models.CharField(max_length=30, choices=STATUT_CHOICES, default="En cours")
    statut_paiement = models.CharField(max_length=20, choices=[("Non paye", "Non paye"), ("Paye", "Paye")], default="Non paye")
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"RDV {self.nom_patient} ({self.specialite}) [{self.statut}]"


class Notification(models.Model):
    TYPE_CHOICES = [
        ("rdv_confirme", "RDV confirme"),
        ("rappel", "Rappel"),
        ("presence_validee", "Presence validee"),
        ("paiement", "Paiement"),
        ("creneau_valide", "Creneau valide"),
        ("creneau_refuse", "Creneau refuse"),
        ("passation", "Passation"),
        ("consultation_terminee", "Consultation terminee"),
        ("systeme", "Systeme"),
    ]
    destinataire = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications")
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    titre = models.CharField(max_length=200, blank=True, default="")
    message = models.TextField()
    type_notif = models.CharField(max_length=30, choices=TYPE_CHOICES, default="systeme")
    action_label = models.CharField(max_length=100, blank=True, null=True)
    action_lien = models.CharField(max_length=200, blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"Notif [{self.type_notif}] pour {self.destinataire or self.patient or 'Inconnu'}"


class Paiement(models.Model):
    rendezvous = models.OneToOneField(RendezVous, on_delete=models.CASCADE, related_name="paiement")
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    mode = models.CharField(max_length=50, choices=[("Cash", "Cash"), ("Carte", "Carte"), ("MobileMoney", "MobileMoney")])
    date = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=[("Non paye", "Non paye"), ("Paye", "Paye")], default="Non paye")

    def __str__(self):
        return f"Paiement {self.rendezvous.nom_patient} - {self.montant} ({self.mode})"