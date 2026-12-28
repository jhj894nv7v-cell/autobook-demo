
import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔧 Услуги"), KeyboardButton(text="📅 Записаться")],
        [KeyboardButton(text="📋 Мои записи"), KeyboardButton(text="📞 Контакты")]
    ],
    resize_keyboard=True
)

services = {
    "Замена масла": "от 1 500 ₽",
    "Диагностика": "от 1 000 ₽",
    "Замена тормозных колодок": "от 2 000 ₽",
    "Комплексное ТО": "от 3 500 ₽"
}

bookings = {}

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "🚘 Добро пожаловать в AutoBook!\n\n"
        "Онлайн-запись в автосервис.\n"
        "Выберите нужный раздел:",
        reply_markup=menu
    )

@dp.message(F.text == "🔧 Услуги")
async def show_services(message: Message):
    text = "🔧 Наши услуги:\n\n"
    for name, price in services.items():
        text += f"• {name} — {price}\n"
    await message.answer(text)

@dp.message(F.text == "📅 Записаться")
async def booking_start(message: Message):
    bookings[message.from_user.id] = {}
    await message.answer("Введите марку и модель автомобиля:")

@dp.message(F.text & ~F.text.startswith("/"))
async def booking_flow(message: Message):
    user_id = message.from_user.id

    if user_id not in bookings:
        return

    data = bookings[user_id]

    if "car" not in data:
        data["car"] = message.text
        await message.answer("Какую услугу хотите заказать?")
    elif "service" not in data:
        data["service"] = message.text
        await message.answer("На какую дату и время хотите записаться?")
    elif "datetime" not in data:
        data["datetime"] = message.text
        await message.answer("Оставьте номер телефона для связи:")
    else:
        data["phone"] = message.text
        await message.answer(
            "✅ Демо-заявка создана!\n\n"
            f"Автомобиль: {data['car']}\n"
            f"Услуга: {data['service']}\n"
            f"Время: {data['datetime']}\n"
            f"Телефон: {data['phone']}\n\n"
            "Это тестовая заявка, запись не подтверждена.",
            reply_markup=menu
        )
        bookings.pop(user_id)

@dp.message(F.text == "📋 Мои записи")
async def my_bookings(message: Message):
    await message.answer("📋 В демоверсии история записей пока не сохраняется.")

@dp.message(F.text == "📞 Контакты")
async def contacts(message: Message):
    await message.answer("📞 Контакты автосервиса:\nЗдесь будут указаны телефон и адрес.")

async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN в переменных окружения")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
