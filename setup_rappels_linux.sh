#!/bin/bash
# ==========================================
# CONFIGURATION AUTOMATISATION RAPPELS LINUX/MAC
# ==========================================

echo "Configuration de l'automatisation des rappels pour Linux/Mac..."
echo

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    echo "ERREUR: Python3 n'est pas installé"
    exit 1
fi

echo "Python trouvé: $(python3 --version)"

# Vérifier si Django est accessible
cd "$(dirname "$0")"
if ! python3 manage.py check &> /dev/null; then
    echo "ERREUR: Django n'est pas correctement configuré"
    echo "Veuillez d'abord activer l'environnement virtuel:"
    echo "source venv/bin/activate"
    exit 1
fi

echo "Django configuration OK"
echo

# Créer le script de rappel
echo "Création du script de rappel..."
cat > run_rappels.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "Exécution des rappels de rendez-vous - $(date)"
python3 manage.py rappel_rdv
echo "Rappels terminés - $(date)"
EOF

chmod +x run_rappels.sh
echo "Script run_rappels.sh créé et rendu exécutable"
echo

# Afficher les instructions pour cron
echo "=========================================="
echo "INSTRUCTIONS POUR CRON:"
echo "=========================================="
echo
echo "1. Ouvrir crontab:"
echo "   crontab -e"
echo
echo "2. Ajouter la ligne suivante pour exécuter tous les jours à 09:00:"
echo "   0 9 * * * $(pwd)/run_rappels.sh"
echo
echo "3. Sauvegarder et quitter"
echo
echo "Pour vérifier les tâches cron existantes:"
echo "   crontab -l"
echo
echo "Pour voir les logs des exécutions:"
echo "   grep CRON /var/log/syslog  # Linux"
echo "   grep run_rappels /var/log/cron.log  # Mac"
echo

# Test immédiat du script de rappel
echo "Test immédiat du script de rappel:"
echo "------------------------------------"
./run_rappels.sh

echo
echo "=========================================="
echo "CONFIGURATION TERMINEE"
echo "=========================================="
echo "N'oubliez pas de configurer cron manuellement!"
echo
