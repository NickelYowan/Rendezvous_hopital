from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rendezvous_hopital.views import (
    RendezVousViewSet, CreneauViewSet, NotificationViewSet,
    PaiementViewSet, TarifViewSet, ServiceHospitalierViewSet,
    MedecinViewSet, DocumentViewSet, UserViewSet, MotifConsultationViewSet,
    HistoriqueAdminViewSet,
    creneaux_disponibles, me, update_profil, google_login,
    dashboard_patient, dashboard_medecin, dashboard_agent,
    dashboard_caisse, dashboard_admin, historique, historique_tout_supprimer,
)

router = DefaultRouter()
router.register(r"rendezvous", RendezVousViewSet, basename="rendezvous")
router.register(r"creneaux", CreneauViewSet, basename="creneau")
router.register(r"notifications", NotificationViewSet, basename="notification")
router.register(r"paiements", PaiementViewSet, basename="paiement")
router.register(r"tarifs", TarifViewSet, basename="tarif")
router.register(r"services", ServiceHospitalierViewSet, basename="service")
router.register(r"medecins", MedecinViewSet, basename="medecin")
router.register(r"documents", DocumentViewSet, basename="document")
router.register(r"users", UserViewSet, basename="user")
router.register(r"motifs", MotifConsultationViewSet, basename="motif")
router.register(r"historique-admin", HistoriqueAdminViewSet, basename="historique-admin")

urlpatterns = [
    path("admin/", admin.site.urls),

    # API REST
    path("api/", include(router.urls)),
    path("api/creneaux-libres/", creneaux_disponibles),

    # Profil connecte
    path("api/me/", me),
    path("api/me/update/", update_profil),

    # Dashboards
    path("api/dashboard/patient/", dashboard_patient),
    path("api/dashboard/medecin/", dashboard_medecin),
    path("api/dashboard/agent/", dashboard_agent),
    path("api/dashboard/caisse/", dashboard_caisse),
    path("api/dashboard/admin/", dashboard_admin),

    # Historique
    path("api/historique/", historique),
    path("api/historique/tout_supprimer/", historique_tout_supprimer),

    # Auth dj-rest-auth
    path("auth/", include("dj_rest_auth.urls")),
    path("auth/registration/", include("dj_rest_auth.registration.urls")),
    path("auth/google/", google_login),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)