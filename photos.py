import random
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from database import connect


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
            InlineKeyboardButton(name, callback_data=f"cat_{category_id}")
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
        await query.message.reply_text("هنوز عکسی برای این دسته ثبت نشده.")
        return

    photo = random.choice(photos)[0]
    await query.message.reply_photo(photo=photo)


async def addphoto(update, context):
    await update.message.reply_text("این بخش را بعد از تست استارت اصلاح می‌کنیم.")


async def add_category_callback(update, context):
    await update.callback_query.answer()


async def receive_photo(update, context):
    return