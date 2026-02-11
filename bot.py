import os
import logging
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

# -------- LOGGING (مهم جداً لمنع crash صامت) --------
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

TOKEN = os.environ.get("TOKEN")
if not TOKEN:
    raise ValueError("TOKEN environment variable not set")

NAME, WILAYA, JOB, PHONE = range(4)

# -------- DATABASE --------
def init_db():
    conn = sqlite3.connect("harfi.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS workers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tg_id INTEGER,
            name TEXT,
            wilaya TEXT,
            job TEXT,
            phone TEXT
        )
    """)
    conn.commit()
    conn.close()

# -------- START --------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔧 أحتاج حرفي", callback_data="need_worker")],
        [InlineKeyboardButton("👷‍♂️ أنا حرفي", callback_data="register_worker")]
    ]

    if update.message:
        await update.message.reply_text(
            "مرحبا بك في حِرَفي 👋",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# -------- REGISTER WORKER --------
async def register_worker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.message.reply_text("✏️ اكتب اسمك الكامل:")
    return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text

    keyboard = [
        [InlineKeyboardButton("المدية", callback_data="rw_medea")],
        [InlineKeyboardButton("البليدة", callback_data="rw_blida")],
        [InlineKeyboardButton("الجزائر العاصمة", callback_data="rw_algiers")]
    ]

    await update.message.reply_text(
        "📍 اختر ولايتك:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return WILAYA

async def get_wilaya(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    wilaya_map = {
        "rw_medea": "المدية",
        "rw_blida": "البليدة",
        "rw_algiers": "الجزائر العاصمة"
    }
    context.user_data["wilaya"] = wilaya_map.get(query.data, "غير معروف")

    keyboard = [
        [InlineKeyboardButton("⚡ كهربائي", callback_data="rj_electrician")],
        [InlineKeyboardButton("🧱 بناء", callback_data="rj_builder")],
        [InlineKeyboardButton("🎨 صباغ", callback_data="rj_painter")],
        [InlineKeyboardButton("🚿 بلومبي", callback_data="rj_plumber")],
        [InlineKeyboardButton("🔩 حداد", callback_data="rj_blacksmith")]
    ]

    await query.message.reply_text(
        "🔧 اختر مهنتك:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return JOB

async def get_job(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    job_map = {
        "rj_electrician": "كهربائي",
        "rj_builder": "بناء",
        "rj_painter": "صباغ",
        "rj_plumber": "بلومبي",
        "rj_blacksmith": "حداد"
    }
    context.user_data["job"] = job_map.get(query.data, "غير معروف")

    await query.message.reply_text("📞 اكتب رقم هاتفك:")
    return PHONE

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text
    user = update.message.from_user

    conn = sqlite3.connect("harfi.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO workers (tg_id, name, wilaya, job, phone) VALUES (?, ?, ?, ?, ?)",
        (
            user.id,
            context.user_data["name"],
            context.user_data["wilaya"],
            context.user_data["job"],
            phone
        )
    )
    conn.commit()
    conn.close()

    await update.message.reply_text("✅ تم تسجيلك بنجاح.")
    return ConversationHandler.END

# -------- MAIN --------
def main():
    init_db()

    app = ApplicationBuilder().token(TOKEN).build()

    worker_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(register_worker, pattern="register_worker")],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            WILAYA: [CallbackQueryHandler(get_wilaya, pattern="rw_")],
            JOB: [CallbackQueryHandler(get_job, pattern="rj_")],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
        },
        fallbacks=[],
        per_message=True
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(worker_conv)

    app.run_polling()

if __name__ == "__main__":
    main()
import os
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.environ.get("TOKEN")

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello!")

def run_bot():
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.run_polling()

if __name__ == "__main__":
    import threading
    threading.Thread(target=run_bot).start()
    app.run(host="0.0.0.0", port=10000)
import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.environ.get("TOKEN")

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot is working!")

def run_bot():
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.run_polling()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))

    threading.Thread(target=run_bot).start()
    app.run(host="0.0.0.0", port=port)

