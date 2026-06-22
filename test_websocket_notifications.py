#!/usr/bin/env python
"""
Script de test pour les notifications WebSocket en temps réel
"""

import os
import sys
import django
import asyncio
import websockets
import json
import requests
from datetime import datetime

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendezvous_hopital.settings')
django.setup()

from django.contrib.auth import get_user_model
from rendezvous_hopital.models import Notification

User = get_user_model()

class WebSocketTester:
    def __init__(self):
        self.ws_url = "ws://localhost:8000/ws/notifications/"
        self.api_url = "http://localhost:8000/api"
        self.admin_token = None
        self.admin_user = None

    def get_auth_token(self, email, password):
        """Obtenir un token d'authentification"""
        response = requests.post(
            f"{self.api_url.replace('/api', '')}/auth/login/",
            json={"email": email, "password": password}
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get('key')
        else:
            print(f"Erreur d'authentification: {response.status_code}")
            print(f"Response: {response.text}")
            return None

    def create_test_user(self):
        """Créer un utilisateur de test pour générer des notifications"""
        try:
            # Créer un médecin de test avec email unique
            import time
            timestamp = int(time.time())
            user_data = {
                "email": f"test_medecin_websocket_{timestamp}@example.com",
                "first_name": "Test",
                "last_name": "WebSocket",
                "password": "password123",
                "role": "medecin",
                "specialite": "Cardiologie",
                "service": 1  # Supposer qu'il y a un service avec ID 1
            }
            
            response = requests.post(
                f"{self.api_url}/users/",
                json=user_data,
                headers={"Authorization": f"Token {self.admin_token}"}
            )
            
            if response.status_code == 201:
                print("Utilisateur de test créé avec succès")
                return True
            else:
                print(f"Erreur création utilisateur: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"Exception lors de la création: {e}")
            return False

    async def test_websocket_connection(self):
        """Tester la connexion WebSocket"""
        try:
            # Construire l'URL avec le token
            ws_url_with_token = f"{self.ws_url}?token={self.admin_token}"
            
            print(f"Connexion à: {ws_url_with_token}")
            
            async with websockets.connect(ws_url_with_token) as websocket:
                print("Connexion WebSocket établie")
                
                # Écouter les messages
                message_count = 0
                timeout = 30  # 30 secondes timeout
                
                while message_count < 5:  # Limiter à 5 messages pour le test
                    try:
                        message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                        data = json.loads(message)
                        message_count += 1
                        
                        print(f"Message #{message_count} recu:")
                        print(f"   Type: {data.get('type')}")
                        
                        if data.get('type') == 'notification':
                            notif = data.get('notification')
                            print(f"   Titre: {notif.get('titre')}")
                            print(f"   Message: {notif.get('message')}")
                            print(f"   Type: {notif.get('type_notif')}")
                            print(f"   Date: {notif.get('date')}")
                        
                        elif data.get('type') == 'unread_count':
                            print(f"   Compteur non lues: {data.get('count')}")
                        
                        elif data.get('type') == 'initial_notifications':
                            notifs = data.get('notifications', [])
                            print(f"   Notifications initiales: {len(notifs)}")
                            
                        print("-" * 50)
                        
                    except asyncio.TimeoutError:
                        # Pas de message reçu, continuer
                        continue
                        
                print(f"Test WebSocket termine - {message_count} messages recus")
                return True
                
        except Exception as e:
            print(f"Erreur WebSocket: {e}")
            return False

    def run_test(self):
        """Exécuter le test complet"""
        print("DEBUT DU TEST DES NOTIFICATIONS WEBSOCKET")
        print("=" * 60)
        
        # 1. Authentification admin
        print("\n1. Authentification admin...")
        self.admin_token = self.get_auth_token("admin@test.com", "admin123")
        
        if not self.admin_token:
            print("Impossible d'obtenir le token admin")
            return False
            
        print("Authentification admin réussie")
        
        # 2. Créer un utilisateur pour générer une notification
        print("\n2. Creation d'un utilisateur de test...")
        if not self.create_test_user():
            print("Impossible de creer l'utilisateur de test")
            return False
            
        print("Utilisateur de test créé")
        
        # 3. Tester WebSocket
        print("\n3. Test de la connexion WebSocket...")
        
        # Lancer le test WebSocket
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(self.test_websocket_connection())
            loop.close()
            
            if result:
                print("\nTEST WEBSOCKET REUSSI")
                print("Les notifications en temps réel fonctionnent correctement!")
            else:
                print("\nTEST WEBSOCKET ECHOUE")
                
            return result
            
        except Exception as e:
            print(f"Erreur lors du test WebSocket: {e}")
            return False

def main():
    """Fonction principale"""
    tester = WebSocketTester()
    
    try:
        success = tester.run_test()
        
        if success:
            print("\nSYSTEME DE NOTIFICATIONS EN TEMPS REEL OPERATIONNEL!")
        else:
            print("\nPROBLEMES DETECTES - Verifiez les logs ci-dessus")
            
    except KeyboardInterrupt:
        print("\n\nTest interrompu par l'utilisateur")
    except Exception as e:
        print(f"\nErreur inattendue: {e}")

if __name__ == "__main__":
    main()
