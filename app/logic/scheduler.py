from datetime import datetime, timedelta
import re
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.llm.engine import ai_engine
from app.logging.service import logger_service
from app.database.connection import db

class LogicService:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()

    @staticmethod
    def get_time_based_greeting():
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            return "Good morning Sir"
        elif 12 <= hour < 18:
            return "Good day Sir"
        else:
            return "Good evening Sir"

    def parse_time_string(self, time_str):
        """Simple parser for 'after X minutes' or 'HH:MM'."""
        time_str = time_str.lower().strip()
        
        # Match 'after X minutes/hours'
        relative_match = re.search(r'after\s+(\d+)\s+(minute|hour)', time_str)
        if relative_match:
            amount = int(relative_match.group(1))
            unit = relative_match.group(2)
            if 'minute' in unit:
                return datetime.now() + timedelta(minutes=amount)
            else:
                return datetime.now() + timedelta(hours=amount)
        
        # Match 'HH:MM'
        absolute_match = re.search(r'(\d{1,2})[:.](\d{2})', time_str)
        if absolute_match:
            hour = int(absolute_match.group(1))
            minute = int(absolute_match.group(2))
            now = datetime.now()
            target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if target < now:
                target += timedelta(days=1)
            return target
            
        return None

    async def _send_custom_post(self, post_id, content):
        try:
            await logger_service.post_mindset(content)
            db.mark_post_sent(post_id)
            await logger_service.log_info(f"Custom scheduled post (ID: {post_id}) sent successfully.")
        except Exception as e:
            await logger_service.log_error("Scheduler (Custom Post)", str(e))

    async def schedule_custom_post(self, user_id, theme, schedule_time):
        try:
            # Generate content using refined AI method
            content = ai_engine.generate_mindset_post(theme=theme)
            
            # Save to DB
            post_id = db.save_scheduled_post(user_id, theme, schedule_time, content)
            
            # Add to scheduler
            self.scheduler.add_job(
                self._send_custom_post, 
                'date', 
                run_date=schedule_time, 
                args=[post_id, content]
            )
            return True
        except Exception as e:
            await logger_service.log_error("Scheduler (Custom Job Creation)", str(e))
            return False

    async def send_scheduled_mindset_post(self):
        try:
            content = ai_engine.generate_mindset_post()
            await logger_service.post_mindset(content)
            await logger_service.log_info("Daily scheduled mindset post sent successfully.")
        except Exception as e:
            await logger_service.log_error("Scheduler (Mindset Post)", str(e))

    def start_scheduler(self):
        # Schedule jobs for 08:00 and 16:00
        self.scheduler.add_job(self.send_scheduled_mindset_post, 'cron', hour=8, minute=0)
        self.scheduler.add_job(self.send_scheduled_mindset_post, 'cron', hour=16, minute=0)
        self.scheduler.start()

    def stop_scheduler(self):
        self.scheduler.shutdown()

logic_service = LogicService()
