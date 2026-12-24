from telegram import Update
from telegram.ext import (
    CommandHandler,
    ContextTypes,
)

from database import connect

OWNER_ID = 6156852287


def is_owner(user_id):
    return user_id == OWNER_ID


async def add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("فقط صاحب ربات اجازه این کار را دارد.")
        return

    if not context.args:
        await update.message.reply_text(
            "روش استفاده:\n/addadmin آیدی_عددی"
        )
        return

    try:
        user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("آیدی باید عددی باشد.")
        return

    if user_id == OWNER_ID:
        await update.message.reply_text("صاحب ربات از قبل دسترسی کامل دارد.")
        return

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT OR IGNORE INTO admins (user_id) VALUES (?)",
        (user_id,)
    )

    conn.commit()
    conn.close()

    await update.message.reply_text("ادمین با موفقیت اضافه شد! ✅")


async def remove_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("فقط صاحب ربات اجازه این کار را دارد.")
        return

    if not context.args:
        await update.message.reply_text(
            "روش استفاده:\n/removeadmin آیدی_عددی"
        )
        return

    try:
        user_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("آیدی باید عددی باشد.")
        return

    if user_id == OWNER_ID:
        await update.message.reply_text("امکان حذف صاحب ربات وجود ندارد.")
        return

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM admins WHERE user_id = ?",
        (user_id,)
    )

    conn.commit()
    deleted = cursor.rowcount
    conn.close()

    if deleted:
        await update.message.reply_text("ادمین حذف شد. ✅")
    else:
        await update.message.reply_text("این آیدی در فهرست ادمین‌ها نبود.")


async def list_admins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user.id):
        await update.message.reply_text("فقط صاحب ربات اجازه این کار را دارد.")
        return

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT user_id FROM admins ORDER BY user_id")
    admins = cursor.fetchall()

    conn.close()

    if not admins:
        await update.message.reply_text("هنوز ادمین دیگری ثبت نشده.")
        return

    result = "فهرست ادمین‌ها:\n\n"

    for admin in admins:
        result += f"آیدی: {admin[0]}\n"

    await update.message.reply_text(result)


def admin_handlers(app):
    app.add_handler(CommandHandler("addadmin", add_admin))
    app.add_handler(CommandHandler("removeadmin", remove_admin))
    app.add_handler(CommandHandler("admins", list_admins))
