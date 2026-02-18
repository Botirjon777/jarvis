import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ConversationHandler

from app.configs.settings import settings
from app.bot.handlers import (
    start, post_mindset, handle_message, error_test, 
    trigger_mindset, start_scheduling, receive_time, 
    cancel_scheduling, GET_TIME
)
from app.logic.scheduler import logic_service
from app.logging.service import logger_service

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Initialize Telegram Application
bot_application = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()

# Register Handlers
bot_application.add_handler(CommandHandler('start', start))
bot_application.add_handler(CommandHandler('post', post_mindset))
bot_application.add_handler(CommandHandler('error_test', error_test))
bot_application.add_handler(CommandHandler('trigger_mindset', trigger_mindset))

# Conversation for custom scheduling
scheduling_conv = ConversationHandler(
    entry_points=[CommandHandler('schedule_post', start_scheduling)],
    states={
        GET_TIME: [MessageHandler(filters.TEXT & (~filters.COMMAND), receive_time)],
    },
    fallbacks=[CommandHandler('cancel', cancel_scheduling)],
)
bot_application.add_handler(scheduling_conv)

bot_application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Startup: Initialize and start the bot
        await bot_application.initialize()
        await bot_application.start()
        await bot_application.updater.start_polling()
        
        # Start logic scheduler
        logic_service.start_scheduler()
        
        print("Bot is starting via Uvicorn (Modular)...")
        await logger_service.log_info("Bot system online and monitoring with scheduled posts.")
    except Exception as e:
        await logger_service.log_error("System Startup", str(e))
        print(f"Startup Failure: {e}")
        
    yield
    # Shutdown: Stop the bot
    logic_service.stop_scheduler()
    await bot_application.updater.stop()
    await bot_application.stop()
    await bot_application.shutdown()
    print("Bot has stopped.")

# FastAPI App
app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"status": "Jarvis Bot is running", "version": "2.0.0"}
