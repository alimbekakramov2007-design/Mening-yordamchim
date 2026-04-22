import logging
import json
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    ContextTypes, filters, ConversationHandler
)

TOKEN = os.environ.get("BOT_TOKEN", "YOUR_TOKEN_HERE")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_FILE = "data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"goals": [], "meetings": [], "reminders": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

ADD_GOAL, ADD_MEETING_NAME, ADD_MEETING_TIME, ADD_REMINDER_TEXT, ADD_REMINDER_TIME = range(5)

main_keyboard = ReplyKeyboardMarkup([
    ["🎯 Maqsadlar", "📅 Uchrashuvlar"],
    ["⏰ Eslatmalar", "📋 Hammasi"],
    ["ℹ️ Yordam"]
], resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Salom! Men sizning shaxsiy yordamchingizman.\n\n"
        "🎯 Maqsadlar\n📅 Uchrashuvlar\n⏰ Eslatmalar",
        reply_markup=main_keyboard
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 Menyudan foydalaning!",
        reply_markup=main_keyboard
    )

async def goals_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    goals = data.get("goals", [])
    if goals:
        text = "🎯 Maqsadlar:\n\n"
        for i, g in enumerate(goals, 1):
            status = "✅" if g.get("done") else "⭕"
            text += f"{status} {i}. {g['text']}\n"
        text += "\nYangi maqsad yozing:"
    else:
        text = "🎯 Maqsad yo'q.\nBirinchi maqsadingizni yozing:"
    await update.message.reply_text(text)
    return ADD_GOAL

async def add_goal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    data = load_data()
    data["goals"].append({"text": text, "done": False})
    save_data(data)
    await update.message.reply_text(f"✅ Maqsad qo'shildi: {text}", reply_markup=main_keyboard)
    return ConversationHandler.END

async def meetings_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    meetings = data.get("meetings", [])
    if meetings:
        text = "📅 Uchrashuvlar:\n\n"
        for i, m in enumerate(meetings, 1):
            text += f"📌 {i}. {m['name']} — {m['time']}\n"
        text += "\nYangi uchrashuv nomi:"
    else:
        text = "📅 Uchrashuv yo'q.\nUchrashuv nomini yozing:"
    await update.message.reply_text(text)
    return ADD_MEETING_NAME

async def add_meeting_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["meeting_name"] = update.message.text
    await update.message.reply_text(f"Qachon? (masalan: Ertaga soat 14:00):")
    return ADD_MEETING_TIME

async def add_meeting_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = context.user_data.get("meeting_name", "")
    time_text = update.message.text
    data = load_data()
    data["meetings"].append({"name": name, "time": time_text})
    save_data(data)
    await update.message.reply_text(f"✅ Uchrashuv: {name} — {time_text}", reply_markup=main_keyboard)
    return ConversationHandler.END

async def reminders_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    reminders = data.get("reminders", [])
    if reminders:
        text = "⏰ Eslatmalar:\n\n"
        for i, r in enumerate(reminders, 1):
            text += f"🔔 {i}. {r['text']} — {r['time']}\n"
        text += "\nYangi eslatma matni:"
    else:
        text = "⏰ Eslatma yo'q.\nEslatma matnini yozing:"
    await update.message.reply_text(text)
    return ADD_REMINDER_TEXT

async def add_reminder_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["reminder_text"] = update.message.text
    await update.message.reply_text("Qachon eslatay?:")
    return ADD_REMINDER_TIME

async def add_reminder_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = context.user_data.get("reminder_text", "")
    time_text = update.message.text
    data = load_data()
    data["reminders"].append({"text": text, "time": time_text})
    save_data(data)
    await update.message.reply_text(f"✅ Eslatma: {text} — {time_text}", reply_markup=main_keyboard)
    return ConversationHandler.END

async def show_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    text = "📋 Barcha ma'lumotlar:\n\n"
    goals = data.get("goals", [])
    text += f"🎯 Maqsadlar ({len(goals)}):\n"
    for i, g in enumerate(goals, 1):
        text += f"  {'✅' if g.get('done') else '⭕'} {i}. {g['text']}\n"
    meetings = data.get("meetings", [])
    text += f"\n📅 Uchrashuvlar ({len(meetings)}):\n"
    for i, m in enumerate(meetings, 1):
        text += f"  📌 {i}. {m['name']} — {m['time']}\n"
    reminders = data.get("reminders", [])
    text += f"\n⏰ Eslatmalar ({len(reminders)}):\n"
    for i, r in enumerate(reminders, 1):
        text += f"  🔔 {i}. {r['text']} — {r['time']}\n"
    await update.message.reply_text(text, reply_markup=main_keyboard)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Bekor qilindi.", reply_markup=main_keyboard)
    return ConversationHandler.END

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    goal_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^🎯 Maqsadlar$"), goals_menu)],
        states={ADD_GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_goal)]},
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    meeting_conv = ConversationHandler(
        entry_points=[MessageHandler(filters.Regex("^📅 Uchrashuvlar$"), meetings_menu)],
        states={
            ADD_MEETING_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_meeting_name)],
            ADD_MEETING_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_meeting_time)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )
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
