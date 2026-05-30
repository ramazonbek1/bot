import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters
)
from collections import Counter
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# Берем токен из переменных окружения Render
BOT_TOKEN = os.environ.get("BOT_TOKEN")

# Символы для анализа
SYMBOLS = [
    ("🍅 ПОМИДОР", "pomidor"), ("🥬 КАПУСТА", "kapusta"),
    ("🌽 КУКУРУЗА", "kukuruza"), ("🥕 МОРКОВКА", "sabzi"),
    ("🌭 ХОТ-ДОГ", "hotdog"), ("🍢 ШАШЛЫК", "shashlyk"),
    ("🍗 АКАРОЧКА", "akarochka"), ("🥩 ГУШТ", "gusht"),
]

# Хранилище данных пользователей
user_data = {}

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_data:
        user_data[user_id] = []

    keyboard = []
    row = []
    for name, symbol in SYMBOLS:
        row.append(InlineKeyboardButton(name, callback_data=f"add_{symbol}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)

    keyboard.extend([
        [InlineKeyboardButton("📊 СТАТИСТИКА", callback_data="stats"),
         InlineKeyboardButton("🔮 ПРОГНОЗ", callback_data="predict")],
        [InlineKeyboardButton("💡 ПОМОЩЬ", callback_data="help"),
         InlineKeyboardButton("🔄 СБРОС", callback_data="reset")]
    ])

    await update.message.reply_text(
        "🎮 GREEDY BIGO ANALYZER\n\n"
        "Твой помощник в игре GREEDY!\n"
        "Выбери выпавший символ:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Обработка кнопок
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()
    data = query.data

    if data.startswith("add_"):
        symbol = data.replace("add_", "")
        symbol_name = next(name for name, sym in SYMBOLS if sym == symbol)

        if user_id not in user_data:
            user_data[user_id] = []
        user_data[user_id].append(symbol)

        total = len(user_data[user_id])
        await query.edit_message_text(f"✅ {symbol_name}\n📊 Всего записей: {total}")

    elif data == "stats":
        history = user_data.get(user_id, [])
        if not history:
            await query.edit_message_text("📊 Нет данных. Начни записывать символы!")
            return

        counts = Counter(history)
        total = len(history)
        stats_text = f"📊 Статистика ({total} раундов):\n\n"
        for name, symbol in SYMBOLS:
            count = counts.get(symbol, 0)
            percent = (count / total) * 100 if total else 0
            if count > 0:
                stats_text += f"{name}: {count} ({percent:.1f}%)\n"

        await query.edit_message_text(stats_text)

    elif data == "predict":
        history = user_data.get(user_id, [])
        if len(history) < 3:
            await query.edit_message_text("🔮 Нужно минимум 3 записи для прогноза")
            return

        counts = Counter(history)
        total = len(history)
        pred_text = "🔮 Прогноз на следующий раунд:\n\n"
        for (symbol, count) in counts.most_common(3):
            name = next(n for n, s in SYMBOLS if s == symbol)
            percent = (count / total) * 100
            pred_text += f"{name}: {percent:.1f}%\n"

        current_hour = datetime.now().hour
        if 18 <= current_hour <= 23:
            pred_text += "\n🌙 Вечер - время для смелых ставок!"
        elif 6 <= current_hour <= 12:
            pred_text += "\n☀️ Утро - играй осторожно"

        await query.edit_message_text(pred_text)

    elif data == "help":
        await query.edit_message_text(
            "💡 Как использовать бота:\n\n"
            "1. После КАЖДОГО раунда GREEDY нажимай на выпавший символ\n"
            "2. После 3+ записей смотри 'Прогноз'\n"
            "3. Используй 'Статистику' для анализа\n\n"
            "🎯 Советы по GREEDY:\n"
            "• Мясо чаще вечером\n"
            "• Овощи популярны утром\n"
            "• Следи за сериями символов"
        )

    elif data == "reset":
        if user_id in user_data:
            user_data[user_id] = []
        await query.edit_message_text("🔄 Данные сброшены!")

# Обработка любых текстов кроме команд
async def fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Нажми /start для меню")

# Точка входа
def main():
    if not BOT_TOKEN:
        print("❌ Ошибка: BOT_TOKEN не установлен в переменных окружения!")
        return

    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback))

    print("🚀 Бот запущен на Render!")
    print("🔗 Найди в Telegram: @GREEDYBIGO_BOT")
    application.run_polling()

if __name__ == "__main__":
    main()
