# Configuration automatique du Task Scheduler pour les rappels
# Exécuter en tant qu'administrateur

Write-Host "🤖 CONFIGURATION AUTOMATIQUE TASK SCHEDULER" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green

# Récupérer le chemin du script
$ScriptPath = Split-Path -Parent $MyInvocation.MyCommand.Definition
$RunScriptPath = Join-Path $ScriptPath "run_rappels.bat"

Write-Host "Chemin du projet: $ScriptPath" -ForegroundColor Yellow
Write-Host "Script d'exécution: $RunScriptPath" -ForegroundColor Yellow

# Vérifier que le script existe
if (-not (Test-Path $RunScriptPath)) {
    Write-Host "❌ Erreur: Le script run_rappels.bat n'existe pas" -ForegroundColor Red
    exit 1
}

# Créer l'action
$Action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$RunScriptPath`""

# Créer le déclencheur (tous les jours à 09:00)
$Trigger = New-ScheduledTaskTrigger -Daily -At 09:00

# Créer les paramètres
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -DontStopOnIdleEnd

# Créer la tâche
Write-Host "Création de la tâche planifiée..." -ForegroundColor Yellow
try {
    Register-ScheduledTask -TaskName "Rappels Rendez-vous Hopital" -Description "Envoi automatique des rappels 24h avant les rendez-vous médicaux" -Action $Action -Trigger $Trigger -Settings $Settings -RunLevel Highest -Force
    Write-Host "✅ Tâche planifiée créée avec succès!" -ForegroundColor Green
} catch {
    Write-Host "❌ Erreur lors de la création de la tâche: $_" -ForegroundColor Red
    exit 1
}

# Vérifier la tâche
Write-Host "Vérification de la tâche..." -ForegroundColor Yellow
$Task = Get-ScheduledTask -TaskName "Rappels Rendez-vous Hopital" -ErrorAction SilentlyContinue

if ($Task) {
    Write-Host "✅ Tâche trouvée et configurée:" -ForegroundColor Green
    Write-Host "  - Nom: $($Task.TaskName)" -ForegroundColor White
    Write-Host "  - Description: $($Task.Description)" -ForegroundColor White
    Write-Host "  - État: $($Task.State)" -ForegroundColor White
    Write-Host "  - Prochaine exécution: $($Task.Triggers.StartBoundary)" -ForegroundColor White
} else {
    Write-Host "❌ Tâche non trouvée" -ForegroundColor Red
    exit 1
}

# Test immédiat
Write-Host "Test immédiat de la tâche..." -ForegroundColor Yellow
try {
    Start-ScheduledTask -TaskName "Rappels Rendez-vous Hopital"
    Write-Host "✅ Tâche démarrée pour test" -ForegroundColor Green
    Start-Sleep -Seconds 3
    
    # Vérifier l'historique
    $History = Get-ScheduledTaskInfo -TaskName "Rappels Rendez-vous Hopital"
    Write-Host "  - Dernière exécution: $($History.LastRunTime)" -ForegroundColor White
    Write-Host "  - Dernier résultat: $($History.LastTaskResult)" -ForegroundColor White
} catch {
    Write-Host "⚠️  Erreur lors du test: $_" -ForegroundColor Yellow
}

Write-Host "==========================================" -ForegroundColor Green
Write-Host "🎉 CONFIGURATION TERMINEE!" -ForegroundColor Green
Write-Host "Les rappels seront envoyés automatiquement tous les jours à 09:00" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Green

# Instructions pour vérifier
Write-Host "Pour vérifier manuellement:" -ForegroundColor Yellow
Write-Host "1. Ouvrir Task Scheduler (taskschd.msc)" -ForegroundColor White
Write-Host "2. Chercher 'Rappels Rendez-vous Hopital'" -ForegroundColor White
Write-Host "3. Vérifier l'onglet 'Historique'" -ForegroundColor White
Write-Host "" -ForegroundColor White
Write-Host "Pour exécuter manuellement:" -ForegroundColor Yellow
Write-Host "右-click sur la tâche → Exécuter" -ForegroundColor White
