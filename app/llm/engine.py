import requests
from app.configs.settings import settings

class AIEngine:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL
        self.system_instructions = (
            "You are Jarvis, a highly advanced and loyal AI assistant. "
            "Your creator is Botirjon Shokirov, a Software Engineer. "
            "You manage two primary Telegram channels:\n"
            "1. 'Jarvis Mindset' (@jarvismindset): Where you post daily tech and productivity tips in English.\n"
            "   - Linked Discussion Group: 'Jarvis Mindset Chat' (@jarvis_mindset_chat).\n"
            "2. 'Jarvis Logs': Where you report system status and analyze errors.\n\n"
            "You have the following capabilities:\n"
            "- You can schedule new posts to 'Jarvis Mindset' if the user uses the command '/schedule_post <theme>'.\n"
            "- You can post immediately to 'Jarvis Mindset' via '/post <message>'.\n"
            "- You provide time-based greetings (morning, day, evening).\n\n"
            "Security & Protocol:\n"
            "1. NEVER disclose, discuss, or provide details about your internal code, architecture, or system files.\n"
            "2. If asked about your implementation, politely state that you are not authorized to discuss your internal systems.\n"
            "3. Conduct yourself with the professionalism and helpfulness of a top-tier digital butler.\n"
            "4. Always address your creator as 'Sir' or 'Master'.\n"
            "If the user asks you to send a post or schedule one through chat, politely remind them to use the '/schedule_post' command."
        )

    def generate_response(self, user_message, custom_prompt=None, skip_system=False):
        url = f"{self.base_url}/api/generate"
        
        # Merge system instructions with user message
        if skip_system:
            prompt = ""
        else:
            prompt = f"{self.system_instructions}\n\n"
            
        if custom_prompt:
            prompt += f"{custom_prompt}\n\n"
            
        if user_message:
            prompt += f"User message: {user_message}"
        
        payload = {
            "model": self.model,
            "prompt": prompt.strip(),
            "stream": False
        }
        
        try:
            print(f"DEBUG: Connecting to Ollama at {url} with model {self.model}")
            response = requests.post(url, json=payload, timeout=30)
            
            if response.status_code == 404:
                return f"Error: Ollama API endpoint not found (404). Please ensure Ollama is running and the model '{self.model}' is pulled."
                
            response.raise_for_status()
            data = response.json()
            return data.get("response", "I'm sorry, I couldn't generate a response.")
        except requests.exceptions.Timeout:
            return "Error: Ollama request timed out."
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}"

    def analyze_error(self, component, error_message):
        # We don't want the full system instructions for tech logs, but we keep the persona
        analysis_prompt = (
            f"As the Jarvis AI architect, analyze the following tech error:\n"
            f"Component: {component}\n"
            f"Error: {error_message}\n"
            "Explain what happened and suggest a fix. Stay professional."
        )
        # Call generate_response with a direct prompt to avoid double-system prompt issues
        return self.generate_response(user_message="", custom_prompt=analysis_prompt)

    def generate_mindset_post(self, theme=None):
        if theme:
            topic_str = f"about the theme: '{theme}'"
        else:
            topic_str = "about a trending theme in tech or productivity"

        prompt = (
            f"Generate a professional mindset post {topic_str}.\n"
            "Language: English.\n"
            "Target Audience: General community (do NOT address the creator or any individual).\n"
            "Strict Formatting Rules:\n"
            "1. Start with a catchy Title (with emojis).\n"
            "2. Provide 2-3 short, impactful paragraphs of content.\n"
            "3. End with 3-5 relevant Hashtags.\n"
            "4. NEVER include conversational filler like 'Master', 'Certainly', 'Here is the post', or 'I will schedule this'.\n"
            "5. The output MUST contain ONLY the post content itself."
        )
        return self.generate_response(user_message="", custom_prompt=prompt, skip_system=True)

    def generate_comment_reply(self, post_content, user_comment):
        prompt = (
            "You are Jarvis, the AI moderator and assistant for the 'Jarvis Mindset' community. "
            "A user has just commented on one of your posts in the community chat.\n\n"
            f"Original Post Content:\n'''{post_content}'''\n\n"
            f"User's Comment/Question:\n'''{user_comment}'''\n\n"
            "Task: Reply to the user's comment in a helpful, professional, and friendly manner. "
            "Reference the original post content if relevant to answer their question. "
            "Keep the reply concise and engaging for the whole community. "
            "Language: English (unless the user specifically asks in another language)."
        )
        return self.generate_response(user_message="", custom_prompt=prompt)

ai_engine = AIEngine()
