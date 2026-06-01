from rest_framework import serializers
from .models import RendezVous, Document
from datetime import date, timedelta

class RendezVousSerializer(serializers.ModelSerializer):
    class Meta:
        model = RendezVous
        fields = '__all__'

    def validate(self, data):
        patient_email = data.get("patient_email")
        motif = data.get("motif")
        specialite = data.get("specialite")

        # Cas 1 : créneau choisi (système)
        if data.get("creneau") and not data.get("date_proposee"):
            if RendezVous.objects.filter(
                patient_email=patient_email,
                motif=motif,
                specialite=specialite,
                statut="En cours"
            ).exists():
                raise serializers.ValidationError(
                    "⚠️ Vous avez déjà un rendez-vous actif pour ce motif et ce service."
                )
            data["statut"] = "En cours"

        # Cas 2 : créneau proposé par le patient
        if data.get("date_proposee"):
            if data["date_proposee"] < date.today() + timedelta(days=7):
                raise serializers.ValidationError(
                    "⚠️ La date proposée doit être au moins une semaine après la demande."
                )
            # ✅ pas de vérification de doublon ici
            data["statut"] = "En cours de traitement"

        return data


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = '__all__'
