"""IndiePlan Telegram bridge — polls PTB and pipes to Hermes CLI.

Bypasses the Hermes gateway (which has WSL2 connection issues).
Started via systemd or nohup, runs independently.
"""
import asyncio, logging, os, subprocess, sys
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
HERMES_PROFILE = os.environ.get("HERMES_PROFILE", "geekom")
ALLOWED_USERS = {int(x) for x in os.environ.get("ALLOWED_USERS", "").split(",") if x.strip()}

async def start(update: Update, context):
    await update.message.reply_text(
        "👋 I'm the IndiePlan Hermes (Geekom edition).\n\n"
        "Message me anything and I'll route it to the AI."
    )

async def handle_message(update: Update, context):
    uid = update.effective_user.id
    if ALLOWED_USERS and uid not in ALLOWED_USERS:
        log.warning(f"Blocked message from user {uid}")
        return

    text = update.message.text or ""
    log.info(f"Message from {uid}: {text[:60]}...")

    await update.message.reply_chat_action("typing")

    try:
        result = subprocess.run(
            [sys.executable, "-m", "hermes_cli.main", "--profile", HERMES_PROFILE, "chat", "-q", text],
            capture_output=True, text=True, timeout=90,
            env={**os.environ, "HERMES_NO_GATEWAY": "1"},
        )
        response = (result.stdout or result.stderr or "").strip()
        if not response:
            response = "Sorry, I couldn't process that. Try again?"
    except subprocess.TimeoutExpired:
        response = "Request timed out. Try a shorter question."
    except Exception as e:
        response = f"Error: {str(e)[:200]}"

    # Telegram has a 4096 char limit
    if len(response) > 4000:
        response = response[:4000] + "\n\n[truncated]"

    await update.message.reply_text(response)

async def error_handler(update: Update, context):
    log.error(f"Update {update} caused error: {context.error}")

def main():
    if not BOT_TOKEN:
        log.error("TELEGRAM_BOT_TOKEN not set")
        sys.exit(1)

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(error_handler)

    log.info(f"Starting IndiePlan bridge (profile={HERMES_PROFILE})...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
