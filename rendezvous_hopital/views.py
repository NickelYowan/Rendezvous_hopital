from rest_framework import viewsets
from .models import RendezVous, Document, Notification
from .serializers import RendezVousSerializer, DocumentSerializer
from rest_framework.decorators import api_view, action
from rest_framework.response import Response

class RendezVousViewSet(viewsets.ModelViewSet):
    queryset = RendezVous.objects.all()
    serializer_class = RendezVousSerializer

    @action(detail=True, methods=["post"])
    def refuser(self, request, pk=None):
        rendezvous = self.get_object()
        rendezvous.statut = "Créneau indisponible"
        rendezvous.save()
        Notification.objects.create(
            patient_nom=rendezvous.patient_nom,
            message="Votre créneau proposé est indisponible. Merci de choisir un créneau disponible ou de reproposer."
        )
        return Response({"status": "Rendez-vous refusé, notification envoyée"})


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer


@api_view(["GET"])
def creneaux_disponibles(request):
    slots = [
        {"id": 1, "datetime": "2026-06-01T09:00"},
        {"id": 2, "datetime": "2026-06-01T11:00"},
        {"id": 3, "datetime": "2026-06-02T14:00"},
    ]
    return Response(slots)
