# 🤖 AUTOMATISATION DES RAPPELS PAR EMAIL

## 📋 DESCRIPTION

Configuration complète pour automatiser l'envoi des rappels 24h avant les rendez-vous médicaux.

---

## 🪟 CONFIGURATION WINDOWS

### 1. Script Automatique
Exécutez le script de configuration :
```cmd
setup_rappels_windows.bat
```

### 2. Configuration Manuelle (Task Scheduler)

#### Étape 1: Ouvrir le Planificateur de tâches
- `Win + R` → `taskschd.msc` → Entrée

#### Étape 2: Créer la tâche
1. **Actions** → **Créer une tâche**
2. **Général**:
   - Nom: `Rappels Rendez-vous Hopital`
   - Description: `Envoi automatique des rappels 24h avant RDV`
   - Cocher `Exécuter même si l'utilisateur n'est pas connecté`

3. **Déclencheurs**:
   - **Nouveau** → **Quotidien**
   - Heure: `09:00:00`
   - Répéter tous les: `1 jour`

4. **Actions**:
   - **Nouveau** → **Démarrer un programme**
   - Programme/script: `C:\chemin\vers\rendezvous_back\run_rappels.bat`

5. **Conditions**:
   - Décocher `Démarrer la tâche uniquement si l'ordinateur est alimenté par le secteur`

6. **Paramètres**:
   - Cocher `Autoriser l'exécution de la tâche à la demande`
   - Arrêter la tâche si elle exécute plus de: `1 heure`

#### Étape 3: Tester
- Clic droit sur la tâche → **Exécuter**
- Vérifier dans l'onglet **Historique**

---

## 🐧 CONFIGURATION LINUX/MAC

### 1. Script Automatique
```bash
chmod +x setup_rappels_linux.sh
./setup_rappels_linux.sh
```

### 2. Configuration Manuelle (Cron)

#### Étape 1: Ouvrir crontab
```bash
crontab -e
```

#### Étape 2: Ajouter la ligne
```bash
# Tous les jours à 09:00 - Rappels rendez-vous
0 9 * * * /chemin/vers/rendezvous_back/run_rappels.sh >> /chemin/vers/logs/rappels.log 2>&1
```

#### Étape 3: Vérifier
```bash
# Voir les tâches cron
crontab -l

# Vérifier les logs
tail -f /chemin/vers/logs/rappels.log
```

---

## 📁 FICHIERS CRÉÉS

### Scripts principaux
- `setup_rappels_windows.bat` - Configuration Windows
- `setup_rappels_linux.sh` - Configuration Linux/Mac
- `run_rappels.bat` - Script d'exécution Windows
- `run_rappels.sh` - Script d'exécution Linux/Mac

### Logs
- Windows: Event Viewer → Windows Logs → Application
- Linux: `/var/log/syslog` ou `/var/log/cron.log`
- Mac: `/var/log/cron.log`

---

## 🧪 TESTS

### Test manuel
```bash
# Windows
run_rappels.bat

# Linux/Mac
./run_rappels.sh
```

### Test avec date spécifique
```bash
# Créer un rendez-vous de test pour demain
python test_rappels_simple.py

# Exécuter les rappels
python manage.py rappel_rdv
```

---

## 🔧 DÉPANNAGE

### Problèmes courants

#### 1. "Python n'est pas trouvé"
**Windows:**
- Vérifier que Python est dans le PATH
- Utiliser le chemin complet: `C:\Python39\python.exe`

**Linux/Mac:**
- Utiliser `python3` au lieu de `python`
- Vérifier: `which python3`

#### 2. "Django n'est pas configuré"
**Solution:**
```bash
# Activer l'environnement virtuel
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

#### 3. Permissions refusées
**Linux/Mac:**
```bash
chmod +x run_rappels.sh
```

**Windows:**
- Exécuter en tant qu'administrateur
- Vérifier les permissions du dossier

#### 4. Emails non envoyés
**Vérifications:**
- Configuration SMTP dans `.env`
- Test: `python test_email_simple.py`
- Logs: `python manage.py rappel_rdv`

---

## 📊 MONITORING

### Logs d'exécution
```bash
# Créer un dossier de logs
mkdir logs

# Configurer les logs dans cron
0 9 * * * /path/run_rappels.sh >> /path/logs/rappels_$(date +\%Y\%m\%d).log 2>&1
```

### Surveillance
- **Fréquence**: Quotidienne à 09:00
- **Durée estimée**: < 5 minutes
- **Alertes**: En cas d'échec, vérifier les logs

---

## 🚀 DÉPLOIEMENT EN PRODUCTION

### Prérequis
- ✅ Python 3.8+ installé
- ✅ Environnement virtuel configuré
- ✅ Base de données accessible
- ✅ SMTP fonctionnel

### Vérification avant déploiement
```bash
# 1. Test de configuration
python manage.py check

# 2. Test d'email
python test_email_simple.py

# 3. Test de rappel
python manage.py rappel_rdv

# 4. Test d'automatisation
./run_rappels.sh  # ou run_rappels.bat
```

### Validation
- ✅ Email de rappel reçu
- ✅ Logs sans erreur
- ✅ Tâche planifiée active

---

## 🎯 BONNES PRATIQUES

### Sécurité
- Utiliser un utilisateur dédié pour les tâches
- Limiter les permissions du script
- Ne pas stocker de mots de passe en clair

### Performance
- Exécuter pendant les heures creuses
- Surveiller l'utilisation mémoire/CPU
- Nettoyer les vieux logs régulièrement

### Maintenance
- Vérifier les logs hebdomadairement
- Tester la configuration mensuellement
- Mettre à jour les scripts si nécessaire

---

## 📞 SUPPORT

En cas de problème:
1. Vérifier les logs d'exécution
2. Tester manuellement la commande
3. Vérifier la configuration SMTP
4. Consulter la documentation complète

---

**✅ L'automatisation des rappels est maintenant configurée et prête pour la production !**
