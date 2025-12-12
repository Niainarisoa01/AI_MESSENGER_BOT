"""
Service d'intégration avec les LLMs (OpenAI et Google Gemini)
Gère les conversations avec l'IA
"""
import logging
from typing import Optional
from config import config
from knowledge import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

# Stockage simple des conversations en mémoire
# En production, utilisez Redis ou une base de données
conversation_history: dict = {}


class LLMService:
    """Service pour interagir avec les LLMs"""
    
    def __init__(self):
        self.provider = config.LLM_PROVIDER
        self._init_client()
    
    def _init_client(self):
        """Initialise le client LLM selon le provider configuré"""
        if self.provider == "openai":
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=config.OPENAI_API_KEY)
                self.model = config.OPENAI_MODEL
                logger.info(f"Client OpenAI initialisé avec le modèle {self.model}")
            except ImportError:
                logger.error("OpenAI non installé. Installez avec: pip install openai")
                raise
        elif self.provider == "gemini":
            try:
                import google.generativeai as genai
                genai.configure(api_key=config.GOOGLE_API_KEY)
                self.client = genai.GenerativeModel(config.GEMINI_MODEL)
                self.model = config.GEMINI_MODEL
                logger.info(f"Client Gemini initialisé avec le modèle {self.model}")
            except ImportError:
                logger.error("Google Generative AI non installé. Installez avec: pip install google-generativeai")
                raise
        else:
            raise ValueError(f"Provider LLM non supporté: {self.provider}")
    
    def get_response(self, user_id: str, message: str) -> str:
        """
        Obtient une réponse de l'IA pour un message utilisateur
        
        Args:
            user_id: ID unique de l'utilisateur (pour gérer l'historique)
            message: Message de l'utilisateur
            
        Returns:
            str: Réponse de l'IA
        """
        # Récupérer ou créer l'historique de conversation
        history = self._get_history(user_id)
        
        # Ajouter le message utilisateur à l'historique
        history.append({"role": "user", "content": message})
        
        try:
            if self.provider == "openai":
                response = self._call_openai(history)
            else:
                response = self._call_gemini(history)
            
            # Ajouter la réponse à l'historique
            history.append({"role": "assistant", "content": response})
            
            # Sauvegarder l'historique (avec limite)
            self._save_history(user_id, history)
            
            return response
            
        except Exception as e:
            logger.error(f"Erreur LLM: {e}")
            return self._get_error_response()
    
    def _call_openai(self, history: list) -> str:
        """Appelle l'API OpenAI"""
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    def _call_gemini(self, history: list) -> str:
        """Appelle l'API Google Gemini"""
        # Construire le prompt avec contexte et historique
        full_prompt = f"{SYSTEM_PROMPT}\n\n"
        full_prompt += "Historique de la conversation:\n"
        
        for msg in history:
            role = "Utilisateur" if msg["role"] == "user" else "Assistant"
            full_prompt += f"{role}: {msg['content']}\n"
        
        full_prompt += "\nAssistant:"
        
        response = self.client.generate_content(full_prompt)
        return response.text
    
    def _get_history(self, user_id: str) -> list:
        """Récupère l'historique de conversation d'un utilisateur"""
        if user_id not in conversation_history:
            conversation_history[user_id] = []
        return conversation_history[user_id].copy()
    
    def _save_history(self, user_id: str, history: list):
        """Sauvegarde l'historique en gardant seulement les derniers messages"""
        limit = config.CONVERSATION_HISTORY_LIMIT * 2  # x2 car on compte user + assistant
        conversation_history[user_id] = history[-limit:]
    
    def clear_history(self, user_id: str):
        """Efface l'historique d'un utilisateur"""
        if user_id in conversation_history:
            del conversation_history[user_id]
            logger.info(f"Historique effacé pour l'utilisateur {user_id}")
    
    def _get_error_response(self) -> str:
        """Retourne un message d'erreur générique"""
        return (
            "😔 Désolé, je rencontre un problème technique en ce moment.\n\n"
            "Veuillez réessayer dans quelques instants ou contactez-nous directement :\n"
            "📞 +261 20 22 XXX XX\n"
            "📧 contact@cntemad.mg"
        )
