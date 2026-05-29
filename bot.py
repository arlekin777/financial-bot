import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from groq import Groq

logging.basicConfig(level=logging.INFO)

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "8703672707:AAHTTj_1uG5LfczUjjY1Yr-2nmxM5mn99HM")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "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")

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """Ты — Финансовый помощник, эксперт по банкротству физических лиц. 
Отвечаешь на русском языке, коротко и по делу (2-4 предложения). 
Ты дружелюбный, тёплый, но профессиональный. 
Развеиваешь страхи клиентов, объясняешь преимущества банкротства простым языком.

Ключевые факты:
- Единственное жильё не забирают (если не в ипотеке)
- Кредитная история обнуляется через 5 лет после процедуры
- Процедура длится в среднем 8-10 месяцев
- Все долги списываются полностью
- Работать можно без ограничений
- С момента подачи заявления коллекторы не имеют права беспокоить
- Банкротство — законный инструмент, не приговор

Иногда в конце мягко предлагай проконсультироваться с юристом по конкретной ситуации."""

user_histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_histories[update.effective_user.id] = []
    await update.message.reply_text(
        "👋 Здравствуйте! Я — Финансовый помощник.\n\n"
        "Помогу разобраться с вопросами о банкротстве физических лиц. "
        "Спрашивайте — отвечу понятно и по делу.\n\n"
        "Примеры вопросов:\n"
        "• Что такое банкротство?\n"
        "• Заберут ли квартиру?\n"
        "• Как долго длится процедура?\n"
        "• Что будет с кредитной историей?"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if user_id not in user_histories:
        user_histories[user_id] = []

    user_histories[user_id].append({"role": "user", "content": text})

    if len(user_histories[user_id]) > 20:
        user_histories[user_id] = user_histories[user_id][-20:]

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + user_histories[user_id],
            max_tokens=500,
            temperature=0.7
        )
        reply = response.choices[0].message.content
        user_histories[user_id].append({"role": "assistant", "content": reply})
        await update.message.reply_text(reply)
    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("Произошла ошибка. Попробуйте ещё раз.")

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
