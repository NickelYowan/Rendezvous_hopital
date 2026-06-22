from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from django.core.mail import send_mail
from django.utils.timezone import now
from django.db.models import Count, Sum, Q
from datetime import timedelta, date
import logging
import requests

from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token

from .models import (
    CustomUser, Patient, Agent, Caisse, Admin,
    Medecin, HoraireMedecin, ServiceHospitalier, Tarif,
    RendezVous, Document, Notification, Creneau, Paiement,
    MotifConsultation
)
from .serializers import (
    UserSerializer, PatientSerializer, AgentSerializer, CaisseSerializer,
    MedecinSerializer, HoraireMedecinSerializer, ServiceHospitalierSerializer, TarifSerializer,
    RendezVousSerializer, DocumentSerializer, NotificationSerializer,
    CreneauSerializer, PaiementSerializer, MotifConsultationSerializer
)

logger = logging.getLogger(__name__)


def notifier(user, titre, message, type_notif, action_label=None, action_lien=None, patient=None):
    Notification.objects.create(
        destinataire=user,
        patient=patient,
        titre=titre,
        message=message,
        type_notif=type_notif,
        action_label=action_label,
        action_lien=action_lien,
    )


# ─────────────────────────────────────────
# GOOGLE LOGIN
# ─────────────────────────────────────────

@api_view(["POST"])
@permission_classes([AllowAny])
def google_login(request):
    access_token = request.data.get("access_token")
    if not access_token:
        return Response({"error": "Token Google manquant"}, status=400)

    try:
        response = requests.get(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10,
        )
        response.raise_for_status()
        user_info = response.json()
    except requests.RequestException as e:
        logger.error(f"Erreur verification Google: {e}")
        return Response({"error": "Impossible de verifier le token Google"}, status=400)

    email = user_info.get("email")
    if not email:
        return Response({"error": "Email Google non disponible"}, status=400)

    User = get_user_model()
    user, created = User.objects.get_or_create(
        email=email,
        defaults={
            "first_name": user_info.get("given_name", ""),
            "last_name": user_info.get("family_name", ""),
            "role": "patient",
            "is_active": True,
        },
    )

    if created:
        Patient.objects.create(user=user, username=f"user_{user.id}")

    token, _ = Token.objects.get_or_create(user=user)

    return Response({
        "key": token.key,
        "user": {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "first_name": user.first_name,
            "last_name": user.last_name,
        },
    })


# ─────────────────────────────────────────
# AUTH / PROFIL
# ─────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    user = request.user
    data = {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "first_name": user.first_name,
        "last_name": user.last_name,
    }
    if user.role == "patient":
        try:
            p = user.patient
            data["profil"] = PatientSerializer(p, context={"request": request}).data
        except Patient.DoesNotExist:
            pass
    elif user.role == "medecin":
        try:
            m = user.medecin
            data["profil"] = MedecinSerializer(m, context={"request": request}).data
        except Medecin.DoesNotExist:
            pass
    elif user.role == "agent":
        try:
            a = user.agent
            data["profil"] = AgentSerializer(a, context={"request": request}).data
        except Agent.DoesNotExist:
            pass
    elif user.role == "caisse":
        try:
            c = user.caisse
            data["profil"] = CaisseSerializer(c, context={"request": request}).data
        except Caisse.DoesNotExist:
            pass
    elif user.role == "admin":
        try:
            a = user.admin
            data["profil"] = {
                "role": a.role,
                "telephone": "",
                "matricule": "",
                "date_embauche": "",
            }
        except Admin.DoesNotExist:
            pass
    return Response(data)


