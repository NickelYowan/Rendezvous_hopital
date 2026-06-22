"""
Utilitaires pour envoyer des notifications via WebSocket
"""

from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

def send_notification_to_user(user_id, notification_data):
    """
    Envoyer une notification à un utilisateur spécifique via WebSocket
    
    Args:
        user_id: ID de l'utilisateur destinataire
        notification_data: Dictionnaire contenant les données de la notification
    """
    channel_layer = get_channel_layer()
    
    # Nom du groupe pour l'utilisateur
    group_name = f"notifications_{user_id}"
    
    # Envoyer la notification au groupe
    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            'type': 'send_notification',
            'notification': notification_data
        }
    )

def send_unread_count_to_user(user_id, count):
    """
    Envoyer le compteur de notifications non lues à un utilisateur
    
    Args:
        user_id: ID de l'utilisateur
        count: Nombre de notifications non lues
    """
    channel_layer = get_channel_layer()
    
    # Nom du groupe pour l'utilisateur
    group_name = f"notifications_{user_id}"
    
    # Envoyer le compteur au groupe
    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            'type': 'send_unread_count',
            'count': count
        }
    )
