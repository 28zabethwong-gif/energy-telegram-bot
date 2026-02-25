import os
from flask import Flask, request
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
YOUR_CHAT_ID = os.environ.get("YOUR_CHAT_ID")

app = Flask(__name__)
application = ApplicationBuilder().token(TOKEN).build()

WELCOME_MESSAGE = "Hi Angelina, checking in on your energy levels, what are the feels now?"

def energy_keyboard():
    values = [-10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 10]
    buttons = []
    row = []
    for v in values:
        row.append(InlineKeyboardButton(str(v), callback_data=str(v)))
        if len(row) == 4:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(buttons)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        WELCOME_MESSAGE,
        reply_markup=energy_keyboard()
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    energy_value = query.data

    await query.edit_message_text(
        text=f"Energy level recorded: {energy_value}"
    )

    if YOUR_CHAT_ID:
        await context.bot.send_message(
            chat_id=YOUR_CHAT_ID,
            text=f"Angelina's energy level is now: {energy_value}"
        )

application.add_handler(CommandHandler("start", start))
application.add_handler(CallbackQueryHandler(button))

@app.route("/")
def home():
    return "Bot is running!"

@app.route(f"/{TOKEN}", methods=["POST"])
async def webhook():
    update = Update.de_json(request.get_json(force=True), application.bot)
    await application.process_update(update)
    return "ok"
