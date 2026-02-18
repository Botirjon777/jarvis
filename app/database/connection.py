from datetime import datetime
from pymongo import MongoClient
from app.configs.settings import settings

class Database:
    def __init__(self):
        self.client = MongoClient(settings.MONGODB_URI)
        self.db = self.client["telegram_bot_db"]
        self.users = self.db["users"]
        self.interactions = self.db["interactions"]
        self.scheduled_posts = self.db["scheduled_posts"]

    def get_or_create_user(self, user_id, username, first_name):
        user = self.users.find_one({"user_id": user_id})
        if not user:
            user = {
                "user_id": user_id,
                "username": username,
                "first_name": first_name,
                "created_at": datetime.now()
            }
            self.users.insert_one(user)
        return user

    def log_interaction(self, user_id, message, response):
        self.interactions.insert_one({
            "user_id": user_id,
            "message": message,
            "response": response,
            "timestamp": datetime.now()
        })

    def save_scheduled_post(self, user_id, theme, schedule_time, content):
        result = self.scheduled_posts.insert_one({
            "user_id": user_id,
            "theme": theme,
            "scheduled_at": schedule_time,
            "content": content,
            "status": "pending",
            "created_at": datetime.now()
        })
        return str(result.inserted_id)

    def mark_post_sent(self, post_id):
        from bson import ObjectId
        self.scheduled_posts.update_one(
            {"_id": ObjectId(post_id)},
            {"$set": {"status": "sent", "sent_at": datetime.now()}}
        )

db = Database()
