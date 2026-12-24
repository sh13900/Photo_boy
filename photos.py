import random

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from database import connect

OWNER_ID = 6156852287

WAITING_PHOTO = 1
WAITING_CATEGORY = 2


def is_admin(user_id):
    if user_id == OWNER_ID:
        return True

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id FROM admins WHERE user_id = ?",
        (user_id,)
    )
    result = cursor.fetchone()
    conn.close()
    return result is not None


async def show_categories(update, context):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM categories")
    categories = cursor.fetchall()
    conn.close()

    keyboard = []
    row = []

    for category_id, name in categories:
        row.append(InlineKeyboardButton(
            name, callback_data=f"cat_{category_id}"
        ))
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

    await query.message.reply_photo(
        photo=random.choice(photos)[0]
    )


# ثبت کاربران
async def users_list(update, context):
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("اجازه دسترسی نداری.")
        return

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id, username, first_name FROM users ORDER BY user_id"
    )
    users = cursor.fetchall()
    conn.close()

    if not users:
        await update.message.reply_text("هنوز کاربری ثبت نشده.")
        return

    await update.message.reply_text(
        f"تعداد کاربران: {len(users)}"
    )

    text = ""
    for user_id, username, first_name in users:
        text += (
            f"نام: {first_name or 'ندارد'}\n"
            f"یوزرنیم: @{username or 'ندارد'}\n"
            f"آیدی: {user_id}\n"
            "--------------------\n"
        )

        if len(text) > 3500:
            await update.message.reply_text(text)
            text = ""

    if text:
        await update.message.reply_text(text)


# اضافه کردن عکس
async def addphoto(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("اجازه دسترسی نداری.")
        return ConversationHandler.END

    await update.message.reply_text("عکس موردنظرت رو بفرست.")
    return WAITING_PHOTO


async def receive_photo(update, context):
    if not update.message.photo:
        await update.message.reply_text("لطفاً عکس بفرست.")
        return WAITING_PHOTO

    context.user_data["new_photo"] = update.message.photo[-1].file_id

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM categories")
    categories = cursor.fetchall()
    conn.close()

    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"save_{category_id}")]
        for category_id, name in categories
    ]

    await update.message.reply_text(
        "عکس رو در کدوم دسته ذخیره کنم؟",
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
        await query.message.reply_text("عکس پیدا نشد. دوباره /addphoto بزن.")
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
    await query.message.reply_text("عکس با موفقیت ذخیره شد!")
    return ConversationHandler.END


# حذف عکس
async def deletephoto(update, context):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("اجازه دسترسی نداری.")
        return

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT photos.id, categories.name
        FROM photos
        JOIN categories ON photos.category_id = categories.id
        ORDER BY categories.id, photos.id
    """)
    photos = cursor.fetchall()
    conn.close()

    if not photos:
        await update.message.reply_text("هیچ عکسی برای حذف وجود ندارد.")
        return

    keyboard = []
    for photo_id, category_name in photos:
        keyboard.append([
            InlineKeyboardButton(
                f"عکس {photo_id} - {category_name}",
                callback_data=f"del_{photo_id}"
            )
        ])

    await update.message.reply_text(
        "عکسی که می‌خوای حذف کنی انتخاب کن:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def confirm_delete(update, context):
    query = update.callback_query
    await query.answer()

    if not is_admin(update.effective_user.id):
        await query.message.reply_text("اجازه دسترسی نداری.")
        return

    photo_id = int(query.data.replace("del_", ""))

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()

    if deleted:
        await query.edit_message_text("عکس با موفقیت حذف شد.")
    else:
        await query.edit_message_text("این عکس قبلاً حذف شده یا وجود ندارد.")


def photo_conversation():
    return ConversationHandler(
        entry_points=[CommandHandler("addphoto", addphoto)],
        states={
            WAITING_PHOTO: [
                MessageHandler(filters.PHOTO, receive_photo)
            ],
            WAITING_CATEGORY: [
                CallbackQueryHandler(save_photo, pattern=r"^save_\d+$")
            ],
        },
        fallbacks=[],
    )

