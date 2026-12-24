import os
import logging

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

from database import init_db, connect
from photos import (
    show_categories,
    category_callback,
    photo_conversation,
    users_list,
    deletephoto,
    confirm_delete,
)

from admin import admin_handlers

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

OWNER_ID = 6156852287

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT OR REPLACE INTO users
        (user_id, username, first_name)
        VALUES (?, ?, ?)
        """,
        (user.id, user.username, user.first_name)
    )
    conn.commit()
    conn.close()

    await show_categories(update, context)


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN پیدا نشد!")

    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("users", users_list))
    app.add_handler(CommandHandler("deletephoto", deletephoto))

    app.add_handler(
        CallbackQueryHandler(
            category_callback,
            pattern=r"^cat_\d+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            confirm_delete,
            pattern=r"^del_\d+$"
        )
    )

    app.add_handler(photo_conversation())

    admin_handlers(app)

    print("Photo Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
