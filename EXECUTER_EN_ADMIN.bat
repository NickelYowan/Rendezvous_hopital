@echo off
REM ==========================================
REM EXECUTER EN TANT QU'ADMINISTRATEUR
REM ==========================================

echo 🔐 DEMANDE DE PRIVILEGES ADMINISTRATEUR
echo ==========================================

REM Vérifier si nous sommes déjà en admin
net session >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Deja execute en tant qu'administrateur
    echo.
    goto :create_task
)

echo Demande d'elevation des privileges...
powershell -Command "Start-Process '%~f0' -Verb RunAs"
exit /b

:create_task
echo Creation de la tache planifiee...
echo.

REM Chemin du script
set SCRIPT_PATH=%~dp0run_rappels.bat

REM Supprimer l'ancienne tâche
schtasks /delete /tn "Rappels Rendez-vous Hopital" /f >nul 2>&1

REM Créer la nouvelle tâche
schtasks /create /tn "Rappels Rendez-vous Hopital" /tr "%SCRIPT_PATH%" /sc daily /st 09:00 /ru "SYSTEM" /f

if %errorlevel% equ 0 (
    echo.
    echo ✅ TACHE PLANIFIEE CREEE AVEC SUCCES!
    echo ==========================================
    echo Nom: Rappels Rendez-vous Hopital
    echo Frequence: Quotidien a 09:00
    echo Script: %SCRIPT_PATH%
    echo ==========================================
    echo.
    echo Test immediat...
    schtasks /run /tn "Rappels Rendez-vous Hopital"
    
    if %errorlevel% equ 0 (
        echo ✅ Test demarre avec succes!
        timeout /t 2 /nobreak >nul
        echo.
        echo Statut de la tache:
        schtasks /query /tn "Rappels Rendez-vous Hopital" /fo list | findstr "Status"
    )
) else (
    echo ❌ Erreur lors de la creation de la tache
    echo.
    echo Instructions manuelles disponibles dans:
    echo INSTRUCTIONS_FINALES.md
)

echo.
echo Appuyez sur une touche pour quitter...
pause >nul
