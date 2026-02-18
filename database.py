import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.client = MongoClient(uri)
        self.db = self.client["telegram_bot_db"]
        self.users = self.db["users"]
        self.interactions = self.db["interactions"]

    def get_or_create_user(self, user_id, username, first_name):
        user = self.users.find_one({"user_id": user_id})
        if not user:
            user = {
                "user_id": user_id,
                "username": username,
                "first_name": first_name,
                "created_at": None # You can add timestamp here if needed
            }
            self.users.insert_one(user)
        return user

    def log_interaction(self, user_id, message, response):
        self.interactions.insert_one({
            "user_id": user_id,
            "message": message,
            "response": response,
            "timestamp": None # You can add timestamp here if needed
        })

db = Database()
