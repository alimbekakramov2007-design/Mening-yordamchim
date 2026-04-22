import logging
import json
import os
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters, ConversationHandler
)

# --- TOKEN ---
TOKEN = os.environ.get("BOT_TOKEN", "YOUR_TOKEN_HERE")

# --- Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Ma'lumotlar fayli ---
DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"goals": [], "meetings": [], "reminders": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# --- Holatlar ---
ADD_GOAL, ADD_MEETING_NAME, ADD_MEETING_TIME, ADD_REMINDER_TEXT, ADD_REMINDER_TIME = range(5)

# --- Asosiy menyu ---
main_keyboard = ReplyKeyboardMarkup([
    ["🎯 Maqsadlar", "📅 Uchrashuvlar"],
    ["⏰ Eslatmalar", "📋 Hammasi"],
    ["ℹ️ Yordam"]
], resize_keyboard=True)

# --- /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Salom! Men sizning shaxsiy yordamchingizman.\n\n"
        "Quyidagilarni qila olaman:\n"
        "🎯 Maqsadlaringizni saqlash\n"
        "📅 Uchrashuvlarni belgilash\n"
        "⏰ Eslatmalar yuborish\n\n"
        "Boshlaylik! 👇",
        reply_markup=main_keyboard
    )

# --- Yordam ---
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *Qo'llanma:*\n\n"
        "🎯 *Maqsadlar* — yangi maqsad qo'shish\n"
        "📅 *Uchrashuvlar* — uchrashuv belgilash\n"
        "⏰ *Eslatmalar* — eslatma qo'shish\n"
        "📋 *Hammasi* — barcha ma'lumotlar\n\n"
        "Har doim /start bosib qayta boshlash mumkin.",
        parse_mode="Markdown",
        reply_markup=main_keyboard
    )

# ========================
# MAQSADLAR
# ========================
async def goals_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    goals = data.get("goals", [])
    
    if goals:
        text = "🎯 *Maqsadlaringiz:*\n\n"
        for i, g in enumerate(goals, 1):
            status = "✅" if g.get("done") else "⭕"
            text += f"{status} {i}. {g['text']}\n"
        text += "\nYangi maqsad qo'shish uchun yozing:"
    else:
        text = "🎯 Hali maqsad yo'q.\n\nBirinchi maqsadingizni yozing:"
    
    await update.message.reply_text(text, parse_mode="Markdown")
    return ADD_GOAL

async def add_goal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    data = load_data()
    data["goals"].append({"text": text, "done": False, "date": str(datetime.now().date())})
    save_data(data)
    await update.message.reply_text(
        f"✅ Maqsad qo'shildi:\n*{text}*\n\nBoshqa maqsad qo'shish uchun yozing yoki menyuga qayting.",
        parse_mode="Markdown",
        reply_markup=main_keyboard
    )
    return ConversationHandler.END

# ========================
# UCHRASHUVLAR
# ========================
async def meetings_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    meetings = data.get("meetings", [])
    
    if meetings:
        text = "📅 *Uchrashuvlaringiz:*\n\n"
        for i, m in enumerate(meetings, 1):
            text += f"📌 {i}. {m['name']}\n   🕐 {m['time']}\n\n"
        text += "Yangi uchrashuv nomi:"
    else:
        text = "📅 Hali uchrashuv yo'q.\n\nUchrashuv nomini yozing:"
    
    await update.message.reply_text(text, parse_mode="Markdown")
    return ADD_MEETING_NAME

async def add_meeting_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["meeting_name"] = update.message.text
    await update.message.reply_text(
        f"✏️ *{update.message.text}* — qachon?\n\nVaqtni yozing (masalan: *Ertaga soat 14:00*):",
        parse_mode="Markdown"
    )
    return ADD_MEETING_TIME

