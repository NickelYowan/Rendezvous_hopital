from django.contrib import admin
from .models import (
    CustomUser, Patient, Agent, Admin,
    ServiceHospitalier, Medecin, RendezVous,
    Notification, Document, Creneau, Paiement
)

# ✅ Utilisateur personnalisé
@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("email", "is_staff", "is_active")  # ⚠️ username supprimé
    search_fields = ("email",)


# ✅ Patient
@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("username", "prenom", "nom", "date_naissance", "sexe", "telephone", "email")
    search_fields = ("username", "prenom", "nom", "telephone", "email")


# ✅ Agent
@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ("user", "poste")
    search_fields = ("user__email", "user__first_name", "user__last_name")  # ⚠️ remplacé username par email


# ✅ Admin
@admin.register(Admin)
class AdminAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    search_fields = ("user__email", "user__first_name", "user__last_name")


# ✅ Service hospitalier
@admin.register(ServiceHospitalier)
class ServiceHospitalierAdmin(admin.ModelAdmin):
    list_display = ("nom", "description")
    search_fields = ("nom",)


# ✅ Médecin
@admin.register(Medecin)
class MedecinAdmin(admin.ModelAdmin):
    list_display = ("user", "service", "biographie", "heure_debut", "heure_fin")
    search_fields = ("user__email", "user__first_name", "user__last_name", "service__nom")


# ✅ Document
@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "fichier", "description")
    search_fields = ("description",)


# ✅ Créneau
@admin.register(Creneau)
class CreneauAdmin(admin.ModelAdmin):
    list_display = ("medecin", "date", "heure_debut", "heure_fin", "statut")
    list_filter = ("medecin", "date", "statut")


# ✅ Rendez-vous
@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ("reservant", "nom_patient", "specialite", "creneau", "statut", "statut_paiement")
    search_fields = ("nom_patient", "reservant__email", "specialite")  # ⚠️ remplacé username par email
    list_filter = ("specialite", "creneau", "statut", "statut_paiement")


# ✅ Notification
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("patient", "message", "date", "lu")
    search_fields = ("patient__username", "message")  # ✅ patient a bien un champ username
    list_filter = ("lu", "date")


# ✅ Paiement (Caisse)
@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ("rendezvous", "montant", "mode", "date", "statut")
    search_fields = ("rendezvous__nom_patient", "mode")
    list_filter = ("mode", "statut", "date")
