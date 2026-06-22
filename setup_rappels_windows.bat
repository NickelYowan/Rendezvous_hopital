@echo off
REM ==========================================
REM CONFIGURATION AUTOMATISATION RAPPELS WINDOWS
REM ==========================================

echo Configuration de l'automatisation des rappels pour Windows...
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installé ou pas dans le PATH
    pause
    exit /b 1
)

echo Python trouvé: 
python --version

REM Vérifier si Django est accessible
cd /d "%~dp0"
python manage.py check >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Django n'est pas correctement configuré
    echo Veuillez d'abord activer l'environnement virtuel:
    echo venv\Scripts\activate
    pause
    exit /b 1
)

echo Django configuration OK
echo.

REM Créer le script de rappel
echo Création du script de rappel...
(
echo @echo off
echo cd /d "%~dp0"
echo echo Exécution des rappels de rendez-vous - %%date%% %%time%%
echo python manage.py rappel_rdv
echo echo Rappels terminés - %%date%% %%time%%
) > run_rappels.bat

echo Script run_rappels.bat créé
echo.

REM Afficher les instructions pour Task Scheduler
echo ==========================================
echo INSTRUCTIONS POUR TASK SCHEDULER:
echo ==========================================
echo.
echo 1. Ouvrir "Task Scheduler" (Planificateur de tâches)
echo 2. Créer une nouvelle tâche
echo 3. Nom: "Rappels Rendez-vous Hopital"
echo 4. Déclencheur: Quotidien à 09:00
echo 5. Action: Démarrer un programme
echo 6. Programme: %cd%\run_rappels.bat
echo 7. Cocher "Exécuter même si l'utilisateur n'est pas connecté"
echo 8. Enregistrer avec le mot de passe Windows
echo.

echo Test immédiat du script de rappel:
echo ------------------------------------
run_rappels.bat

echo.
echo ==========================================
echo CONFIGURATION TERMINEE
echo ==========================================
echo N'oubliez pas de configurer Task Scheduler manuellement!
echo.
pause
