"""
Configuration centralisée pour le Bot IA Messenger
"""
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()


class Config:
    """Configuration de l'application"""
    
    # Meta/Facebook Messenger
    META_PAGE_ACCESS_TOKEN = os.getenv("META_PAGE_ACCESS_TOKEN")
    META_VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN", "mon_token_secret")
    META_APP_SECRET = os.getenv("META_APP_SECRET")
    
    # API Messenger
    MESSENGER_API_URL = "https://graph.facebook.com/v18.0/me/messages"
    
    # LLM Configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # "openai" ou "gemini"
    
    # OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # Google Gemini
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-pro")
    
    # Serveur
    PORT = int(os.getenv("PORT", 5000))
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
    
    # Limites
    MAX_RESPONSE_LENGTH = 2000  # Limite de caractères pour Messenger
    CONVERSATION_HISTORY_LIMIT = 10  # Nombre de messages à garder en mémoire


# Instance globale
config = Config()
