from apscheduler.schedulers.asyncio import AsyncIOScheduler
import asyncio
import json
from datetime import datetime

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove
)

TOKEN = "8889790534:AAEQz6v6SAV0GZIwEnfWPYczzFil7fIzvAk"

bot = Bot(token=TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()

users = set()

# Главное меню
async def send_daily_message():

    for user_id in users:

        try:
            await bot.send_message(
                user_id,
                "🌤 Привет! Как твоё настроение сегодня?",
                reply_markup=main_keyboard
            )
        except:
            pass

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📌 Выбрать настроение")],
        [KeyboardButton(text="📊 Моё настроение за неделю")]
    ],
    resize_keyboard=True
)

# Кнопки настроения
mood_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="😊 Хорошо")],
        [KeyboardButton(text="😐 Нормально")],
        [KeyboardButton(text="😢 Плохо")]
    ],
    resize_keyboard=True
)

# Команда start
@dp.message(Command("start"))
async def start(message: types.Message):

    users.add(message.from_user.id)

    await message.answer(
        "Привет! Я бот-трекер настроения 😊",
        reply_markup=main_keyboard
    )

# Выбор настроения
@dp.message(lambda message: message.text == "📌 Выбрать настроение")
async def choose_mood(message: types.Message):
    await message.answer(
        "Какое у тебя настроение?",
        reply_markup=mood_keyboard
    )

# Сохранение настроения
def save_mood(user_id, mood):

    data = []

    try:
        with open("moods.json", "r", encoding="utf-8") as file:
            data = json.load(file)
    except:
        pass

    data.append({
        "user_id": user_id,
        "mood": mood,
        "date": datetime.now().strftime("%d.%m.%Y %H:%M")
    })

    with open("moods.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

# Обработка настроения
@dp.message(lambda message: message.text in [
    "😊 Хорошо",
    "😐 Нормально",
    "😢 Плохо"
])
async def mood_handler(message: types.Message):

    moods = ["😊 Хорошо", "😐 Нормально", "😢 Плохо"]

    if message.text in moods:

        save_mood(message.from_user.id, message.text)

        await message.answer(
            f"Настроение сохранено: {message.text}",
            reply_markup=main_keyboard
        )

# Статистика
@dp.message(lambda message: message.text == "📊 Моё настроение за неделю")
async def stats(message: types.Message):

    try:
        with open("moods.json", "r", encoding="utf-8") as file:
            data = json.load(file)
    except:
        data = []

    user_data = [
        item for item in data
        if item["user_id"] == message.from_user.id
    ]

    if not user_data:
        await message.answer("У тебя пока нет записей.")
        return

    text = "📊 Твои последние записи:\n\n"

    for item in user_data[-7:]:
        text += f"{item['date']} — {item['mood']}\n"

    await message.answer(text)

# Запуск
async def main():

    scheduler.add_job(
        send_daily_message,
        "interval",
        days=1
    )

    scheduler.start()

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())