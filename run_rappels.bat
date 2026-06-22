@echo off
cd /d "C:\Users\nicke\Documents\Memoire Soutenance\Rendezvous_hopital_project\rendezvous_back\"
echo Exécution des rappels de rendez-vous - %date% %time%
python manage.py rappel_rdv
echo Rappels terminés - %date% %time%
