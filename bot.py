
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN) if TOKEN else None
dp = Dispatcher()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔧 Услуги"), KeyboardButton(text="📅 Записаться")],
        [KeyboardButton(text="📋 Мои записи"), KeyboardButton(text="📞 Контакты")],
        [KeyboardButton(text="❌ Отмена")]
    ],
    resize_keyboard=True
)

services = {
    "Замена масла": "от 1 500 ₽",
    "Диагностика": "от 1 000 ₽",
    "Замена тормозных колодок": "от 2 000 ₽",
    "Комплексное ТО": "от 3 500 ₽"
}

steps = {}
bookings = {}

@dp.message(Command("start"))
async def start(message: Message):
    steps.pop(message.from_user.id, None)
    await message.answer(
        "🚘 Добро пожаловать в AutoBook!\n\n"
        "Демонстрационная версия онлайн-записи.",
        reply_markup=menu
    )

@dp.message(F.text == "🔧 Услуги")
async def show_services(message: Message):
    text = "🔧 Услуги автосервиса:\n\n"
    for name, price in services.items():
        text += f"• {name} — {price}\n"
    await message.answer(text)

@dp.message(F.text == "📅 Записаться")
async def booking_start(message: Message):
    steps[message.from_user.id] = {"step": "car"}
    await message.answer("🚗 Напишите марку и модель автомобиля:")

@dp.message(F.text == "📋 Мои записи")
async def my_bookings(message: Message):
    records = bookings.get(message.from_user.id, [])

    if not records:
        await message.answer("У вас пока нет тестовых записей.")
        return

    for record in records:
        await message.answer(
            "📋 Ваша заявка:\n\n"
            f"Автомобиль: {record['car']}\n"
            f"Услуга: {record['service']}\n"
            f"Дата: {record['date']}\n"
            f"Телефон: {record['phone']}\n"
            "Статус: ожидает подтверждения (демо)"
        )

@dp.message(F.text == "📞 Контакты")
async def contacts(message: Message):
    await message.answer(
        "📞 Контакты автосервиса\n\n"
        "Телефон: будет добавлен\n"
        "Адрес: будет добавлен\n\n"
        "Это демонстрационные данные."
    )

@dp.message(F.text == "❌ Отмена")
async def cancel(message: Message):
    steps.pop(message.from_user.id, None)
    await message.answer("Заполнение заявки отменено.", reply_markup=menu)

@dp.message(F.text)
async def booking_flow(message: Message):
    user_id = message.from_user.id
    data = steps.get(user_id)

    if not data:
        return

    step = data["step"]

    if step == "car":
        data["car"] = message.text
        data["step"] = "service"
        await message.answer(
            "🔧 Какую услугу хотите заказать?\n\n"
            + "\n".join(f"• {name}" for name in services)
        )

    elif step == "service":
        if message.text not in services:
            await message.answer(
                "Выберите услугу из списка выше."
            )
            return

        data["service"] = message.text
        data["step"] = "date"
        await message.answer("📅 Напишите желаемую дату и время:")

    elif step == "date":
        data["date"] = message.text
        data["step"] = "phone"
        await message.answer("📱 Напишите номер телефона для связи:")

    elif step == "phone":
        data["phone"] = message.text

        bookings.setdefault(user_id, []).append(data.copy())
        steps.pop(user_id, None)

        await message.answer(
            "✅ Демо-заявка создана!\n\n"
            f"🚗 Автомобиль: {data['car']}\n"
            f"🔧 Услуга: {data['service']}\n"
            f"📅 Дата: {data['date']}\n"
            f"📱 Телефон: {data['phone']}\n\n"
            "⚠️ Это тестовая заявка. Реальная запись "
            "не создана и не подтверждена.",
            reply_markup=menu
        )

async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
