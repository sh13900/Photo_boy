import random
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from database import connect

OWNER_ID = 6156852287
WAITING_PHOTO, WAITING_CATEGORY = range(2)


def is_admin(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id FROM admins WHERE user_id = ?",
        (user_id,)
    )
    result = cursor.fetchone()
    conn.close()

    return user_id == OWNER_ID or result is not None


async def show_categories(update, context):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM categories")
    categories = cursor.fetchall()
    conn.close()

    keyboard = []
    row = []

    for category_id, name in categories:
        row.append(
            InlineKeyboardButton(
                name,
                callback_data=f"cat_{category_id}"
            )
        )
        if len(row) == 2:
            keyboard.append(row)
            row = []

    if row:
        keyboard.append(row)

    await update.message.reply_text(
        "دسته‌بندی موردنظرت رو انتخاب کن:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def category_callback(update, context):
    query = update.callback_query
    await query.answer()

    category_id = int(query.data.replace("cat_", ""))

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT file_id FROM photos WHERE category_id = ?",
        (category_id,)
    )
    photos = cursor.fetchall()
    conn.close()

    if not photos:
        await query.message.reply_text(
            "هنوز عکسی برای این دسته ثبت نشده."
        )
        return

    photo = random.choice(photos)[0]
    await query.message.reply_photo(photo=photo)


async def addphoto(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("اجازه دسترسی نداری.")
        return ConversationHandler.END

    await update.message.reply_text(
        "عکسی که می‌خوای اضافه کنی بفرست."
    )
    return WAITING_PHOTO


async def receive_photo(update, context):
    if not update.message.photo:
        await update.message.reply_text("لطفاً یک عکس بفرست.")
        return WAITING_PHOTO

    context.user_data["new_photo"] = (
        update.message.photo[-1].file_id
    )

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM categories")
    categories = cursor.fetchall()
    conn.close()

    keyboard = [
        [InlineKeyboardButton(
            name,
            callback_data=f"save_{category_id}"
        )]
        for category_id, name in categories
    ]

    await update.message.reply_text(
        "عکس در کدام دسته قرار بگیره؟",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return WAITING_CATEGORY


async def save_photo(update, context):
    query = update.callback_query
    await query.answer()

    if not is_admin(update.effective_user.id):
        await query.message.reply_text("اجازه دسترسی نداری.")
        return ConversationHandler.END

    category_id = int(query.data.replace("save_", ""))
    photo_id = context.user_data.get("new_photo")

    if not photo_id:
        await query.message.reply_text("عکس پیدا نشد. دوباره شروع کن.")
        return ConversationHandler.END

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO photos (category_id, file_id) VALUES (?, ?)",
        (category_id, photo_id)
    )
    conn.commit()
    conn.close()

    context.user_data.pop("new_photo", None)

    await query.message.reply_text("عکس با موفقیت ذخیره شد! ✅")
    return ConversationHandler.END


async def cancel_addphoto(update, context):
    context.user_data.pop("new_photo", None)
    await update.message.reply_text("عملیات لغو شد.")
    return ConversationHandler.ENDdef photo_conversation():
    return ConversationHandler(
        entry_points=[CommandHandler("addphoto", addphoto)],
        states={
            WAITING_PHOTO: [
                MessageHandler(filters.PHOTO, receive_photo)
            ],
            WAITING_CATEGORY: [
                CallbackQueryHandler(
                    save_photo,
                    pattern=r"^save_\d+$"
                )
            ],
        },
        def photo_conversation():
        fallbacks=[
            CommandHandler("cancel", cancel_addphoto)],
    )
