from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler,
    MessageHandler, filters, ContextTypes
)
import os

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["👤 Профиль", "🎁 Бонус"],
        ["🎮 Играть", "ℹ️ Помощь"]
    ]

    await update.message.reply_text(
        "🔥 Добро пожаловать в Radical Bot!",
        reply_markup=ReplyKeyboardMarkup(
            keyboard, resize_keyboard=True
        )
    )

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answers = {
        "👤 Профиль": f"👤 {update.effective_user.first_name}",
        "🎁 Бонус": "🎁 Скоро появится!",
        "🎮 Играть": "🎮 Игра в разработке!",
        "ℹ️ Помощь": "Выбери кнопку в меню."
    }

    await update.message.reply_text(
        answers.get(update.message.text, "Выбери кнопку 👇")
    )

app = Application.builder().token(os.environ["BOT_TOKEN"]).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))
app.run_polling()
