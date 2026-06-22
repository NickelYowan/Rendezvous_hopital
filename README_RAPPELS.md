# 🏥 SYSTÈME DE RAPPELS PAR EMAIL - RENDEZ-VOUS

## 📋 DESCRIPTION

Le système de rappels envoie automatiquement un email aux patients **24h avant** leur rendez-vous médical confirmé.

## ⚙️ FONCTIONNEMENT

### 1. Commande de gestion
- **Fichier** : `rendezvous_hopital/management/commands/rappel_rdv.py`
- **Commande** : `python manage.py rappel_rdv`
- **Fréquence** : 24h avant le rendez-vous (1 jour avant)

### 2. Logique d'envoi
```python
# Récupère les rendez-vous confirmés pour demain
target_date = date.today() + timedelta(days=1)
rdvs = RendezVous.objects.filter(creneau__date=target_date, statut="Confirmé")
```

### 3. Contenu de l'email
- **Sujet** : "🏥 RAPPEL : Votre rendez-vous médical demain"
- **Destinataire** : Email du patient (depuis le modèle User)
- **Informations incluses** :
  - Date et heure du rendez-vous
  - Nom du médecin
  - Service hospitalier
  - Spécialité
  - Instructions pratiques

## 🚀 CONFIGURATION AUTOMATIQUE

### Option 1 : Cron Job (Recommandé pour production)
```bash
# Exécuter tous les jours à 9h du matin
0 9 * * * cd /chemin/vers/rendezvous_back && python manage.py rappel_rdv
```

### Option 2 : Windows Task Scheduler
```cmd
# Créer une tâche planifiée qui exécute :
cd C:\Users\nicke\Documents\Memoire Soutenance\Rendezvous_hopital_project\rendezvous_back
python manage.py rappel_rdv
```

### Option 3 : Django Crontab (si installé)
```python
# Dans settings.py
CRONJOBS = [
    ('0 9 * * *', 'rendezvous_hopital.management.commands.rappel_rdv')
]
```

## 🧪 TESTS

### 1. Tester manuellement
```bash
cd rendezvous_back
python manage.py rappel_rdv
```

### 2. Créer un rendez-vous de test
```python
# Dans le shell Django
python manage.py shell

from rendezvous_hopital.models import RendezVous, Creneau, CustomUser
from datetime import date, timedelta

# Créer un rendez-vous pour demain
demain = date.today() + timedelta(days=1)
patient = CustomUser.objects.get(email='patient@test.com')

# Créer un créneau de test (si nécessaire)
# Puis créer le rendez-vous
rdv = RendezVous.objects.create(
    reservant=patient,
    creneau=creneau_test,
    statut="Confirmé",
    specialite="Test"
)
```

## 📧 CONFIGURATION EMAIL

L'envoi d'emails utilise la configuration SMTP dans `settings.py` :

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'votre_email@gmail.com'
EMAIL_HOST_PASSWORD = 'votre_mot_de_passe_app'
DEFAULT_FROM_EMAIL = 'hopital@domaine.com'
```

## 🔧 PERSONNALISATION

### Modifier le délai de rappel
Dans `rappel_rdv.py`, modifier :
```python
# Pour 48h avant :
target_date = date.today() + timedelta(days=2)

# Pour 12h avant (plus complexe, nécessite gestion des heures) :
from datetime import datetime, timedelta
target_datetime = datetime.now() + timedelta(hours=12)
```

### Personnaliser le message
Modifier le template dans la section `message` de la commande.

## 📊 MONITORING

### Logs d'exécution
La commande affiche dans la console :
- ✅ Succès : "Email de rappel 24h envoyé à email@patient.com"
- ❌ Erreur : "Erreurr envoi email à email@patient.com"
- ⚠️  Avertissement : "Pas d'email disponible"

### Statistiques
Pour ajouter des statistiques, créer un modèle de suivi :
```python
class RappelEnvoye(models.Model):
    rendezvous = models.ForeignKey(RendezVous, on_delete=models.CASCADE)
    date_envoi = models.DateTimeField(auto_now_add=True)
    email_patient = models.EmailField()
    succes = models.BooleanField()
```

## 🚨 DÉPANNAGE

### Problèmes courants
1. **Emails non envoyés** : Vérifier la configuration SMTP
2. **Aucun rendez-vous trouvé** : Vérifier les statuts et dates
3. **Permissions** : S'assurer que la commande peut accéder à la base

### Vérifier la configuration
```bash
# Tester l'envoi d'email
python manage.py shell
from django.core.mail import send_mail
send_mail('Test', 'Message test', 'from@example.com', ['to@example.com'])
```

## 📈 AMÉLIORATIONS FUTURES

1. **Rappels SMS** : Intégration avec un service SMS
2. **Rappels multiples** : 7 jours avant, 24h avant, 2h avant
3. **Personnalisation par service** : Messages différents selon les services
4. **Confirmation de lecture** : Savoir si le patient a bien reçu l'email
5. **Interface admin** : Gérer les rappels depuis l'interface admin

---

## ✅ STATUT ACTUEL

- ✅ Commande de rappel fonctionnelle
- ✅ Envoi 24h avant le rendez-vous
- ✅ Message professionnel et complet
- ✅ Gestion des erreurs
- ⏳ Automatisation à configurer (cron/tâche planifiée)
- ⏳ Monitoring avancé à implémenter
