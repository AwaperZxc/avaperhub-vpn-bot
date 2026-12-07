#!/usr/bin/env python3
import logging
from anthropic import Anthropic
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

BOT_TOKEN = "9262821612:AAFKMfKgH9y052rHrFFp1x0JrwK9LgSs-vM"
ANTHROPIC_KEY = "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"
ADMIN_ID = 8479084318
SUPPORT_LINK = "https://t.me/deflubinsk"
BOT_SHOP_URL = "https://t.me/AvaperHubVPN_bot"

SYSTEM_PROMPT = """Ты ИИ-ассистент сервиса AvaperHub VPN. Отвечай коротко и дружелюбно на русском. Тарифы: 1 месяц 150р, 3 месяца 400р, 6 месяцев 700р. Серверы: США, Нидерланды, Финляндия, Германия. Приложения: INCY или Happ. Триал 7 дней бесплатно. Оплата: https://t.me/AvaperHubVPN_bot. Поддержка: https://t.me/deflubinsk"""

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
anthropic = Anthropic(api_key=ANTHROPIC_KEY)
user_histories = {}

def get_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 Купить подписку", url=BOT_SHOP_URL)],
        [InlineKeyboardButton("📱 Как подключиться", callback_data="how")],
        [InlineKeyboardButton("❓ Спросить ИИ", callback_data="ai")],
        [InlineKeyboardButton("💬 Поддержка", url=SUPPORT_LINK)],
    ])

async def ask_claude(uid, msg):
    if uid not in user_histories:
        user_histories[uid] = []
    user_histories[uid].append({"role": "user", "content": msg})
    r = anthropic.messages.create(
        model="claude-haiku-4-5", max_tokens=500,
        system=SYSTEM_PROMPT, messages=user_histories[uid][-10:]
    )
    ans = r.content[0].text
    user_histories[uid].append({"role": "assistant", "content": ans})
    return ans

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Привет, {update.effective_user.first_name}! 👋\n\nЯ ИИ-ассистент *AvaperHub | VPN* 🟣\n\n🎁 Триал 7 дней бесплатно\n🌍 США, Нидерланды, Финляндия, Германия\n⚡️ До 250 Мбит/с",
        parse_mode="Markdown", reply_markup=get_kb()
    )

async def btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "how":
        await q.edit_message_text("📱 Установи *INCY* или *Happ*, получи ссылку в боте и вставь в приложение ✅", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="back")]]))
    elif q.data == "ai":
        await q.edit_message_text("🤖 Напиши свой вопрос — отвечу!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="back")]]))
    elif q.data == "back":
        await q.edit_message_text("🟣 *AvaperHub | VPN*\nВыбери:", parse_mode="Markdown", reply_markup=get_kb())

async def msg_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    try:
        ans = await ask_claude(update.effective_user.id, update.message.text)
        await update.message.reply_text(ans, reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🛒 Купить", url=BOT_SHOP_URL)],
            [InlineKeyboardButton("💬 Поддержка", url=SUPPORT_LINK)],
        ]))
    except Exception as e:
        logger.error(e)
        await update.message.reply_text("Ошибка, попробуй ещё раз.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", start))
    app.add_handler(CallbackQueryHandler(btn))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, msg_handler))
    logger.info("AvaperHub VPN бот запущен!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
