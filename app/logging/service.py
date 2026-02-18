import logging
from datetime import datetime
from telegram import Bot
from app.configs.settings import settings
from app.llm.engine import ai_engine

class LoggerService:
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
        self.logs_channel_id = settings.JARVIS_LOGS_CHANNEL_ID
        self.mindset_channel_id = settings.JARVIS_MINDSET_CHANNEL_ID

    async def _send_to_channel(self, channel_id, message):
        if not channel_id or "your_" in str(channel_id):
            logging.warning(f"Channel ID not configured. Message suppressed: {message}")
            return
        
        try:
            await self.bot.send_message(chat_id=channel_id, text=message, parse_mode="Markdown")
        except Exception as e:
            logging.error(f"Failed to send message to channel {channel_id}: {e}")

    async def log_info(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_message = f"ℹ️ *INFO LOG*\n\n*Time*: `{timestamp}`\n*Message*: {message}"
        await self._send_to_channel(self.logs_channel_id, formatted_message)

    async def log_error(self, component, error_message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Get AI analysis
        ai_analysis = ai_engine.analyze_error(component, error_message)
        
        formatted_message = (
            f"❌ *ERROR LOG*\n\n"
            f"*Time*: `{timestamp}`\n"
            f"*Component*: `{component}`\n"
            f"*Problem*: {error_message}\n\n"
            f"🤖 *Jarvis Analysis*:\n{ai_analysis}"
        )
        await self._send_to_channel(self.logs_channel_id, formatted_message)

    async def post_mindset(self, message):
        await self._send_to_channel(self.mindset_channel_id, f"🧠 *JARVIS MINDSET*\n\n{message}")

logger_service = LoggerService()
