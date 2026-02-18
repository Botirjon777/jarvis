import os
import logging
from telegram import Bot
from dotenv import load_dotenv
import asyncio

load_dotenv()

class LoggerService:
    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.logs_channel_id = os.getenv("JARVIS_LOGS_CHANNEL_ID")
        self.mindset_channel_id = os.getenv("JARVIS_MINDSET_CHANNEL_ID")
        self.bot = Bot(token=self.token)

    async def _send_to_channel(self, channel_id, message):
        if not channel_id or channel_id == "your_logs_channel_id_here" or channel_id == "your_mindset_channel_id_here":
            logging.warning(f"Channel ID not configured. Message suppressed: {message}")
            return
        
        try:
            await self.bot.send_message(chat_id=channel_id, text=message)
        except Exception as e:
            logging.error(f"Failed to send message to channel {channel_id}: {e}")

    async def log_info(self, message):
        formatted_message = f"ℹ️ INFO: {message}"
        await self._send_to_channel(self.logs_channel_id, formatted_message)

    async def log_error(self, message):
        formatted_message = f"❌ ERROR: {message}"
        await self._send_to_channel(self.logs_channel_id, formatted_message)

    async def post_mindset(self, message):
        formatted_message = f"🧠 JARVIS MINDSET:\n\n{message}"
        await self._send_to_channel(self.mindset_channel_id, formatted_message)

# Global instance
logger_service = LoggerService()
