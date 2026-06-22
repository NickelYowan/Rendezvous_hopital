from rest_framework import serializers
from rest_framework.authtoken.models import Token
from django.core.mail import send_mail
from django.conf import settings
from .models import (
    CustomUser, Patient, Agent, Caisse, Admin,
    Medecin, HoraireMedecin, ServiceHospitalier, Tarif,
    RendezVous, Document, Notification, Creneau, Paiement,
    MotifConsultation
)

def generate_matricule_medecin(service):
    """
    Génère un matricule automatique pour un médecin.
    Format: SERVICE-ANNÉE-NUMÉRO
    Exemples: CAR-2024-001, NEU-2024-001, PED-2024-001
    """
    from datetime import datetime
    import re
    
    # Extraire les 3 premières lettres du service (en majuscules)
    service_clean = re.sub(r'[^a-zA-Z]', '', service.nom)[:3].upper()
    
    # Obtenir l'année actuelle
    annee = datetime.now().year
    
    # Compter le nombre de médecins dans ce service cette année
    count = Medecin.objects.filter(
        service=service,
        date_embauche__year=annee
    ).count()
    
    # Générer le numéro séquentiel
    numero = count + 1
    
    return f"{service_clean}-{annee}-{numero:03d}"

def generate_matricule_agent():
    """
    Génère un matricule automatique pour un agent.
    Format: AG-ANNÉE-NUMÉRO
    Exemples: AG-2024-001, AG-2024-002, AG-2025-001
    """
    from datetime import datetime
    
    # Obtenir l'année actuelle
    annee = datetime.now().year
    
    # Compter le nombre d'agents cette année
    count = Agent.objects.filter(date_embauche__year=annee).count()
    
    # Générer le numéro séquentiel
    numero = count + 1
    
    return f"AG-{annee}-{numero:03d}"

def generate_matricule_caisse():
    """
    Génère un matricule automatique pour un caissier.
    Format: CA-ANNÉE-NUMÉRO
    Exemples: CA-2024-001, CA-2024-002, CA-2025-001
    """
    from datetime import datetime
    
    # Obtenir l'année actuelle
    annee = datetime.now().year
    
    # Compter le nombre de caissiers cette année
    count = Caisse.objects.filter(date_embauche__year=annee).count()
    
    # Générer le numéro séquentiel
    numero = count + 1
    
    return f"CA-{annee}-{numero:03d}"
from .utils import generate_random_password, send_credentials_email
from datetime import date, timedelta
from dj_rest_auth.registration.serializers import RegisterSerializer


class ServiceHospitalierSerializer(serializers.ModelSerializer):
    nb_medecins = serializers.SerializerMethodField()

    class Meta:
        model = ServiceHospitalier
        fields = ["id", "nom", "description", "date_creation", "nb_medecins"]

    def get_nb_medecins(self, obj):
        return obj.medecin_set.count()

    def create(self, validated_data):
        if not validated_data.get("date_creation"):
            validated_data["date_creation"] = date.today()
        return super().create(validated_data)


class TarifSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tarif
        fields = "__all__"


class MotifConsultationSerializer(serializers.ModelSerializer):
    class Meta:
        model = MotifConsultation
        fields = "__all__"


class HoraireMedecinSerializer(serializers.ModelSerializer):
    class Meta:
        model = HoraireMedecin
        fields = "__all__"


class MedecinSerializer(serializers.ModelSerializer):
    service_nom = serializers.CharField(source="service.nom", read_only=True)
    medecin_nom = serializers.SerializerMethodField()
    horaires = HoraireMedecinSerializer(many=True, read_only=True)
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Medecin
        fields = [
            "id", "user", "service", "service_nom", "medecin_nom",
            "biographie", "photo", "photo_url", "heure_debut", "heure_fin",
            "duree_consultation", "grade", "matricule", "date_embauche",
            "telephone", "bureau", "horaires"
        ]

    def get_medecin_nom(self, obj):
        return obj.user.get_full_name() or obj.user.email

    def get_photo_url(self, obj):
        request = self.context.get("request")
        if obj.photo and request:
            return request.build_absolute_uri(obj.photo.url)
        return None


class CreneauSerializer(serializers.ModelSerializer):
    medecin = MedecinSerializer(read_only=True)
    medecin_id = serializers.PrimaryKeyRelatedField(
        queryset=Medecin.objects.all(), source="medecin", write_only=True, required=False
    )
    datetime = serializers.SerializerMethodField()

    class Meta:
        model = Creneau
        fields = "__all__"

    def get_datetime(self, obj):
        return f"{obj.date} {obj.heure_debut.strftime('%H:%M')}"


