from database import connect

OWNER_ID = 6156852287


def is_owner(user_id):
    return user_id == OWNER_ID


def add_admin(update, context):
    if not is_owner(update.effective_user.id):
        update.message.reply_text("فقط صاحب ربات اجازه افزودن ادمین دارد.")
        return

    if not context.args:
        update.message.reply_text("روش استفاده:\n/addadmin آیدی عددی")
        return

    try:
        new_id = int(context.args[0])
    except ValueError:
        update.message.reply_text("آیدی باید عددی باشد.")
        return

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO admins (user_id) VALUES (?)",
        (new_id,)
    )
    conn.commit()
    conn.close()

    update.message.reply_text("ادمین اضافه شد.")


def remove_admin(update, context):
    if not is_owner(update.effective_user.id):
        update.message.reply_text("فقط صاحب ربات اجازه حذف ادمین دارد.")
        return

    if not context.args:
        update.message.reply_text("روش استفاده:\n/removeadmin آیدی عددی")
        return

    try:
        admin_id = int(context.args[0])
    except ValueError:
        update.message.reply_text("آیدی باید عددی باشد.")
        return

    if admin_id == OWNER_ID:
        update.message.reply_text("صاحب ربات قابل حذف نیست.")
        return

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM admins WHERE user_id = ?",
        (admin_id,)
    )
    conn.commit()
    conn.close()

    update.message.reply_text("ادمین حذف شد.")