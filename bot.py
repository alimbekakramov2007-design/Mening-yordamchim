import logging
import json
import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, ConversationHandler

TOKEN = os.environ.get("BOT_TOKEN", "YOUR_TOKEN_HERE")

logging.basicConfig(level=logging.INFO)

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

def start(update, context):
    update.message.reply_text("👋 Salom! Men sizning shaxsiy yordamchingizman.\n\n🎯 Maqsadlar\n📅 Uchrashuvlar\n⏰ Eslatmalar", reply_markup=main_keyboard)

def help_command(update, context):
    update.message.reply_text("📖 Menyudan foydalaning!", reply_markup=main_keyboard)

def goals_menu(update, context):
    data = load_data()
    goals = data.get("goals", [])
    if goals:
        text = "🎯 Maqsadlar:\n\n"
        for i, g in enumerate(goals, 1):
            text += f"{'✅' if g.get('done') else '⭕'} {i}. {g['text']}\n"
        text += "\nYangi maqsad yozing:"
    else:
        text = "🎯 Maqsad yo'q.\nBirinchi maqsadingizni yozing:"
    update.message.reply_text(text)
    return ADD_GOAL

def add_goal(update, context):
    text = update.message.text
    data = load_data()
    data["goals"].append({"text": text, "done": False})
    save_data(data)
    update.message.reply_text(f"✅ Maqsad qo'shildi: {text}", reply_markup=main_keyboard)
    return ConversationHandler.END

def meetings_menu(update, context):
    data = load_data()
    meetings = data.get("meetings", [])
    if meetings:
        text = "📅 Uchrashuvlar:\n\n"
        for i, m in enumerate(meetings, 1):
            text += f"📌 {i}. {m['name']} — {m['time']}\n"
        text += "\nYangi uchrashuv nomi:"
    else:
        text = "📅 Uchrashuv yo'q.\nUchrashuv nomini yozing:"
    update.message.reply_text(text)
    return ADD_MEETING_NAME

def add_meeting_name(update, context):
    context.user_data["meeting_name"] = update.message.text
    update.message.reply_text("Qachon? (masalan: Ertaga soat 14:00):")
    return ADD_MEETING_TIME

def add_meeting_time(update, context):
    name = context.user_data.get("meeting_name", "")
    time_text = update.message.text
    data = load_data()
    data["meetings"].append({"name": name, "time": time_text})
    save_data(data)
    update.message.reply_text(f"✅ Uchrashuv: {name} — {time_text}", reply_markup=main_keyboard)
    return ConversationHandler.END

def reminders_menu(update, context):
    data = load_data()
    reminders = data.get("reminders", [])
    if reminders:
        text = "⏰ Eslatmalar:\n\n"
        for i, r in enumerate(reminders, 1):
            text += f"🔔 {i}. {r['text']} — {r['time']}\n"
        text += "\nYangi eslatma matni:"
    else:
        text = "⏰ Eslatma yo'q.\nEslatma matnini yozing:"
    update.message.reply_text(text)
    return ADD_REMINDER_TEXT

def add_reminder_text(update, context):
    context.user_data["reminder_text"] = update.message.text
    update.message.reply_text("Qachon eslatay?:")
    return ADD_REMINDER_TIME

def add_reminder_time(update, context):
    text = context.user_data.get("reminder_text", "")
    time_text = update.message.text
    data = load_data()
    data["reminders"].append({"text": text, "time": time_text})
    save_data(data)
    update.message.reply_text(f"✅ Eslatma: {text} — {time_text}", reply_markup=main_keyboard)
    return ConversationHandler.END

def show_all(update, context):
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
    update.message.reply_text(text, reply_markup=main_keyboard)

def cancel(update, context):
    update.message.reply_text("❌ Bekor qilindi.", reply_markup=main_keyboard)
    return ConversationHandler.END

def main():
    updater = Updater(TOKEN)
    dp = updater.dispatcher

    goal_conv = ConversationHandler(
        entry_points=[MessageHandler(Filters.regex("^🎯 Maqsadlar$"), goals_menu)],
        states={ADD_GOAL: [MessageHandler(Filters.text & ~Filters.command, add_goal)]},
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    meeting_conv = ConversationHandler(
        entry_points=[MessageHandler(Filters.regex("^📅 Uchrashuvlar$"), meetings_menu)],
        states={
            ADD_MEETING_NAME: [MessageHandler(Filters.text & ~Filters.command, add_meeting_name)],
            ADD_MEETING_TIME: [MessageHandler(Filters.text & ~Filters.command, add_meeting_time)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    reminder_conv = ConversationHandler(
        entry_points=[MessageHandler(Filters.regex("^⏰ Eslatmalar$"), reminders_menu)],
        states={
            ADD_REMINDER_TEXT: [MessageHandler(Filters.text & ~Filters.command, add_reminder_text)],
            ADD_REMINDER_TIME: [MessageHandler(Filters.text & ~Filters.command, add_reminder_time)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("help", help_command))
    dp.add_handler(goal_conv)
    dp.add_handler(meeting_conv)
    dp.add_handler(reminder_conv)
    dp.add_handler(MessageHandler(Filters.regex("^📋 Hammasi$"), show_all))
    dp.add_handler(MessageHandler(Filters.regex("^ℹ️ Yordam$"), help_command))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()