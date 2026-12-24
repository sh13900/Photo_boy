import os
import logging

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
)

from database import init_db
from photos import (
    show_categories,
    category_callback,
    photo_conversation,
)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_categories(update, context)


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN پیدا نشد!")

    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        CallbackQueryHandler(
            category_callback,
            pattern=r"^cat_\d+$"
        )
    )

    app.add_handler(photo_conversation())

    print("Photo Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