@api_view(["PUT", "PATCH"])
@permission_classes([IsAuthenticated])
def update_profil(request):
    user = request.user
    user.first_name = request.data.get("first_name", user.first_name)
    user.last_name = request.data.get("last_name", user.last_name)
    user.save()

    if user.role == "patient":
        try:
            p = user.patient
            data = request.data.copy()
            first_name = data.get("first_name", user.first_name)
            last_name = data.get("last_name", user.last_name)
            data["prenom"] = first_name
            data["nom"] = last_name
            serializer = PatientSerializer(p, data=data, partial=True, context={"request": request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=400)
        except Patient.DoesNotExist:
            return Response({"error": "Profil patient introuvable"}, status=404)

    elif user.role == "medecin":
        try:
            m = user.medecin
            serializer = MedecinSerializer(m, data=request.data, partial=True, context={"request": request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=400)
        except Medecin.DoesNotExist:
            return Response({"error": "Profil medecin introuvable"}, status=404)

    elif user.role == "agent":
        try:
            a = user.agent
            serializer = AgentSerializer(a, data=request.data, partial=True, context={"request": request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=400)
        except Agent.DoesNotExist:
            return Response({"error": "Profil agent introuvable"}, status=404)

    elif user.role == "caisse":
        try:
            c = user.caisse
            serializer = CaisseSerializer(c, data=request.data, partial=True, context={"request": request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=404)
        except Caisse.DoesNotExist:
            return Response({"error": "Profil caisse introuvable"}, status=404)

    return Response({"status": "Profil mis a jour"})


# ─────────────────────────────────────────
# RENDEZVOUS
# ─────────────────────────────────────────

class RendezVousViewSet(viewsets.ModelViewSet):
    queryset = RendezVous.objects.select_related("reservant", "medecin", "creneau").all()
    serializer_class = RendezVousSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role == "patient":
            return qs.filter(reservant=user)
        if user.role == "medecin":
            try:
                return qs.filter(medecin=user.medecin)
            except Medecin.DoesNotExist:
                return qs.none()
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        medecin = None

        type_rdv = self.request.data.get("type_rdv", "normal")
        specialite = self.request.data.get("specialite", "")
        service_accueil = self.request.data.get("service_accueil", "")
        medecin_continue = self.request.data.get("medecin_continue", "")

        if type_rdv == "auto" or (type_rdv == "continuation" and medecin_continue == "non"):
            medecin = Medecin.objects.filter(
                service__nom__iexact=specialite, user__is_active=True
            ).first()
        elif type_rdv == "passation":
            medecin = Medecin.objects.filter(
                service__nom__iexact=service_accueil, user__is_active=True
            ).first()
        elif type_rdv == "continuation" and medecin_continue == "oui":
            try:
                medecin = user.medecin
            except Medecin.DoesNotExist:
                pass

        rdv = serializer.save(reservant=user, medecin=medecin)

        notifier(
            user=user,
            titre="Demande de rendez-vous enregistree",
            message=f"Votre demande de rendez-vous ({rdv.specialite}) a bien ete enregistree.",
            type_notif="rdv_confirme",
            action_label="Voir mes RDV",
            action_lien="/mes-rendezvous",
        )

        if rdv.email_patient:
            try:
                send_mail(
                    subject="Confirmation de votre demande de rendez-vous",
                    message=f"Bonjour {rdv.nom_patient}, votre demande a bien ete enregistree.",
                    from_email="no-reply@hopital.com",
                    recipient_list=[rdv.email_patient],
                    fail_silently=True,
                )
            except Exception as e:
                logger.error(f"Erreur email: {e}")

    @action(detail=False, methods=["get"])
    def mes_rendezvous(self, request):
        rdvs = self.get_queryset().select_related("medecin__user", "creneau", "reservant")
        serializer = self.get_serializer(rdvs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def passation(self, request, pk=None):
        rdv = self.get_object()
        medecin_id = request.data.get("medecin_id")
        motif = request.data.get("motif", "")
        if not medecin_id:
            return Response({"error": "medecin_id requis"}, status=400)
        try:
            nouveau_medecin = Medecin.objects.get(id=medecin_id)
        except Medecin.DoesNotExist:
            return Response({"error": "Médecin introuvable"}, status=404)
        rdv.statut = "En cours de traitement"
        rdv.medecin = nouveau_medecin
        rdv.save()
        notifier(
            user=rdv.reservant,
            titre="Passation de votre rendez-vous",
            message=f"Votre rendez-vous ({rdv.specialite}) a ete transfere au Dr. {nouveau_medecin.user.get_full_name()}. Motif : {motif}",
            type_notif="rdv_confirme",
            action_label="Voir mes RDV",
            action_lien="/mes-rendezvous",
        )
        return Response({"status": "Passation effectuee"})

    @action(detail=True, methods=["post"])
    def annuler(self, request, pk=None):
        rdv = self.get_object()
        if rdv.statut in ["Present", "En cours de consultation", "Termine"]:
            return Response({"error": "Impossible d annuler ce rendez-vous"}, status=400)
        rdv.statut = "Annule"
        rdv.save()
        notifier(
            user=rdv.reservant,
            titre="Rendez-vous annule",
            message=f"Votre rendez-vous ({rdv.specialite}) a ete annule.",
            type_notif="systeme",
            action_label="Nouvelle reservation",
            action_lien="/reservation",
        )
        return Response({"status": "Rendez-vous annule"})

    @action(detail=True, methods=["post"])
    def valider_presence(self, request, pk=None):
        rdv = self.get_object()
        rdv.statut = "Present"
        rdv.save()
        notifier(
            user=rdv.reservant,
            titre="Presence validee par l agent",
            message=f"Votre presence a ete validee pour le RDV ({rdv.specialite}). Veuillez patienter en salle d attente.",
            type_notif="presence_validee",
            action_label="Voir mes RDV",
            action_lien="/mes-rendezvous",
        )
        if rdv.medecin:
            notifier(
                user=rdv.medecin.user,
                titre="Patient present",
                message=f"{rdv.nom_patient} est arrive pour le RDV de {rdv.creneau.heure_debut if rdv.creneau else ''}.",
                type_notif="presence_validee",
                action_label="Mes RDV",
                action_lien="/mes-rendezvous-medecin",
            )
        return Response({"status": "Presence validee"})

    @action(detail=True, methods=["post"])
    def recevoir(self, request, pk=None):
        rdv = self.get_object()
        rdv.statut = "En cours de consultation"
        rdv.save()
        return Response({"status": "Consultation en cours"})

    @action(detail=True, methods=["post"])
    def terminer(self, request, pk=None):
        rdv = self.get_object()
        rdv.statut = "Termine"
        rdv.save()
        notifier(
            user=rdv.reservant,
            titre="Consultation terminee",
            message=f"Votre consultation ({rdv.specialite}) est terminee.",
            type_notif="consultation_terminee",
            action_label="Voir l historique",
            action_lien="/historique",
        )
        return Response({"status": "Consultation terminee"})

    @action(detail=True, methods=["post"])
    def confirmer(self, request, pk=None):
        rdv = self.get_object()
        rdv.statut = "Confirme"
        rdv.save()
        notifier(
            user=rdv.reservant,
            titre="Rendez-vous confirme",
            message=f"Votre rendez-vous ({rdv.specialite}) a ete confirme.",
            type_notif="rdv_confirme",
            action_label="Voir mes RDV",
            action_lien="/mes-rendezvous",
        )
        return Response({"status": "Rendez-vous confirme"})

    @action(detail=True, methods=["post"])
    def refuser(self, request, pk=None):
        rdv = self.get_object()
        rdv.statut = "Creneau indisponible"
        rdv.save()
        notifier(
            user=rdv.reservant,
            titre="Creneau refuse",
            message=f"Votre creneau propose pour {rdv.specialite} a ete refuse. Veuillez faire une nouvelle reservation.",
            type_notif="creneau_refuse",
            action_label="Nouvelle reservation",
            action_lien="/reservation",
        )
        return Response({"status": "Creneau refuse"})

    @action(detail=True, methods=["post"])
    def valider_creneau(self, request, pk=None):
        rdv = self.get_object()
        rdv.statut = "Confirme"
        rdv.save()
        notifier(
            user=rdv.reservant,
            titre="Creneau propose accepte",
            message=f"Votre creneau propose pour {rdv.specialite} a ete accepte.",
            type_notif="creneau_valide",
            action_label="Voir mes RDV",
            action_lien="/mes-rendezvous",
        )
        return Response({"status": "Creneau valide"})

    @action(detail=True, methods=["post"])
    def payer(self, request, pk=None):
        rdv = self.get_object()
        rdv.statut_paiement = "Paye"
        rdv.save()
        if rdv.reservant:
            notifier(
                user=rdv.reservant,
                titre="Paiement confirme",
                message=f"Le paiement pour votre rendez-vous ({rdv.specialite}) a ete confirme.",
                type_notif="paiement",
                action_label="Voir mes RDV",
                action_lien="/mes-rendezvous",
            )
        return Response({"status": "Paiement enregistre"})


# ─────────────────────────────────────────
# CRENEAUX
# ─────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def creneaux_disponibles(request):
    slots = Creneau.objects.filter(statut="Libre").select_related("medecin__service", "medecin__user")
    serializer = CreneauSerializer(slots, many=True, context={"request": request})
    return Response(serializer.data)


class CreneauViewSet(viewsets.ModelViewSet):
    queryset = Creneau.objects.select_related("medecin__service", "medecin__user").all()
    serializer_class = CreneauSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.role == "medecin":
            try:
                return qs.filter(medecin=user.medecin)
            except Medecin.DoesNotExist:
                return qs.none()
        return qs

    @action(detail=False, methods=["post"])
    def generer(self, request):
        user = request.user
        if user.role != "medecin":
            return Response({"error": "Seuls les medecins peuvent generer des creneaux."}, status=403)
        try:
            medecin = user.medecin
        except Medecin.DoesNotExist:
            return Response({"error": "Profil medecin introuvable."}, status=404)

        regles = request.data.get("regles", [])
        if not regles:
            return Response({"error": "Aucune regle fournie."}, status=400)

        jours_map = {
            "lundi": 0, "mardi": 1, "mercredi": 2, "jeudi": 3, "vendredi": 4, "samedi": 5, "dimanche": 6,
        }
        from datetime import date, timedelta, datetime

        crees = 0
        aujourd_hui = date.today()
        for semaine in range(4):
            for regle in regles:
                jour_idx = jours_map.get(regle["jour"].lower())
                if jour_idx is None:
                    continue
                target = aujourd_hui + timedelta(days=(jour_idx - aujourd_hui.weekday()) % 7 + semaine * 7)
                try:
                    Creneau.objects.get_or_create(
                        medecin=medecin,
                        date=target,
                        heure_debut=regle["debut"],
                        heure_fin=regle["fin"],
                        defaults={"statut": "Libre"},
                    )
                    crees += 1
                except Exception as e:
                    logger.error(f"Erreur creation creneau: {e}")

        return Response({"status": f"{crees} creneaux generes avec succes."})


# ─────────────────────────────────────────
# NOTIFICATIONS
# ─────────────────────────────────────────

class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(destinataire=self.request.user)

    @action(detail=False, methods=["post"])
    def tout_lire(self, request):
        self.get_queryset().update(lu=True)
        return Response({"status": "Toutes les notifications marquees comme lues"})

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        """Retourner le nombre de notifications non lues"""
        count = self.get_queryset().filter(lu=False).count()
        return Response({"count": count})

    @action(detail=True, methods=["post"])
    def marquer_lu(self, request, pk=None):
        notif = self.get_object()
        notif.lu = True
        notif.save()
        return Response({"status": "Notification marquee comme lue"})

    @action(detail=False, methods=["delete"])
    def tout_supprimer(self, request):
        self.get_queryset().delete()
        return Response({"status": "Toutes les notifications supprimees"}, status=status.HTTP_204_NO_CONTENT)


# ─────────────────────────────────────────
# PAIEMENTS (CAISSE)
# ─────────────────────────────────────────

class PaiementViewSet(viewsets.ModelViewSet):
    queryset = Paiement.objects.select_related("rendezvous").all()
    serializer_class = PaiementSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def valider(self, request, pk=None):
        paiement = self.get_object()
        paiement.statut = "Paye"
        paiement.save()
        rdv = paiement.rendezvous
        rdv.statut_paiement = "Paye"
        rdv.save()
        if rdv.reservant:
            notifier(
                user=rdv.reservant,
                titre="Paiement confirme",
                message=f"Paiement de {paiement.montant} FCFA valide pour {rdv.nom_patient} ({rdv.specialite}).",
                type_notif="paiement",
                action_label="Voir mes RDV",
                action_lien="/mes-rendezvous",
            )
        return Response({"status": "Paiement valide"})


# ─────────────────────────────────────────
# TARIFS
# ─────────────────────────────────────────

class TarifViewSet(viewsets.ModelViewSet):
    queryset = Tarif.objects.all()
    serializer_class = TarifSerializer
    permission_classes = [IsAuthenticated]


# ─────────────────────────────────────────
# SERVICES HOSPITALIERS
# ─────────────────────────────────────────

class ServiceHospitalierViewSet(viewsets.ModelViewSet):
    queryset = ServiceHospitalier.objects.all()
    serializer_class = ServiceHospitalierSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        service = serializer.save()
        
        # Générer une notification pour les admins lors de la création d'un service
        try:
            from .websocket_utils import send_notification_to_user, send_unread_count_to_user
            admins = CustomUser.objects.filter(role="admin", is_active=True)
            
            for admin in admins:
                # Créer la notification en base
                notification = Notification.objects.create(
                    destinataire=admin,
                    titre="Nouveau service créé",
                    message=f"Un nouveau service hospitalier '{service.nom}' a été créé avec succès.",
                    type_notif="service_cree",
                    action_label="Voir les services",
                    action_lien="/admin"
                )
                
                # Envoyer la notification via WebSocket
                notification_data = {
                    'id': notification.id,
                    'titre': notification.titre,
                    'message': notification.message,
                    'type_notif': notification.type_notif,
                    'date': notification.date.isoformat(),
                    'action_label': notification.action_label,
                    'action_lien': notification.action_lien,
                    'lu': notification.lu
                }
                
                send_notification_to_user(admin.id, notification_data)
                
                # Mettre à jour le compteur de notifications non lues
                unread_count = Notification.objects.filter(destinataire=admin, lu=False).count()
                send_unread_count_to_user(admin.id, unread_count)
                
        except Exception as e:
            print(f"Erreur lors de la création de la notification de service: {e}")
    
    def perform_destroy(self, instance):
        service_name = instance.nom
        
        # Supprimer le service
        super().perform_destroy(instance)
        
        # Générer une notification pour les admins lors de la suppression d'un service
        try:
            from .websocket_utils import send_notification_to_user, send_unread_count_to_user
            admins = CustomUser.objects.filter(role="admin", is_active=True).exclude(id=self.request.user.id)
            
            for admin in admins:
                # Créer la notification en base
                notification = Notification.objects.create(
                    destinataire=admin,
                    titre="Service supprimé",
                    message=f"Le service hospitalier '{service_name}' a été supprimé par {self.request.user.get_full_name() or self.request.user.email}.",
                    type_notif="systeme",
                    action_label="Voir les services",
                    action_lien="/admin"
                )
                
                # Envoyer la notification via WebSocket
                notification_data = {
                    'id': notification.id,
                    'titre': notification.titre,
                    'message': notification.message,
                    'type_notif': notification.type_notif,
                    'date': notification.date.isoformat(),
                    'action_label': notification.action_label,
                    'action_lien': notification.action_lien,
                    'lu': notification.lu
                }
                
                send_notification_to_user(admin.id, notification_data)
                
                # Mettre à jour le compteur de notifications non lues
                unread_count = Notification.objects.filter(destinataire=admin, lu=False).count()
                send_unread_count_to_user(admin.id, unread_count)
                
        except Exception as e:
            print(f"Erreur lors de la création de la notification de suppression de service: {e}")


# ─────────────────────────────────────────
# MEDECINS
# ─────────────────────────────────────────

class MedecinViewSet(viewsets.ModelViewSet):
    queryset = Medecin.objects.select_related("service", "user").prefetch_related("horaires").all()
    serializer_class = MedecinSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]
        return [IsAuthenticated()]

    @action(detail=False, methods=["get"])
    def collegues_service(self, request):
        user = request.user
        try:
            medecin = user.medecin
            collegues = Medecin.objects.filter(
                service=medecin.service, user__is_active=True
            ).exclude(id=medecin.id).select_related("user")
            data = [{"id": m.id, "nom": f"Dr. {m.user.get_full_name() or m.user.email}", "disponible": True} for m in collegues]
            return Response(data)
        except Medecin.DoesNotExist:
            return Response([], status=200)

    @action(detail=True, methods=["get", "post"])
    def horaires(self, request, pk=None):
        medecin = self.get_object()
        if request.method == "GET":
            hs = medecin.horaires.all()
            return Response(HoraireMedecinSerializer(hs, many=True).data)
        serializer = HoraireMedecinSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(medecin=medecin)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


# ─────────────────────────────────────────
# DOCUMENTS
# ─────────────────────────────────────────

class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]


# ─────────────────────────────────────────
# DASHBOARD STATS
# ─────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_patient(request):
    user = request.user
    rdvs = RendezVous.objects.filter(reservant=user)
    today = date.today()
    data = {
        "user": {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
        },
        "rdv_a_venir": rdvs.filter(statut__in=["Confirme", "En cours"], date_proposee__gte=today).count(),
        "presence_validee": rdvs.filter(statut="Present").count(),
        "notifications_non_lues": Notification.objects.filter(destinataire=user, lu=False).count(),
        "consultations_terminees": rdvs.filter(statut="Termine").count(),
        "prochain_rdv": None,
    }
    prochain = rdvs.filter(
        statut__in=["Confirme", "En cours", "Present"],
        creneau__date__gte=today
    ).order_by("creneau__date", "creneau__heure_debut").first()
    if prochain:
        data["prochain_rdv"] = RendezVousSerializer(prochain, context={"request": request}).data
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_medecin(request):
    user = request.user
    try:
        medecin = user.medecin
    except Medecin.DoesNotExist:
        return Response({"error": "Profil medecin introuvable"}, status=404)
    today = date.today()
    rdvs_today = RendezVous.objects.filter(medecin=medecin, creneau__date=today)
    data = {
        "consultations_mois": RendezVous.objects.filter(
            medecin=medecin, statut="Termine",
            date_creation__month=today.month, date_creation__year=today.year
        ).count(),
        "patients_aujourd_hui": rdvs_today.count(),
        "patients_presents": rdvs_today.filter(statut="Present").count(),
        "notifications_non_lues": Notification.objects.filter(destinataire=user, lu=False).count(),
        "rdvs_aujourd_hui": RendezVousSerializer(
            rdvs_today.select_related("creneau"), many=True, context={"request": request}
        ).data,
    }
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_agent(request):
    today = date.today()
    rdvs_today = RendezVous.objects.filter(
        Q(creneau__date=today) | Q(date_proposee=today)
    ).select_related("medecin", "creneau", "reservant")
    data = {
        "rdv_aujourd_hui": rdvs_today.count(),
        "creneaux_a_valider": RendezVous.objects.filter(statut="En cours de traitement").count(),
        "presences_validees": rdvs_today.filter(statut="Present").count(),
        "paiements_en_attente": RendezVous.objects.filter(statut_paiement="Non paye", statut__in=["Confirme", "Present", "Termine"]).count(),
        "notifications_non_lues": Notification.objects.filter(destinataire=request.user, lu=False).count(),
        "rdvs": RendezVousSerializer(rdvs_today, many=True, context={"request": request}).data,
    }
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_caisse(request):
    today = date.today()
    paiements_today = Paiement.objects.filter(date__date=today)
    paiements_mois = Paiement.objects.filter(date__month=today.month, date__year=today.year)
    data = {
        "recette_jour": paiements_today.filter(statut="Paye").aggregate(total=Sum("montant"))["total"] or 0,
        "nb_paiements_jour": paiements_today.filter(statut="Paye").count(),
        "recette_mois": paiements_mois.filter(statut="Paye").aggregate(total=Sum("montant"))["total"] or 0,
        "nb_paiements_mois": paiements_mois.filter(statut="Paye").count(),
        "patients_en_attente": RendezVous.objects.filter(
            statut_paiement="Non paye",
            statut__in=["Confirme", "Present", "Termine"]
        ).count(),
        "notifications_non_lues": Notification.objects.filter(destinataire=request.user, lu=False).count(),
    }
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_admin(request):
    today = date.today()
    data = {
        "utilisateurs_actifs": CustomUser.objects.filter(is_active=True).count(),
        "rdv_aujourd_hui": RendezVous.objects.filter(
            Q(creneau__date=today) | Q(date_proposee=today)
        ).count(),
        "services": ServiceHospitalier.objects.count(),
        "recette_mois": Paiement.objects.filter(
            statut="Paye", date__month=today.month, date__year=today.year
        ).aggregate(total=Sum("montant"))["total"] or 0,
        "repartition_roles": {
            role: CustomUser.objects.filter(role=role).count()
            for role in ["patient", "medecin", "agent", "caisse", "admin"]
        },
        "notifications_non_lues": Notification.objects.filter(destinataire=request.user, lu=False).count(),
    }
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def historique(request):
    user = request.user
    if user.role == "patient":
        rdvs = RendezVous.objects.filter(
            reservant=user, statut__in=["Termine", "Annule", "Creneau indisponible"]
        ).order_by("-date_creation")
    elif user.role == "medecin":
        try:
            rdvs = RendezVous.objects.filter(
                medecin=user.medecin, statut__in=["Termine", "Annule"]
            ).order_by("-date_creation")
        except Medecin.DoesNotExist:
            rdvs = RendezVous.objects.none()
    elif user.role in ["agent", "caisse", "admin"]:
        rdvs = RendezVous.objects.filter(
            statut__in=["Termine", "Annule", "Creneau indisponible"]
        ).order_by("-date_creation")
    else:
        rdvs = RendezVous.objects.none()
    serializer = RendezVousSerializer(rdvs, many=True, context={"request": request})
    return Response(serializer.data)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def historique_tout_supprimer(request):
    user = request.user
    if user.role == "patient":
        RendezVous.objects.filter(
            reservant=user, statut__in=["Termine", "Annule", "Creneau indisponible"]
        ).delete()
    elif user.role == "medecin":
        try:
            RendezVous.objects.filter(
                medecin=user.medecin, statut__in=["Termine", "Annule"]
            ).delete()
        except Medecin.DoesNotExist:
            pass
    elif user.role in ["agent", "caisse", "admin"]:
        RendezVous.objects.filter(
            statut__in=["Termine", "Annule", "Creneau indisponible"]
        ).delete()
    return Response({"status": "Historique supprime"})


# ─────────────────────────────────────────
# ADMIN — GESTION UTILISATEURS & SERVICES
# ─────────────────────────────────────────

class UserViewSet(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]

    def destroy(self, request, *args, **kwargs):
        """
        Supprime un utilisateur et ses données associées
        """
        instance = self.get_object()
        user_name = f"{instance.first_name or ''} {instance.last_name or ''}".strip() or instance.username or instance.email
        
        # Supprimer les données associées selon le rôle
        if hasattr(instance, 'patient'):
            instance.patient.delete()
        elif hasattr(instance, 'medecin'):
            instance.medecin.delete()
        elif hasattr(instance, 'agent'):
            instance.agent.delete()
        elif hasattr(instance, 'caisse'):
            instance.caisse.delete()
        
        # Supprimer l'utilisateur
        self.perform_destroy(instance)
        
        # Générer une notification pour les admins lors de la suppression d'un utilisateur
        try:
            from .websocket_utils import send_notification_to_user, send_unread_count_to_user
            
            role_display = {
                "medecin": "Médecin",
                "agent": "Agent d'accueil", 
                "caisse": "Caisse",
                "admin": "Administrateur",
                "patient": "Patient"
            }.get(instance.role, instance.role)
            
            # Notifier tous les admins sauf celui qui a fait la suppression
            admins = CustomUser.objects.filter(role="admin", is_active=True).exclude(id=request.user.id)
            
            for admin in admins:
                # Créer la notification en base
                notification = Notification.objects.create(
                    destinataire=admin,
                    titre=f"Compte {role_display} supprimé",
                    message=f"Le compte {role_display} de {user_name} ({instance.email}) a été supprimé par {request.user.get_full_name() or request.user.email}.",
                    type_notif="compte_desactive",
                    action_label="Voir les utilisateurs",
                    action_lien="/admin"
                )
                
                # Envoyer la notification via WebSocket
                notification_data = {
                    'id': notification.id,
                    'titre': notification.titre,
                    'message': notification.message,
                    'type_notif': notification.type_notif,
                    'date': notification.date.isoformat(),
                    'action_label': notification.action_label,
                    'action_lien': notification.action_lien,
                    'lu': notification.lu
                }
                
                send_notification_to_user(admin.id, notification_data)
                
                # Mettre à jour le compteur de notifications non lues
                unread_count = Notification.objects.filter(destinataire=admin, lu=False).count()
                send_unread_count_to_user(admin.id, unread_count)
                
        except Exception as e:
            # Ne pas échouer la suppression si la notification échoue
            print(f"Erreur lors de la création de la notification de suppression: {e}")
        
        return Response(
            {"message": f"L'utilisateur {user_name} a été supprimé avec succès."},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"])
    def toggle_actif(self, request, pk=None):
        user = self.get_object()
        user.is_active = not user.is_active
        user.save()
        return Response({"status": "actif" if user.is_active else "inactif"})


# ─────────────────────────────────────────
# MOTIFS DE CONSULTATION
# ─────────────────────────────────────────

class MotifConsultationViewSet(viewsets.ModelViewSet):
    queryset = MotifConsultation.objects.all()
    serializer_class = MotifConsultationSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        return self.queryset.order_by("nom")

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def actifs(self, request):
        """Retourne uniquement les motifs actifs pour les réservations"""
        motifs_actifs = self.queryset.filter(actif=True).order_by("nom")
        serializer = self.get_serializer(motifs_actifs, many=True)
        return Response(serializer.data)


# HISTORIQUE ADMIN
# ─────────────────────────────────────────

class HistoriqueAdminViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]
    
    def list(self, request):
        """Retourne l'historique des actions administratives"""
        if request.user.role != 'admin':
            return Response({"error": "Accès non autorisé"}, status=403)
        
        # Récupérer les notifications récentes comme historique
        notifications = Notification.objects.filter(
            destinataire=request.user
        ).order_by('-date')[:20]
        
        historique = []
        for i, notif in enumerate(notifications):
            # Déterminer le type d'action basé sur la notification
            type_action = "notification_generale"
            if "compte" in notif.titre.lower():
                type_action = "compte_cree" if "créé" in notif.message.lower() else "compte_desactive"
            elif "service" in notif.titre.lower():
                type_action = "service_cree" if "créé" in notif.message.lower() else "service_supprime"
            elif "sécurité" in notif.titre.lower():
                type_action = "connexion_echouee"
            elif "rapport" in notif.titre.lower():
                type_action = "rapport_genere"
            elif "capacité" in notif.titre.lower():
                type_action = "alerte_capacite"
            
            historique.append({
                "id": notif.id,
                "date": notif.date.strftime("%d %B %Y"),
                "heure": notif.date.strftime("%H:%M"),
                "typeAction": type_action,
                "cible": notif.titre,
                "role": "Système",
                "details": notif.message,
                "service": "",
                "auteur": "Admin Système",
                "statut": "Terminé"
            })
        
        return Response(historique)

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def actifs(self, request):
        """Retourne uniquement les motifs actifs pour les réservations"""
        motifs_actifs = self.queryset.filter(actif=True).order_by("nom")
        serializer = self.get_serializer(motifs_actifs, many=True)
        return Response(serializer.data)