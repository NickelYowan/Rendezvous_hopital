#!/usr/bin/env python
"""
Script de backup automatique de la base de données PostgreSQL
Hôpital Rendezvous - Production
"""

import os
import sys
import subprocess
import datetime
import shutil
from pathlib import Path

# Configuration
DB_NAME = "rendezvous_db"
DB_USER = "postgres"
DB_HOST = "localhost"
DB_PORT = "5432"

# Répertoires
BACKUP_DIR = Path(__file__).parent.parent / "backups"
BACKUP_DIR.mkdir(exist_ok=True)

# Nombre de jours à conserver les backups
RETENTION_DAYS = 7

def create_backup():
    """Crée un backup de la base de données"""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"rendezvous_db_backup_{timestamp}.sql"
    
    print(f"🔄 Création du backup: {backup_file}")
    
    try:
        # Commande pg_dump
        cmd = [
            "pg_dump",
            f"--host={DB_HOST}",
            f"--port={DB_PORT}",
            f"--username={DB_USER}",
            f"--dbname={DB_NAME}",
            f"--file={backup_file}",
            "--verbose",
            "--no-password",
            "--format=custom",
            "--compress=9"
        ]
        
        # Exécuter la commande
        env = os.environ.copy()
        env["PGPASSWORD"] = os.getenv('POSTGRES_PASSWORD', '101500NI')
        
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Backup créé avec succès: {backup_file}")
            print(f"📊 Taille: {backup_file.stat().st_size / 1024 / 1024:.2f} MB")
            return backup_file
        else:
            print(f"❌ Erreur lors du backup: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Exception lors du backup: {e}")
        return None

def cleanup_old_backups():
    """Supprime les anciens backups"""
    print(f"🧹 Nettoyage des backups de plus de {RETENTION_DAYS} jours...")
    
    cutoff_date = datetime.datetime.now() - datetime.timedelta(days=RETENTION_DAYS)
    deleted_count = 0
    
    for backup_file in BACKUP_DIR.glob("rendezvous_db_backup_*.sql"):
        file_date = datetime.datetime.strptime(backup_file.stem.split("_")[-1], "%Y%m%d%H%M%S")
        
        if file_date < cutoff_date:
            try:
                backup_file.unlink()
                print(f"🗑️  Supprimé: {backup_file}")
                deleted_count += 1
            except Exception as e:
                print(f"❌ Erreur suppression {backup_file}: {e}")
    
    print(f"✅ Nettoyage terminé. {deleted_count} fichiers supprimés.")

def verify_backup(backup_file):
    """Vérifie l'intégrité du backup"""
    if not backup_file or not backup_file.exists():
        return False
    
    try:
        # Vérifier que le fichier n'est pas vide
        if backup_file.stat().st_size == 0:
            print("❌ Le fichier de backup est vide")
            return False
        
        # Vérifier avec pg_restore (dry run)
        cmd = [
            "pg_restore",
            f"--host={DB_HOST}",
            f"--port={DB_PORT}",
            f"--username={DB_USER}",
            "--list",
            str(backup_file)
        ]
        
        env = os.environ.copy()
        env["PGPASSWORD"] = os.getenv('POSTGRES_PASSWORD', '101500NI')
        
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Intégrité du backup vérifiée")
            return True
        else:
            print(f"❌ Erreur vérification intégrité: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Exception vérification: {e}")
        return False

def main():
    """Fonction principale"""
    print("🏥 Hôpital Rendezvous - Backup Base de Données")
    print("=" * 50)
    
    # Créer le backup
    backup_file = create_backup()
    
    if backup_file:
        # Vérifier l'intégrité
        if verify_backup(backup_file):
            # Nettoyer les anciens backups
            cleanup_old_backups()
            print("🎉 Backup terminé avec succès!")
        else:
            print("❌ Backup échoué lors de la vérification")
            sys.exit(1)
    else:
        print("❌ Échec de la création du backup")
        sys.exit(1)

if __name__ == "__main__":
    main()