class RendezVousSerializer(serializers.ModelSerializer):
    creneau_detail = CreneauSerializer(source="creneau", read_only=True)
    medecin_detail = MedecinSerializer(source="medecin", read_only=True)
    creneau = serializers.PrimaryKeyRelatedField(
        queryset=Creneau.objects.all(), required=False, allow_null=True
    )

    class Meta:
        model = RendezVous
        fields = "__all__"
        read_only_fields = ["reservant", "date_creation"]

    def validate(self, data):
        motif = data.get("motif")
        specialite = data.get("specialite")
        request = self.context.get("request")

        if data.get("creneau") and not data.get("date_proposee"):
            if request and RendezVous.objects.filter(
                reservant=request.user,
                motif=motif,
                specialite=specialite,
                statut="En cours"
            ).exists():
                raise serializers.ValidationError(
                    "Vous avez deja un rendez-vous actif pour ce motif et ce service."
                )
            data["statut"] = "En cours"

        if data.get("date_proposee"):
            if data["date_proposee"] < date.today() + timedelta(days=7):
                raise serializers.ValidationError(
                    "La date proposee doit etre au moins une semaine apres la demande."
                )
            if data.get("heure_proposee"):
                heure = data["heure_proposee"].hour
                if not (8 <= heure <= 17):
                    raise serializers.ValidationError(
                        "L heure proposee doit etre entre 08h00 et 17h00."
                    )
            data["statut"] = "En cours de traitement"

        return data


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = "__all__"


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = "__all__"
        read_only_fields = ["date"]


class PaiementSerializer(serializers.ModelSerializer):
    rendezvous_info = serializers.SerializerMethodField()

    class Meta:
        model = Paiement
        fields = "__all__"

    def get_rendezvous_info(self, obj):
        return {
            "patient": obj.rendezvous.nom_patient,
            "service": obj.rendezvous.specialite,
            "motif": obj.rendezvous.motif,
            "statut_paiement": obj.rendezvous.statut_paiement,
            "telephone": obj.rendezvous.telephone_patient,
        }


class PatientSerializer(serializers.ModelSerializer):
    email_compte = serializers.CharField(source="user.email", read_only=True)
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Patient
        fields = [
            "id", "email_compte", "username", "prenom", "nom",
            "date_naissance", "sexe", "adresse", "telephone", "email",
            "groupe_sanguin", "allergies", "antecedents", "contact_urgence",
            "photo", "photo_url"
        ]

    def get_photo_url(self, obj):
        request = self.context.get("request")
        if obj.photo and request:
            return request.build_absolute_uri(obj.photo.url)
        return None


class AgentSerializer(serializers.ModelSerializer):
    email_compte = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = Agent
        fields = [
            "id", "email_compte", "nom_complet", "poste", "matricule",
            "grade", "telephone", "photo", "date_embauche"
        ]


