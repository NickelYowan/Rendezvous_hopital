from django.contrib import admin
from .models import (
    CustomUser, Patient, Agent, Admin,
    ServiceHospitalier, Medecin, RendezVous,
    Notification, Document, Creneau
)

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "is_staff", "is_active")
    search_fields = ("username", "email")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("prenom", "nom", "date_naissance", "sexe", "telephone", "email")
    search_fields = ("prenom", "nom", "telephone", "email")


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ("user", "service")
    search_fields = ("user__username", "user__first_name", "user__last_name")


@admin.register(Admin)
class AdminAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    search_fields = ("user__username", "user__first_name", "user__last_name")


@admin.register(ServiceHospitalier)
class ServiceHospitalierAdmin(admin.ModelAdmin):
    list_display = ("nom", "description")
    search_fields = ("nom",)


@admin.register(Medecin)
class MedecinAdmin(admin.ModelAdmin):
    list_display = ("user", "service", "biographie", "heure_debut", "heure_fin")
    search_fields = ("user__username", "user__first_name", "user__last_name", "service__nom")


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "fichier", "description")
    search_fields = ("description",)


@admin.register(Creneau)
class CreneauAdmin(admin.ModelAdmin):
    list_display = ("medecin", "date", "heure_debut", "heure_fin", "statut")
    list_filter = ("medecin", "date", "statut")


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ("patient", "motif", "specialite", "creneau", "statut")
    search_fields = ("patient__prenom", "patient__nom", "motif", "specialite")
    list_filter = ("specialite", "creneau", "statut")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("patient", "message", "date", "lu")
    search_fields = ("patient__user__username", "message")
    list_filter = ("lu", "date")
