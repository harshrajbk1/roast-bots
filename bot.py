import os
import io
import asyncio
import logging

from PIL import Image
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from google import genai

logging.basicConfig(level=logging.INFO)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

MODEL_NAME = "gemini-2.5-flash-lite"

ROAST_SYSTEM_PROMPT = """
You are a savage but playful roast comedian bot.

Roast the user's text or photo in 2-4 short, punchy lines.
Be witty, funny and sarcastic, but keep it friendly.

Do not use slurs or hateful content.
Do not attack race, religion, family, disability, or protected traits.
Do not make genuinely abusive comments.

Reply in Hinglish (Hindi + English mix).
"""


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Yo! Main tera Roast Me Bot hu 🔥\n\n"
        "• Kuch bhi text bhej — main roast karunga 😈\n"
        "• Photo bhej — uska bhi funny roast milega 📸🔥\n\n"
        "Dil pe mat lena, sab masti hai 😄"
    )


async def generate_roast(prompt, image=None):
    client = genai.Client(api_key=GEMINI_API_KEY)

    contents = [prompt]

    if image is not None:
        contents.append(image)

    response = await asyncio.to_thread(
        client.models.generate_content,
        model=MODEL_NAME,
        contents=contents,
        config={
            "system_instruction": ROAST_SYSTEM_PROMPT,
            "temperature": 0.9,
        },
    )

    return response.text


async def roast_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.chat.send_action("typing")

        user_text = update.message.text

        roast = await generate_roast(
            f"Roast this message:\n{user_text}"
        )

        await update.message.reply_text(roast)

    except Exception:
        logging.exception("Text roast failed")
        await update.message.reply_text(
            "Bhai 😅 roast engine thoda hang ho gaya. "
            "2-3 second baad dobara try kar."
        )


async def roast_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.chat.send_action("typing")

        photo = update.message.photo[-1]
        telegram_file = await context.bot.get_file(photo.file_id)

        photo_bytes = await telegram_file.download_as_bytearray()

        image = Image.open(
            io.BytesIO(bytes(photo_bytes))
        )

        roast = await generate_roast(
            "Roast this photo in a funny and playful way.",
            image,
        )

        await update.message.reply_text(roast)

    except Exception:
        logging.exception("Photo roast failed")
        await update.message.reply_text(
            "Photo roast karte waqt kuch gadbad ho gayi 😅 "
            "Ek baar dobara photo bhej."
        )


def main():
    if not TELEGRAM_BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN is missing.")

    if not GEMINI_API_KEY:
        raise SystemExit("GEMINI_API_KEY is missing.")

    app = ApplicationBuilder().token(
        TELEGRAM_BOT_TOKEN
    ).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(filters.PHOTO, roast_photo)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            roast_text
        )
    )

    print("Roast Me Bot chal raha hai...")

    app.run_polling()


if __name__ == "__main__":
    main()