async def add_meeting_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = context.user_data.get("meeting_name", "")
    time_text = update.message.text
    data = load_data()
    data["meetings"].append({"name": name, "time": time_text})
    save_data(data)
    await update.message.reply_text(
        f"✅ Uchrashuv qo'shildi!\n\n📌 *{name}*\n🕐 {time_text}",
        parse_mode="Markdown",
        reply_markup=main_keyboard
    )
    return ConversationHandler.END

# ========================
# ESLATMALAR
# ========================
async def reminders_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    reminders = data.get("reminders", [])
    
    if reminders:
        text = "⏰ *Eslatmalaringiz:*\n\n"
        for i, r in enumerate(reminders, 1):
            text += f"🔔 {i}. {r['text']}\n   🕐 {r['time']}\n\n"
        text += "Yangi eslatma matni:"
    else:
        text = "⏰ Hali eslatma yo'q.\n\nEslatma matnini yozing:"
    
    await update.message.reply_text(text, parse_mode="Markdown")
    return ADD_REMINDER_TEXT

async def add_reminder_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["reminder_text"] = update.message.text
    await update.message.reply_text(
        f"🔔 *{update.message.text}*\n\nQachon eslatay? (masalan: *Har kuni soat 09:00*):",
        parse_mode="Markdown"
    )
    return ADD_REMINDER_TIME

async def add_reminder_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = context.user_data.get("reminder_text", "")
    time_text = update.message.text
    data = load_data()
    data["reminders"].append({"text": text, "time": time_text})
    save_data(data)
    await update.message.reply_text(
        f"✅ Eslatma qo'shildi!\n\n🔔 *{text}*\n🕐 {time_text}",
        parse_mode="Markdown",
        reply_markup=main_keyboard
    )
    return ConversationHandler.END

# ========================
# HAMMASI KO'RISH
# ========================
async def show_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    text = "📋 *Barcha ma'lumotlar:*\n\n"
    
    goals = data.get("goals", [])
    text += f"🎯 *Maqsadlar ({len(goals)} ta):*\n"
    if goals:
        for i, g in enumerate(goals, 1):
            status = "✅" if g.get("done") else "⭕"
            text += f"  {status} {i}. {g['text']}\n"
    else:
        text += "  Hali yo'q\n"
    
    text += "\n"
    meetings = data.get("meetings", [])
    text += f"📅 *Uchrashuvlar ({len(meetings)} ta):*\n"
    if meetings:
        for i, m in enumerate(meetings, 1):
            text += f"  📌 {i}. {m['name']} — {m['time']}\n"
    else:
        text += "  Hali yo'q\n"
    
    text += "\n"
    reminders = data.get("reminders", [])
    text += f"⏰ *Eslatmalar ({len(reminders)} ta):*\n"
    if reminders:
        for i, r in enumerate(reminders, 1):
            text += f"  🔔 {i}. {r['text']} — {r['time']}\n"
    else:
        text += "  Hali yo'q\n"
    
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_keyboard)

# ========================
# BEKOR QILISH
# ========================
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi.", reply_markup=main_keyboard)
    return ConversationHandler.END

# ========================
# MAIN
# ========================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Maqsad conversation
    goal_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^🎯 Maqsadlar$"), goals_menu)],
        states={ADD_GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_goal)]},
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    # Uchrashuv conversation
    meeting_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📅 Uchrashuvlar$"), meetings_menu)],
        states={
            ADD_MEETING_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_meeting_name)],
            ADD_MEETING_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_meeting_time)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    # Eslatma conversation
    reminder_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^⏰ Eslatmalar$"), reminders_menu)],
        states={
            ADD_REMINDER_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_reminder_text)],
            ADD_REMINDER_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_reminder_time)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(goal_conv)
    app.add_handler(meeting_conv)
    app.add_handler(reminder_conv)
    app.add_handler(MessageHandler(filters.Regex("^📋 Hammasi$"), show_all))
    app.add_handler(MessageHandler(filters.Regex("^ℹ️ Yordam$"), help_command))

    print("✅ Bot ishga tushdi!")
    app.run_polling()

if __name__ == "__main__":
    main()
