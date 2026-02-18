import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

class AIEngine:
    def __init__(self):
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        self.model = os.getenv("OLLAMA_MODEL", "llama3:8b")

    def generate_response(self, user_message):
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": user_message,
            "stream": False
        }
        
        try:
            print(f"DEBUG: Connecting to Ollama at {url} with model {self.model}")
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 404:
                return f"Error: Ollama API endpoint not found (404). Please ensure Ollama is running and the model '{self.model}' is pulled."
                
            response.raise_for_status()
            data = response.json()
            return data.get("response", "I'm sorry, I couldn't generate a response.")
        except requests.exceptions.Timeout:
            return "Error: Ollama request timed out. Is the model still loading?"
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"

ai_engine = AIEngine()
