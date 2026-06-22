#!/usr/bin/env python
"""
Script de restauration de la base de données PostgreSQL
Hôpital Rendezvous - Production
"""

import os
import sys
import subprocess
from pathlib import Path

# Configuration
DB_NAME = "rendezvous_db"
DB_USER = "postgres"
DB_HOST = "localhost"
DB_PORT = "5432"

# Répertoires
BACKUP_DIR = Path(__file__).parent.parent / "backups"

def list_backups():
    """Liste tous les backups disponibles"""
    print("📋 Backups disponibles:")
    backups = list(BACKUP_DIR.glob("rendezvous_db_backup_*.sql"))
    
    if not backups:
        print("❌ Aucun backup trouvé")
        return []
    
    for i, backup in enumerate(sorted(backups, reverse=True), 1):
        size_mb = backup.stat().st_size / 1024 / 1024
        date_str = backup.stem.split("_")[-1]
        formatted_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]} {date_str[8:10]}:{date_str[10:12]}:{date_str[12:14]}"
        print(f"  {i}. {backup.name} ({size_mb:.2f} MB) - {formatted_date}")
    
    return sorted(backups, reverse=True)

def restore_backup(backup_file):
    """Restaure un backup de la base de données"""
    print(f"🔄 Restauration du backup: {backup_file}")
    
    if not backup_file.exists():
        print(f"❌ Le fichier {backup_file} n'existe pas")
        return False
    
    try:
        # Commande pg_restore
        cmd = [
            "pg_restore",
            f"--host={DB_HOST}",
            f"--port={DB_PORT}",
            f"--username={DB_USER}",
            f"--dbname={DB_NAME}",
            "--verbose",
            "--clean",
            "--if-exists",
            "--no-owner",
            "--no-privileges",
            str(backup_file)
        ]
        
        # Exécuter la commande
        env = os.environ.copy()
        env["PGPASSWORD"] = os.getenv('POSTGRES_PASSWORD', '101500NI')
        
        print("⚠️  Attention: Cette opération va remplacer toutes les données actuelles!")
        confirm = input("Continuer? (oui/N): ").lower().strip()
        
        if confirm != 'oui':
            print("❌ Restauration annulée")
            return False
        
        result = subprocess.run(cmd, env=env, text=True)
        
        if result.returncode == 0:
            print(f"✅ Restauration terminée avec succès")
            return True
        else:
            print(f"❌ Erreur lors de la restauration: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Exception lors de la restauration: {e}")
        return False

def main():
    """Fonction principale"""
    print("🏥 Hôpital Rendezvous - Restauration Base de Données")
    print("=" * 55)
    
    # Lister les backups
    backups = list_backups()
    
    if not backups:
        sys.exit(1)
    
    # Sélectionner le backup
    try:
        choice = input(f"\nChoisissez un backup (1-{len(backups)}) ou 'q' pour quitter: ").strip()
        
        if choice.lower() == 'q':
            print("❌ Restauration annulée")
            sys.exit(0)
        
        choice_num = int(choice) - 1
        
        if 0 <= choice_num < len(backups):
            selected_backup = backups[choice_num]
            success = restore_backup(selected_backup)
            
            if success:
                print("🎉 Restauration terminée avec succès!")
            else:
                print("❌ Restauration échouée")
                sys.exit(1)
        else:
            print("❌ Choix invalide")
            sys.exit(1)
            
    except ValueError:
        print("❌ Entrée invalide")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n❌ Restauration annulée")
        sys.exit(0)

if __name__ == "__main__":
    main()
