from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from rendezvous_hopital.models import RendezVous
from datetime import date, timedelta

class Command(BaseCommand):
    help = "Envoie un rappel aux patients 24h avant leur rendez-vous"

    def handle(self, *args, **kwargs):
        # ✅ Calcul de la date cible (demain = 24h avant)
        target_date = date.today() + timedelta(days=1)

        # ✅ On récupère les rendez-vous confirmés pour cette date
        rdvs = RendezVous.objects.filter(creneau__date=target_date, statut="Confirmé")

        # ✅ Envoi d'un mail à chaque patient concerné
        for rdv in rdvs:
            if rdv.email_patient:
                message = (
                    f"Bonjour {rdv.nom_patient},\n\n"
                    f"Nous vous rappelons que vous avez un rendez-vous confirmé "
                    f"le {rdv.creneau.date.strftime('%d/%m/%Y')} à {rdv.creneau.heure_debut.strftime('%H:%M')} "
                    f"avec Dr. {rdv.creneau.medecin.user.get_full_name()} "
                    f"du service {rdv.specialite}.\n\n"
                    "Merci de vous présenter à l’accueil 15 minutes avant l’heure prévue, "
                    "muni de vos documents nécessaires.\n\n"
                    "Nous restons à votre disposition pour toute information complémentaire.\n\n"
                    "Cordialement,\n"
                    "L’équipe de l’hôpital"
                )

                send_mail(
                    subject="🏥 RAPPEL : Votre rendez-vous médical demain",
                    message=message,
                    from_email="nickely828@gmail.com",  # ton adresse projet
                    recipient_list=[rdv.email_patient],
                    fail_silently=False,
                )

                # ✅ Message affiché dans la console pour suivi
                self.stdout.write(self.style.SUCCESS(
                    f"Email de rappel envoyé à {rdv.email_patient}"
                ))
