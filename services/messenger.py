"""
Service d'intégration avec l'API Facebook Messenger
Gère l'envoi de messages et les interactions avec Messenger
"""
import requests
import logging
from config import config

logger = logging.getLogger(__name__)


class MessengerService:
    """Service pour interagir avec l'API Messenger"""
    
    def __init__(self):
        self.api_url = config.MESSENGER_API_URL
        self.access_token = config.META_PAGE_ACCESS_TOKEN
    
    def send_message(self, recipient_id: str, message_text: str) -> bool:
        """
        Envoie un message texte à un utilisateur
        
        Args:
            recipient_id: ID du destinataire (PSID)
            message_text: Texte du message à envoyer
            
        Returns:
            bool: True si le message a été envoyé avec succès
        """
        # Tronquer le message si trop long (limite Messenger: 2000 caractères)
        if len(message_text) > config.MAX_RESPONSE_LENGTH:
            message_text = message_text[:config.MAX_RESPONSE_LENGTH - 3] + "..."
        
        payload = {
            "recipient": {"id": recipient_id},
            "message": {"text": message_text},
            "messaging_type": "RESPONSE"
        }
        
        return self._send_request(payload)
    
    def send_typing_indicator(self, recipient_id: str, action: str = "typing_on") -> bool:
        """
        Envoie un indicateur de frappe (...)
        
        Args:
            recipient_id: ID du destinataire
            action: "typing_on" ou "typing_off"
        """
        payload = {
            "recipient": {"id": recipient_id},
            "sender_action": action
        }
        
        return self._send_request(payload)
    
    def send_quick_replies(self, recipient_id: str, message_text: str, quick_replies: list) -> bool:
        """
        Envoie un message avec des boutons de réponse rapide
        
        Args:
            recipient_id: ID du destinataire
            message_text: Texte du message
            quick_replies: Liste de dict avec 'title' et 'payload'
            
        Example:
            quick_replies = [
                {"title": "Formations", "payload": "FORMATIONS"},
                {"title": "Inscriptions", "payload": "INSCRIPTIONS"}
            ]
        """
        qr_formatted = [
            {
                "content_type": "text",
                "title": qr["title"],
                "payload": qr.get("payload", qr["title"])
            }
            for qr in quick_replies[:13]  # Messenger limite à 13 quick replies
        ]
        
        payload = {
            "recipient": {"id": recipient_id},
            "message": {
                "text": message_text,
                "quick_replies": qr_formatted
            },
            "messaging_type": "RESPONSE"
        }
        
        return self._send_request(payload)
    
    def send_button_template(self, recipient_id: str, text: str, buttons: list) -> bool:
        """
        Envoie un message avec des boutons cliquables
        
        Args:
            recipient_id: ID du destinataire
            text: Texte du message
            buttons: Liste de boutons (max 3)
            
        Example:
            buttons = [
                {"type": "web_url", "title": "Visiter le site", "url": "https://www.cntemad.mg"},
                {"type": "postback", "title": "Contacter", "payload": "CONTACT"}
            ]
        """
        payload = {
            "recipient": {"id": recipient_id},
            "message": {
                "attachment": {
                    "type": "template",
                    "payload": {
                        "template_type": "button",
                        "text": text,
                        "buttons": buttons[:3]  # Messenger limite à 3 boutons
                    }
                }
            },
            "messaging_type": "RESPONSE"
        }
        
        return self._send_request(payload)
    
    def _send_request(self, payload: dict) -> bool:
        """
        Envoie une requête à l'API Messenger
        
        Args:
            payload: Données à envoyer
            
        Returns:
            bool: True si la requête a réussi
        """
        params = {"access_token": self.access_token}
        
        try:
            response = requests.post(
                self.api_url,
                params=params,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"Message envoyé avec succès: {response.json()}")
                return True
            else:
                logger.error(f"Erreur Messenger API: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur de connexion à Messenger API: {e}")
            return False
