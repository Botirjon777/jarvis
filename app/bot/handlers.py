from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters

from app.database.connection import db
from app.llm.engine import ai_engine
from app.logic.scheduler import logic_service
from app.logging.service import logger_service

# Conversation states
GET_TIME = 1

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user:
        return
        
    try:
        user = update.effective_user
        chat_id = update.effective_chat.id
        print(f"DEBUG: Start command received from Chat ID: {chat_id}")
        
        db.get_or_create_user(user.id, user.username, user.first_name)
        
        greeting = logic_service.get_time_based_greeting()
        await update.message.reply_text(f"{greeting}! I am your AI assistant. How can I help you today?")
        await logger_service.log_info(f"User {user.first_name} (@{user.username}) started the bot.")
    except Exception as e:
        await logger_service.log_error("Bot Handlers (Start)", str(e))

async def post_mindset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
        
    if not context.args:
        await update.message.reply_text("Usage: /post <message>")
        return
        
    content = " ".join(context.args)
    await logger_service.post_mindset(content)
    await update.message.reply_text("Post sent to Jarvis Mindset channel.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
        
    user = update.effective_user
    user_id = user.id if user else "Unknown"
    chat_id = update.effective_chat.id
    user_msg = update.message.text
    
    try:
        print(f"DEBUG: Message from Chat ID: {chat_id} | Text: {user_msg[:20]}...")
        
        # Check if this is a comment on a channel post
        # In linked groups, channel posts are forwarded. Replies to these are comments.
        is_comment = False
        post_content = ""
        
        reply_to = update.message.reply_to_message
        if reply_to and reply_to.forward_origin:
            # Check if forwarded from channel
            origin = reply_to.forward_origin
            if hasattr(origin, 'chat') and origin.chat.type == "channel":
                # It's a comment on a channel post!
                is_comment = True
                post_content = reply_to.text or reply_to.caption or "[Media Post]"
                print(f"DEBUG: Detected comment on channel post: {origin.chat.title}")

        await context.bot.send_chat_action(chat_id=chat_id, action="typing")
        
        if is_comment:
            response = ai_engine.generate_comment_reply(post_content, user_msg)
        else:
            response = ai_engine.generate_response(user_msg)
            
        if user:
            db.log_interaction(user.id, user_msg, response)
            
        await update.message.reply_text(response)
    except Exception as e:
        await logger_service.log_error(f"Bot Handlers (Message ID: {user_id})", str(e))
        await update.message.reply_text("Sorry, I encountered an internal error.")

async def error_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command to simulate an error for logging verification."""
    try:
        raise ValueError("Simulated system failure for testing Jarvis Logging.")
    except Exception as e:
        await logger_service.log_error("Manual Test Probe", str(e))
        await update.message.reply_text("⚠️ Simulated error log sent to Jarvis Logs channel.")

async def trigger_mindset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command to manually trigger the scheduled mindset post."""
    await update.message.reply_text("⏳ Generating and sending mindset post to channel...")
    await logic_service.send_scheduled_mindset_post()
    await update.message.reply_text("✅ Mindset post process triggered.")

async def start_scheduling(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Entry point for scheduling a post."""
    if not context.args:
        await update.message.reply_text("Usage: /schedule_post <theme>")
        return ConversationHandler.END
        
    theme = " ".join(context.args)
    context.user_data['post_theme'] = theme
    
    await update.message.reply_text(
        f"📝 Theme received: '{theme}'\n\n"
        "When should I send this post, Sir?\n"
        "(e.g., 'after 5 minutes', 'after 1 hour', '13:00', '18.30')"
    )
    return GET_TIME

async def receive_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Second step: receive the time and schedule the post."""
    time_str = update.message.text
    theme = context.user_data.get('post_theme')
    user = update.effective_user
    
    schedule_time = logic_service.parse_time_string(time_str)
    
    if not schedule_time:
        await update.message.reply_text(
            "I'm sorry Sir, I couldn't understand that time format. "
            "Please try again or type /cancel."
        )
        return GET_TIME
        
    await update.message.reply_text(f"⏳ Working on it Sir... Scheduling for {schedule_time.strftime('%H:%M')}.")
    
    success = await logic_service.schedule_custom_post(user.id, theme, schedule_time)
    
    if success:
        await update.message.reply_text("✅ Done! The post has been generated and scheduled.")
    else:
        await update.message.reply_text("❌ There was an error scheduling the post, Sir.")
        
    return ConversationHandler.END

async def cancel_scheduling(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel the scheduling process."""
    await update.message.reply_text("Scheduling cancelled, Sir.")
    return ConversationHandler.END
