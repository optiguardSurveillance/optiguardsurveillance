import sqlite3
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

DB = "deepalert.db"
CONTROL_BOT_TOKEN = "7731552311:AAFOp7c1sWE9gNbL1nDJ3sxEdLaYO_zwoX0"


def db_connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def get_user_by_chat_id(chat_id):
    conn = db_connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE telegram_chat_id = ?", (str(chat_id),))
    user = cur.fetchone()
    conn.close()
    return user


def set_system_armed(chat_id, armed):
    conn = db_connect()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET system_armed = ? WHERE telegram_chat_id = ?",
        (armed, str(chat_id))
    )
    conn.commit()
    conn.close()


def get_camera(cam_id):
    conn = db_connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM cameras WHERE id = ?", (cam_id,))
    cam = cur.fetchone()
    conn.close()
    return cam


def set_camera_bypass(cam_id, bypass_until):
    conn = db_connect()
    cur = conn.cursor()
    cur.execute(
        "UPDATE cameras SET bypass_until = ? WHERE id = ?",
        (bypass_until, cam_id)
    )
    conn.commit()
    conn.close()


def camera_status_text():
    cam = get_camera(1)
    if not cam:
        return "Cam 1: ❓ Not found"

    if cam["bypass_until"]:
        try:
            until = datetime.strptime(cam["bypass_until"], "%Y-%m-%d %H:%M:%S")
            if datetime.now() < until:
                return f"Cam 1: 🟡 BYPASSED until {cam['bypass_until']}"
        except:
            pass

    return "Cam 1: ✅ ACTIVE"


def main_menu_keyboard():
    keyboard = [
        [InlineKeyboardButton("✅ Arm System", callback_data="arm")],
        [InlineKeyboardButton("⛔ Disarm System", callback_data="disarm")],
        [InlineKeyboardButton("🟡 Bypass Camera", callback_data="bypass_menu")],
        [InlineKeyboardButton("🟢 Remove Bypass", callback_data="unbypass_menu")],
        [InlineKeyboardButton("📊 Status", callback_data="status")],
    ]
    return InlineKeyboardMarkup(keyboard)


def bypass_camera_keyboard():
    keyboard = [
        [InlineKeyboardButton("Cam 1", callback_data="bypass_cam_1")],
        [InlineKeyboardButton("⬅ Back", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def bypass_duration_keyboard(cam_id):
    keyboard = [
        [InlineKeyboardButton("15 min", callback_data=f"bypass_{cam_id}_15")],
        [InlineKeyboardButton("30 min", callback_data=f"bypass_{cam_id}_30")],
        [InlineKeyboardButton("1 hour", callback_data=f"bypass_{cam_id}_60")],
        [InlineKeyboardButton("2 hours", callback_data=f"bypass_{cam_id}_120")],
        [InlineKeyboardButton("⬅ Back", callback_data="bypass_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


def unbypass_keyboard():
    keyboard = [
        [InlineKeyboardButton("Cam 1", callback_data="unbypass_1")],
        [InlineKeyboardButton("⬅ Back", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    user = get_user_by_chat_id(chat_id)

    if not user:
        await update.message.reply_text(
            "❌ Your Telegram is not linked to an OptiGuard account yet."
        )
        return

    await update.message.reply_text(
        "🛡️ Welcome to OptiGuard Control.\n\nChoose an action:",
        reply_markup=main_menu_keyboard()
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    chat_id = str(query.message.chat.id)
    user = get_user_by_chat_id(chat_id)

    if not user:
        await query.edit_message_text(
            "❌ Your Telegram is not linked to an OptiGuard account yet."
        )
        return

    data = query.data

    if data == "main_menu":
        await query.edit_message_text(
            "🛡️ OptiGuard Control\n\nChoose an action:",
            reply_markup=main_menu_keyboard()
        )

    elif data == "arm":
        set_system_armed(chat_id, 1)
        await query.edit_message_text(
            "✅ System armed successfully.",
            reply_markup=main_menu_keyboard()
        )

    elif data == "disarm":
        set_system_armed(chat_id, 0)
        await query.edit_message_text(
            "⛔ System disarmed successfully.",
            reply_markup=main_menu_keyboard()
        )

    elif data == "status":
        user = get_user_by_chat_id(chat_id)
        armed_text = "✅ ARMED" if user["system_armed"] == 1 else "⛔ DISARMED"
        cam_text = camera_status_text()

        await query.edit_message_text(
            f"📊 OptiGuard Status\n\nSystem: {armed_text}\n{cam_text}",
            reply_markup=main_menu_keyboard()
        )

    elif data == "bypass_menu":
        await query.edit_message_text(
            "🟡 Select a camera to bypass:",
            reply_markup=bypass_camera_keyboard()
        )

    elif data == "bypass_cam_1":
        await query.edit_message_text(
            "⏱ Choose bypass duration for Cam 1:",
            reply_markup=bypass_duration_keyboard(1)
        )

    elif data.startswith("bypass_"):
        parts = data.split("_")
        if len(parts) == 3:
            cam_id = int(parts[1])
            minutes = int(parts[2])

            until_dt = datetime.now() + timedelta(minutes=minutes)
            until_str = until_dt.strftime("%Y-%m-%d %H:%M:%S")
            set_camera_bypass(cam_id, until_str)

            await query.edit_message_text(
                f"🟡 Cam {cam_id} bypassed for {minutes} minutes.\nUntil: {until_str}",
                reply_markup=main_menu_keyboard()
            )

    elif data == "unbypass_menu":
        await query.edit_message_text(
            "🟢 Select a camera to remove bypass:",
            reply_markup=unbypass_keyboard()
        )

    elif data.startswith("unbypass_"):
        parts = data.split("_")
        if len(parts) == 2:
            cam_id = int(parts[1])
            set_camera_bypass(cam_id, None)

            await query.edit_message_text(
                f"✅ Cam {cam_id} bypass removed.",
                reply_markup=main_menu_keyboard()
            )


def main():
    app = ApplicationBuilder().token(CONTROL_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("🤖 OptiGuard Control Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()