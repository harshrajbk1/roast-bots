"""
Roast Me Telegram Bot (Free - Gemini API)
-------------------------------------------
Users send text or a photo -> bot replies with a witty AI-generated roast.

Setup:
1. pip install python-telegram-bot google-generativeai --upgrade
2. Set env vars: TELEGRAM_BOT_TOKEN, GEMINI_API_KEY
3. Run: python bot.py
"""

import os
import io
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
import google.generativeai as genai
from PIL import Image

logging.basicConfig(level=logging.INFO)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)
MODEL_NAME = "gemini-2.5-flash-lite"  # free tier, generous limits

ROAST_SYSTEM_PROMPT = (
    "You are a savage but PLAYFUL roast comedian bot. Roast the user's message "
    "or photo in 2-4 punchy lines. Be witty and funny, NOT genuinely hurtful, "
    "no slurs, no real insults about appearance/body/race/religion/family. "
    "Keep it lighthearted, like a friend teasing a friend. Respond in Hinglish "
    "(Hindi+English mix) with a fun, sarcastic tone."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Yo! Main tera Roast bot hu 🔥\n\n"
        "- Kuch bhi text likh ke bhej — main roast karunga\n"
        "- Ya apni photo bhej — us pe bhi roast milega\n\n"
        "Dil pe mat lena, sab masti hai 😄"
    )


async def roast_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    await update.message.chat.send_action("typing")

    model = genai.GenerativeModel(
        MODEL_NAME, system_instruction=ROAST_SYSTEM_PROMPT
    )
    response = model.generate_content(f"Roast this: {user_text}")
    await update.message.reply_text(response.text)


async def roast_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.chat.send_action("typing")

    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    photo_bytes = await file.download_as_bytearray()
    image = Image.open(io.BytesIO(bytes(photo_bytes)))

    model = genai.GenerativeModel(
        MODEL_NAME, system_instruction=ROAST_SYSTEM_PROMPT
    )
    response = model.generate_content(["Roast this photo.", image])
    await update.message.reply_text(response.text)


def main():
    if not TELEGRAM_BOT_TOKEN or not GEMINI_API_KEY:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN and GEMINI_API_KEY env vars first.")

    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, roast_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, roast_text))

    print("Bot chal raha hai...")
    app.run_polling()


if __name__ == "__main__":
    main()
