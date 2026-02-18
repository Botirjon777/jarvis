import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3:8b")
    JARVIS_LOGS_CHANNEL_ID = os.getenv("JARVIS_LOGS_CHANNEL_ID")
    JARVIS_MINDSET_CHANNEL_ID = os.getenv("JARVIS_MINDSET_CHANNEL_ID", "@jarvismindset")
    JARVIS_MINDSET_CHAT_USERNAME = os.getenv("JARVIS_MINDSET_CHAT_USERNAME", "@jarvis_mindset_chat")
    JARVIS_MINDSET_CHAT_ID = os.getenv("JARVIS_MINDSET_CHAT_ID")

settings = Settings()
