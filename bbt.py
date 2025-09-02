import asyncio
import random
import sys
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# === CONFIGURATION ===
TOKEN = "8289902233:AAHXOtnUVJkLHKg4VsblPiIgX1dhuiPoAww"  # Replace this
APP_URL = "https://your-app-name.onrender.com"  # Replace this
PORT = 8080

SITES = ['HGZY', '1XBET', 'MCW', 'BAJI LIVE', 'Nagad88']
user_states = {}

# === PREDICTION FUNCTION ===
async def generate_prediction(site_name):
    multiplier = round(random.uniform(1.01, 12.9), 2)
    return f"📈 Prediction for {site_name}: {multiplier}x"

# === /start COMMAND ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(site, callback_data=f'start_{site}')] for site in SITES]
    keyboard.append([InlineKeyboardButton("🛑 Stop All", callback_data='stop_all')])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text('🔍 Choose a site to start prediction:', reply_markup=reply_markup)

# === PREDICTION LOOP ===
async def prediction_loop(update: Update, context: ContextTypes.DEFAULT_TYPE, site_name: str):
    user_id = update.effective_user.id
    user_state = user_states.setdefault(user_id, {})
    counter = user_state.get(f'{site_name}_counter', 0)

    while user_state.get(f'{site_name}_running', False):
        prediction = await generate_prediction(site_name)
        await context.bot.send_message(chat_id=update.effective_chat.id, text=prediction)

        counter += 1
        user_state[f'{site_name}_counter'] = counter

        if counter % 100 == 0:
            await context.bot.send_message(chat_id=update.effective_chat.id, text=f"🎉 {site_name} - 100 predictions done!")

        await asyncio.sleep(5)

    await context.bot.send_message(chat_id=update.effective_chat.id, text=f"🛑 Prediction stopped for {site_name}.")

# === BUTTON HANDLER ===
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    user_state = user_states.setdefault(user_id, {})
    data = query.data

    if data.startswith('start_'):
        site = data.split('_')[1]
        if not user_state.get(f'{site}_running', False):
            user_state[f'{site}_running'] = True
            context.application.create_task(prediction_loop(update, context, site))
            await query.edit_message_text(f"✅ Started prediction for {site}.")
        else:
            await query.edit_message_text(f"⚠️ Prediction already running for {site}.")

    elif data == 'stop_all':
        for site in SITES:
            user_state[f'{site}_running'] = False
        await query.edit_message_text("🛑 Stopped all predictions.")

# === MAIN FUNCTION ===
async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("🚀 Bot is running with webhook...")

    await app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        webhook_url=f"{APP_URL}/webhook/{TOKEN}"
    )

# === ENTRYPOINT ===
if __name__ == '__main__':
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    try:
        asyncio.run(main())
    except RuntimeError as e:
        if "cannot be closed" in str(e).lower():
            print("⚠️ Warning: Event loop issue on Windows. Try restarting VS Code or using 'python -m asyncio' to run.")
        else:
            raise