class CaisseSerializer(serializers.ModelSerializer):
    email_compte = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = Caisse
        fields = [
            "id", "email_compte", "nom_complet", "poste", "matricule",
            "telephone", "photo", "date_embauche"
        ]


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    service_id = serializers.IntegerField(write_only=True, required=False)
    matricule = serializers.CharField(write_only=True, required=False)
    grade = serializers.CharField(write_only=True, required=False)
    telephone = serializers.CharField(write_only=True, required=False)
    date_embauche = serializers.DateField(write_only=True, required=False)
    service = serializers.SerializerMethodField()
    profil_date_embauche = serializers.SerializerMethodField()
    profil_telephone = serializers.SerializerMethodField()
    profil_grade = serializers.SerializerMethodField()
    profil_matricule = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ["id", "email", "first_name", "last_name", "role", "is_active", "date_joined", "password", "service_id", "matricule", "grade", "telephone", "date_embauche", "service", "profil_date_embauche", "profil_telephone", "profil_grade", "profil_matricule"]
        read_only_fields = ["date_joined", "service", "profil_date_embauche", "profil_telephone", "profil_grade", "profil_matricule"]

    def _get_profil(self, obj):
        role = obj.role
        if role == "medecin":
            return getattr(obj, "medecin", None)
        if role == "agent":
            return getattr(obj, "agent", None)
        if role == "caisse":
            return getattr(obj, "caisse", None)
        return None

    def get_service(self, obj):
        if obj.role == "medecin" and getattr(obj, "medecin", None):
            return obj.medecin.service.nom if obj.medecin.service else None
        return None

    def get_profil_date_embauche(self, obj):
        profil = self._get_profil(obj)
        return getattr(profil, "date_embauche", None) if profil else None

    def get_profil_telephone(self, obj):
        profil = self._get_profil(obj)
        return getattr(profil, "telephone", None) if profil else None

    def get_profil_grade(self, obj):
        profil = self._get_profil(obj)
        return getattr(profil, "grade", None) if profil else None

    def get_profil_matricule(self, obj):
        profil = self._get_profil(obj)
        return getattr(profil, "matricule", None) if profil else None

    def create(self, validated_data):
        from django.contrib.auth import get_user_model
        CustomUser = get_user_model()
        
        # Ignorer le mot de passe envoyé par le frontend et toujours en générer un nouveau
        validated_data.pop("password", None)
        role = validated_data.get("role", "patient")
        service_id = validated_data.pop("service_id", None)
        matricule = validated_data.pop("matricule", "")
        grade = validated_data.pop("grade", "")
        telephone = validated_data.pop("telephone", "")
        date_embauche = validated_data.pop("date_embauche", None)

        user = CustomUser(**validated_data)
        
        # Toujours générer un mot de passe aléatoire sécurisé
        generated_password = generate_random_password()
        user.set_password(generated_password)
        
        user.save()
        
        # Envoyer un email avec les identifiants pour tous les utilisateurs créés par l'admin
        if role != "patient":  # Si c'est un utilisateur créé par l'admin
            user_name = f"{user.first_name} {user.last_name}".strip() or user.username
            try:
                success, message = send_credentials_email(
                    user_email=user.email,
                    user_name=user_name,
                    password=generated_password,
                    role=role
                )
                if not success:
                    print(f"Erreur envoi email pour {user.email}: {message}")
            except Exception as e:
                print(f"Exception lors de l'envoi d'email: {e}")
        elif role == "patient":
            # Envoyer un email de bienvenue aux patients qui s'inscrivent eux-mêmes
            user_name = f"{user.first_name} {user.last_name}".strip() or user.username
            try:
                success, message = send_welcome_email(
                    user_email=user.email,
                    user_name=user_name
                )
                if not success:
                    print(f"Erreur envoi email bienvenue pour {user.email}: {message}")
            except Exception as e:
                print(f"Exception lors de l'envoi d'email de bienvenue: {e}")

        if role == "patient":
            full_name = f"{user.first_name} {user.last_name}".strip() or user.username
            Patient.objects.create(user=user, username=full_name)
        elif role == "medecin":
            service = None
            if service_id:
                service = ServiceHospitalier.objects.filter(id=service_id).first()
            if not service:
                service = ServiceHospitalier.objects.first()
            
            # Générer automatiquement le matricule (ignorer celui fourni)
            matricule_auto = generate_matricule_medecin(service)
            
            Medecin.objects.create(
                user=user,
                service=service,
                grade=grade,
                matricule=matricule_auto,
                date_embauche=date_embauche,
            )
        elif role == "agent":
            # Générer automatiquement le matricule
            matricule_auto = generate_matricule_agent()
            
            Agent.objects.create(
                user=user,
                nom_complet=f"{user.first_name} {user.last_name}".strip(),
                poste="Agent d accueil",
                matricule=matricule_auto,
                telephone=telephone,
                date_embauche=date_embauche,
            )
        elif role == "caisse":
            # Générer automatiquement le matricule
            matricule_auto = generate_matricule_caisse()
            
            Caisse.objects.create(
                user=user,
                nom_complet=f"{user.first_name} {user.last_name}".strip(),
                matricule=matricule_auto,
                telephone=telephone,
                date_embauche=date_embauche,
            )

        # Ajouter un message personnalisé pour la réponse
        setattr(user, 'success_message', f"Utilisateur {user.email} créé avec succès. Veuillez vérifier votre email pour recevoir vos identifiants de connexion.")
        
        # Générer une notification pour l'admin lors de la création d'un utilisateur - WebSocket désactivé
        if role != "patient":
            try:
                from .models import Notification, CustomUser
                # from .websocket_utils import send_notification_to_user, send_unread_count_to_user  # Désactivé
                
                # Trouver tous les admins pour leur envoyer la notification
                admins = CustomUser.objects.filter(role="admin", is_active=True)
                
                role_display = {
                    "medecin": "Médecin",
                    "agent": "Agent d'accueil", 
                    "caisse": "Caisse",
                    "admin": "Administrateur"
                }.get(role, role)
                
                for admin in admins:
                    # Créer la notification en base (conservée pour l'affichage)
                    notification = Notification.objects.create(
                        destinataire=admin,
                        titre=f"Nouveau {role_display} créé",
                        message=f"Un nouveau compte {role_display} a été créé pour {user_name} ({user.email}). Matricule: {getattr(profil, 'matricule', 'Non généré') if role in ['medecin', 'agent', 'caisse'] else 'N/A'}.",
                        type_notif="compte_cree",
                        action_label="Voir les utilisateurs",
                        action_lien="/admin"
                    )
                    
                    # WebSocket désactivé - les notifications sont créées en base mais pas envoyées en temps réel
                    # send_notification_to_user(admin.id, notification_data)
                    # unread_count = Notification.objects.filter(destinataire=admin, lu=False).count()
                    # send_unread_count_to_user(admin.id, unread_count)
                    
            except Exception as e:
                # Ne pas échouer la création si la notification échoue
                print(f"Erreur lors de la création de la notification: {e}")
        
        return user


class CustomRegisterSerializer(RegisterSerializer):
    username = serializers.CharField(required=True, max_length=150)

    def validate_username(self, username):
        return username

    def get_cleaned_data(self):
        data = super().get_cleaned_data()
        data["username"] = self.validated_data.get("username", "")
        return data

    def custom_signup(self, request, user):
        if not Patient.objects.filter(user=user).exists():
            Patient.objects.create(
                user=user,
                username=self.validated_data.get("username", f"user_{user.id}")
            )


class CustomLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class CustomTokenSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Token
        fields = ["key", "user"]