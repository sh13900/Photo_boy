from telegram import Update
from telegram.ext import CommandHandler, ContextTypes

from database import connect

OWNER_ID = 6156852287


async def add_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("فقط صاحب بات اجازه دارد.")
        return

    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(
            "روش استفاده:\n/addadmin آیدی_عددی"
        )
        return

    user_id = int(context.args[0])

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO admins (user_id) VALUES (?)",
        (user_id,)
    )
    conn.commit()
    conn.close()

    await update.message.reply_text("ادمین اضافه شد.")


async def remove_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("فقط صاحب بات اجازه دارد.")
        return

    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(
            "روش استفاده:\n/removeadmin آیدی_عددی"
        )
        return

    user_id = int(context.args[0])

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM admins WHERE user_id = ?",
        (user_id,)
    )
    conn.commit()
    conn.close()

    await update.message.reply_text("ادمین حذف شد.")


async def list_admins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        await update.message.reply_text("فقط صاحب بات اجازه دارد.")
        return

    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM admins")
    admins = cursor.fetchall()
    conn.close()

    if not admins:
        await update.message.reply_text("هنوز ادمینی ثبت نشده.")
        return

    result = "لیست ادمین‌ها:\n"
    for admin in admins:
        result += f"{admin[0]}\n"

    await update.message.reply_text(result)


def admin_handlers(app):
    app.add_handler(CommandHandler("addadmin", add_admin))
    app.add_handler(CommandHandler("removeadmin", remove_admin))
    app.add_handler(CommandHandler("admins", list_admins))
