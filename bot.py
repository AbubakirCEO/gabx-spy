
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
CEO_ID = os.getenv("CEO_ID")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    await update.message.reply_text(
        f"""
GAB-X SPY
INTELLIGENCE & CYBERSECURITY

Welcome, {user.first_name}!

Available commands:

/start - Start bot
/help - Help
/id - Your Telegram ID
/status - System status
/osint - OSINT information
/security - Security information
"""
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "GAB-X SPY HELP\n\n"
        "/start - Main menu\n"
        "/id - Telegram ID\n"
        "/status - Bot status\n"
        "/osint - OSINT guide\n"
        "/security - Cybersecurity guide"
    )

async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"Your Telegram ID: {user.id}"
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "GAB-X SPY: ONLINE\n"
        "Telegram Bot: ACTIVE\n"
        "Version: 1.0.0"
    )

async def osint(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "OSINT MODULE\n\n"
        "Use public sources for lawful research.\n"
        "Never access private accounts or restricted data.\n\n"
        "Web search:\n"
        "https://duckduckgo.com"
    )

async def security(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "CYBERSECURITY MODULE\n\n"
        "Learn about:\n"
        "- Website security\n"
        "- Password safety\n"
        "- Phishing prevention\n"
        "- Domain protection\n"
        "- Security awareness"
    )

async def ceo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not CEO_ID or str(user.id) != CEO_ID:
        await update.message.reply_text("Access denied.")
        return

    await update.message.reply_text(
        "GAB-X SPY CEO CONTROL\n\n"
        "Authorization: VERIFIED\n"
        "System: ONLINE\n"
        "Version: 1.0.0"
    )

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("id", get_id))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("osint", osint))
    app.add_handler(CommandHandler("security", security))
    app.add_handler(CommandHandler("ceo", ceo))

    print("GAB-X SPY Telegram Bot started")

    app.run_polling()

if __name__ == "__main__":
    main()
