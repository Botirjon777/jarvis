from datetime import datetime

def get_time_based_greeting():
    hour = datetime.now().hour
    
    if 5 <= hour < 12:
        return "Good morning Sir"
    elif 12 <= hour < 18:
        return "Good day Sir"
    else:
        return "Good evening Sir"

# Note: We can expand this to send scheduled messages to all users, 
# but for now, it's used as a helper for the start command or periodic checks.
