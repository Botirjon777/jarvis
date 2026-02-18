from database import db
from ai_engine import ai_engine
import sys

def verify_all():
    print("--- Verifying MongoDB Connection ---")
    try:
        # The client is initialized in database.py
        db.client.admin.command('ping')
        print("✅ MongoDB connection successful!")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")

    print("\n--- Verifying Ollama Interaction ---")
    test_msg = "Hello, respond with exactly one word: Success"
    response = ai_engine.generate_response(test_msg)
    if "Success" in response or "Error" not in response:
        print(f"✅ Ollama interaction successful! Response: {response}")
    else:
        print(f"❌ Ollama interaction failed: {response}")

if __name__ == "__main__":
    verify_all()
