"""
WebSocket consumers for rendezvous_hopital project.
"""

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """Connexion au WebSocket"""
        # Extraire le token des paramètres de l'URL
        query_string = self.scope.get('query_string', b'').decode()
        token = None
        
        for param in query_string.split('&'):
            if param.startswith('token='):
                token = param.split('=', 1)[1]
                break
        
        if not token:
            await self.close()
            return
        
        # Authentifier manuellement l'utilisateur avec le token
        from rest_framework.authtoken.models import Token
        from django.contrib.auth import get_user_model
        
        try:
            token_obj = await database_sync_to_async(Token.objects.get)(key=token)
            self.user = await database_sync_to_async(getattr)(token_obj, 'user')
            
            # Vérifier que l'utilisateur est actif
            if not self.user.is_active:
                await self.close()
                return
                
        except Token.DoesNotExist:
            await self.close()
            return
        
        # Créer un groupe personnel pour l'utilisateur
        self.user_group_name = f"notifications_{self.user.id}"
        
        # Rejoindre le groupe
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Envoyer les notifications non lues au chargement
        await self.send_unread_notifications()
    
    async def disconnect(self, close_code):
        """Déconnexion du WebSocket"""
        if hasattr(self, 'user_group_name'):
            await self.channel_layer.group_discard(
                self.user_group_name,
                self.channel_name
            )
    
    async def send_notification(self, event):
        """Envoyer une notification au client"""
        notification = event['notification']
        
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification': notification
        }))
    
    async def send_unread_count(self, event):
        """Envoyer le compteur de notifications non lues"""
        count = event['count']
        
        await self.send(text_data=json.dumps({
            'type': 'unread_count',
            'count': count
        }))
    
    @database_sync_to_async
    def get_unread_notifications(self):
        """Récupérer les notifications non lues de l'utilisateur"""
        from rendezvous_hopital.models import Notification
        
        notifications = Notification.objects.filter(
            destinataire=self.user,
            lu=False
        ).order_by('-date')[:10]  # Les 10 plus récentes
        
        return [
            {
                'id': notif.id,
                'titre': notif.titre,
                'message': notif.message,
                'type_notif': notif.type_notif,
                'date': notif.date.isoformat(),
                'action_label': notif.action_label,
                'action_lien': notif.action_lien,
                'lu': notif.lu
            }
            for notif in notifications
        ]
    
    @database_sync_to_async
    def get_unread_count(self):
        """Récupérer le nombre de notifications non lues"""
        from rendezvous_hopital.models import Notification
        return Notification.objects.filter(
            destinataire=self.user,
            lu=False
        ).count()
    
    async def send_unread_notifications(self):
        """Envoyer les notifications non lues au chargement"""
        notifications = await self.get_unread_notifications()
        
        await self.send(text_data=json.dumps({
            'type': 'initial_notifications',
            'notifications': notifications
        }))
        
        # Envoyer le compteur
        count = await self.get_unread_count()
        await self.send(text_data=json.dumps({
            'type': 'unread_count',
            'count': count
        }))
