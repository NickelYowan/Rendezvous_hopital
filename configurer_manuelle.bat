@echo off
REM ==========================================
REM CONFIGURATION MANUELLE TASK SCHEDULER
REM ==========================================

echo Configuration manuelle du Task Scheduler pour les rappels
echo ==========================================================
echo.

REM Afficher les informations importantes
echo INFORMATIONS DE CONFIGURATION:
echo - Nom de la tache: Rappels Rendez-vous Hopital
echo - Description: Envoi automatique des rappels 24h avant les rendez-vous
echo - Frequence: Quotidien a 09:00
echo - Programme: %~dp0run_rappels.bat
echo.

REM Vérifier que le script existe
if not exist "%~dp0run_rappels.bat" (
    echo ERREUR: Le script run_rappels.bat n'existe pas
    echo Execution de setup_rappels_windows.bat d'abord...
    call setup_rappels_windows.bat
)

echo.
echo ETAPES DE CONFIGURATION MANUELLE:
echo ==================================
echo.
echo 1. Appuyez sur Win + R
echo 2. Tapez: taskschd.msc
echo 3. Appuyez sur Entree
echo.
echo 4. Dans le Task Scheduler:
echo    - Clic droit sur "Task Scheduler Library"
echo    - "Create Task" (Creer une tache)
echo.
echo 5. Onglet "General":
echo    - Name: Rappels Rendez-vous Hopital
echo    - Description: Envoi automatique des rappels 24h avant les rendez-vous
echo    - Cocher: "Run whether user is logged on or not"
echo    - Cocher: "Run with highest privileges"
echo.
echo 6. Onglet "Triggers":
echo    - "New" (Nouveau)
echo    - Begin the task: "On a schedule"
echo    - Settings: "Daily"
echo    - Start time: 09:00:00
echo    - OK
echo.
echo 7. Onglet "Actions":
echo    - "New" (Nouveau)
echo    - Action: "Start a program"
echo    - Program/script: %~dp0run_rappels.bat
echo    - OK
echo.
echo 8. Onglet "Conditions":
echo    - Decocher: "Start the task only if the computer is on AC power"
echo.
echo 9. Onglet "Settings":
echo    - Cocher: "Allow task to be run on demand"
echo    - Stop the task if it runs longer than: 1 hour
echo    - OK
echo.
echo 10. Enregistrer la tache (mot de passe Windows requis)
echo.

echo Test du script de rappel:
echo ==========================
call run_rappels.bat

echo.
echo ==========================================================
echo CONFIGURATION PRETE!
echo ==========================================================
echo.
echo N'oubliez pas de configurer le Task Scheduler manuellement
echo avec les etapes ci-dessus.
echo.
echo Pour verifier que tout fonctionne:
echo - Ouvrir Task Scheduler
echo - Chercher "Rappels Rendez-vous Hopital"
echo - Clic droit -> Exécuter
echo - Vérifier l'onglet Historique
echo.
pause
