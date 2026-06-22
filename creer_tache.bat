@echo off
REM ==========================================
REM CREATION AUTOMATIQUE DE TACHE PLANIFIEE
REM ==========================================

echo 🤖 CREATION AUTOMATIQUE DE TACHE PLANIFIEE
echo ==========================================
echo.

REM Récupérer le chemin complet du script
set SCRIPT_PATH=%~dp0run_rappels.bat
set SCRIPT_PATH=%SCRIPT_PATH:\=\\%

echo Configuration de la tache "Rappels Rendez-vous Hopital"
echo Script: %~dp0run_rappels.bat
echo.

REM Supprimer l'ancienne tâche si elle existe
echo Suppression de l'ancienne tache si elle existe...
schtasks /delete /tn "Rappels Rendez-vous Hopital" /f >nul 2>&1

REM Créer la nouvelle tâche
echo Creation de la nouvelle tache planifiee...
schtasks /create /tn "Rappels Rendez-vous Hopital" /tr "\"%~dp0run_rappels.bat\"" /sc daily /st 09:00 /ru "SYSTEM" /f

if %errorlevel% equ 0 (
    echo.
    echo ✅ TACHE PLANIFIEE CREEE AVEC SUCCES!
    echo ==========================================
    echo Nom: Rappels Rendez-vous Hopital
    echo Frequence: Quotidien a 09:00
    echo Utilisateur: SYSTEM
    echo Script: %~dp0run_rappels.bat
    echo ==========================================
    echo.
    echo La tache s'executera automatiquement tous les jours a 09:00
    echo.
    echo Pour verifier:
    echo - Ouvrir Task Scheduler (taskschd.msc)
    echo - Chercher "Rappels Rendez-vous Hopital"
    echo.
    
    REM Test immédiat
    echo Test immediat de la tache...
    schtasks /run /tn "Rappels Rendez-vous Hopital"
    
    if %errorlevel% equ 0 (
        echo ✅ Tache demarree avec succes!
        echo.
        echo Attendre 3 secondes pour voir le resultat...
        timeout /t 3 /nobreak >nul
        
        REM Afficher le statut
        echo Statut de la tache:
        schtasks /query /tn "Rappels Rendez-vous Hopital" /fo list | findstr "Status\|Last Run Time\|Next Run Time"
    ) else (
        echo ⚠️  Erreur lors du demarrage du test
    )
    
) else (
    echo.
    echo ❌ ERREUR LORS DE LA CREATION DE LA TACHE
    echo ==========================================
    echo.
    echo Causes possibles:
    echo - Permissions insuffisantes
    echo - Windows Defender bloquant l'execution
    echo - UAC (User Account Control) actif
    echo.
    echo Solutions:
    echo 1. Executer ce script en tant qu'administrateur
    echo 2. Desactiver temporairement l'antivirus
    echo 3. Configurer manuellement via Task Scheduler
    echo.
    echo Pour configuration manuelle, executer:
    echo configurer_manuelle.bat
)

echo.
echo ==========================================
echo FIN DE LA CONFIGURATION
echo ==========================================
pause
