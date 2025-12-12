"""
Bot IA Messenger pour Entreprise
Application Flask principale avec webhooks Messenger
"""
import logging
from flask import Flask, request, jsonify
from config import config
from services import MessengerService, LLMService
from knowledge import WELCOME_MESSAGE, ERROR_MESSAGE

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialisation de l'application Flask
app = Flask(__name__)

# Initialisation des services
messenger = MessengerService()
llm = LLMService()


# ============================================================
#                     ROUTES WEBHOOK
# ============================================================

@app.route("/", methods=["GET"])
def home():
    """Page d'accueil simple pour vérifier que le serveur fonctionne"""
    return jsonify({
        "status": "running",
        "message": "AI Messenger Bot - Running",
        "endpoints": {
            "webhook": "/webhook",
            "health": "/health"
        }
    })


@app.route("/health", methods=["GET"])
def health():
    """Endpoint de health check"""
    return jsonify({"status": "healthy"})


@app.route("/webhook", methods=["GET"])
def webhook_verify():
    """
    Endpoint de vérification du webhook par Meta
    
    Meta envoie une requête GET avec:
    - hub.mode: doit être "subscribe"
    - hub.verify_token: votre token de vérification
    - hub.challenge: le challenge à renvoyer si la vérification réussit
    """
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    
    logger.info(f"Webhook verification: mode={mode}, token={token}")
    
    if mode == "subscribe" and token == config.META_VERIFY_TOKEN:
        logger.info("Webhook vérifié avec succès!")
        return challenge, 200
    else:
        logger.warning("Échec de la vérification du webhook")
        return "Forbidden", 403


@app.route("/webhook", methods=["POST"])
def webhook_receive():
    """
    Endpoint pour recevoir les messages de Messenger
    
    Meta envoie les événements sous forme de JSON avec la structure:
    {
        "object": "page",
        "entry": [
            {
                "id": "<PAGE_ID>",
                "messaging": [
                    {
                        "sender": {"id": "<PSID>"},
                        "recipient": {"id": "<PAGE_ID>"},
                        "message": {"text": "..."}
                    }
                ]
            }
        ]
    }
    """
    data = request.get_json()
    
    logger.info(f"Webhook reçu: {data}")
    
    if data.get("object") != "page":
        return "Not Found", 404
    
    # Traiter chaque entrée
    for entry in data.get("entry", []):
        for messaging_event in entry.get("messaging", []):
            sender_id = messaging_event.get("sender", {}).get("id")
            
            if not sender_id:
                continue
            
            # Traiter les différents types d'événements
            if "message" in messaging_event:
                handle_message(sender_id, messaging_event["message"])
            elif "postback" in messaging_event:
                handle_postback(sender_id, messaging_event["postback"])
    
    return "OK", 200


# ============================================================
#                  GESTIONNAIRES D'ÉVÉNEMENTS
# ============================================================

def handle_message(sender_id: str, message: dict):
    """
    Traite un message reçu
    
    Args:
        sender_id: ID de l'expéditeur (PSID)
        message: Objet message de Messenger
    """
    # Ignorer les échos (messages envoyés par nous-mêmes)
    if message.get("is_echo"):
        return
    
    # Récupérer le texte du message
    text = message.get("text", "").strip()
    
    if not text:
        # Si pas de texte (image, sticker, etc.), envoyer un message par défaut
        messenger.send_message(
            sender_id,
            "Je ne peux traiter que les messages texte pour le moment. 📝\n"
            "Comment puis-je vous aider ?"
        )
        return
    
    logger.info(f"Message reçu de {sender_id}: {text}")
    
    # Commandes spéciales
    text_lower = text.lower()
    
    if text_lower in ["bonjour", "salut", "hi", "hello", "hey", "coucou"]:
        # Message de bienvenue
        messenger.send_message(sender_id, WELCOME_MESSAGE)
        return
    
    if text_lower in ["aide", "help", "menu"]:
        # Envoyer le menu avec quick replies
        messenger.send_quick_replies(
            sender_id,
            "Voici ce que je peux faire pour vous :",
            [
                {"title": "🛠️ Services", "payload": "SERVICES"},
                {"title": "💰 Pricing", "payload": "PRICING"},
                {"title": "⏰ Hours", "payload": "HOURS"},
                {"title": "📞 Contact", "payload": "CONTACT"}
            ]
        )
        return
    
    if text_lower in ["reset", "recommencer", "nouveau"]:
        # Effacer l'historique de conversation
        llm.clear_history(sender_id)
        messenger.send_message(
            sender_id,
            "🔄 Conversation réinitialisée !\n\nComment puis-je vous aider ?"
        )
        return
    
    # Envoyer l'indicateur de frappe
    messenger.send_typing_indicator(sender_id, "typing_on")
    
    try:
        # Obtenir la réponse de l'IA
        response = llm.get_response(sender_id, text)
        
        # Envoyer la réponse
        messenger.send_message(sender_id, response)
        
    except Exception as e:
        logger.error(f"Erreur lors du traitement du message: {e}")
        messenger.send_message(sender_id, ERROR_MESSAGE)
    
    finally:
        # Arrêter l'indicateur de frappe
        messenger.send_typing_indicator(sender_id, "typing_off")


def handle_postback(sender_id: str, postback: dict):
    """
    Traite un postback (clic sur bouton)
    
    Args:
        sender_id: ID de l'expéditeur
        postback: Objet postback de Messenger
    """
    payload = postback.get("payload", "")
    
    logger.info(f"Postback reçu de {sender_id}: {payload}")
    
    # Réponses prédéfinies pour les payloads
    responses = {
        "SERVICES": (
            "🛠️ **Our Services**\n\n"
            "[Customize this with your services]\n\n"
            "• Service 1\n"
            "• Service 2\n"
            "• Service 3\n\n"
            "Would you like more details about any service?"
        ),
        "PRICING": (
            "💰 **Pricing**\n\n"
            "[Customize this with your pricing]\n\n"
            "• Basic: $XX/month\n"
            "• Pro: $XX/month\n"
            "• Enterprise: Contact us\n\n"
            "Any other questions?"
        ),
        "HOURS": (
            "⏰ **Business Hours**\n\n"
            "Monday - Friday: 9:00 AM - 5:00 PM\n"
            "Saturday: 9:00 AM - 12:00 PM\n"
            "Sunday: Closed"
        ),
        "CONTACT": (
            "📞 **Contact Us**\n\n"
            "**Phone:** +1 (XXX) XXX-XXXX\n"
            "**Email:** contact@yourcompany.com\n"
            "**Website:** www.yourcompany.com\n\n"
            "**Hours:**\n"
            "Mon-Fri: 9AM - 5PM\n"
            "Sat: 9AM - 12PM"
        ),
        "GET_STARTED": WELCOME_MESSAGE
    }
    
    response = responses.get(payload)
    
    if response:
        messenger.send_message(sender_id, response)
    else:
        # Payload inconnu, utiliser l'IA
        messenger.send_typing_indicator(sender_id, "typing_on")
        ai_response = llm.get_response(sender_id, payload)
        messenger.send_message(sender_id, ai_response)
        messenger.send_typing_indicator(sender_id, "typing_off")


# ============================================================
#                     POINT D'ENTRÉE
# ============================================================

if __name__ == "__main__":
    logger.info(f"Démarrage du serveur sur le port {config.PORT}")
    logger.info(f"Provider LLM configuré: {config.LLM_PROVIDER}")
    
    app.run(
        host="0.0.0.0",
        port=config.PORT,
        debug=config.DEBUG
    )
