import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_data = {}


def services_keyboard():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text="Мужская стрижка — 1200 ₽", callback_data="service_haircut")
    keyboard.button(text="Fade — 1500 ₽", callback_data="service_fade")
    keyboard.button(text="Борода — 900 ₽", callback_data="service_beard")
    keyboard.button(text="Стрижка + борода — 1900 ₽", callback_data="service_combo")

    keyboard.adjust(1)
    return keyboard.as_markup()


def start_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="Записаться", callback_data="book")
    keyboard.button(text="Услуги", callback_data="services")
    keyboard.adjust(1)
    return keyboard.as_markup()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "BLACKLINE BARBERSHOP\n\n"
        "Привет. Я бот для записи в барбершоп.\n"
        "Здесь можно выбрать услугу и оставить заявку.",
        reply_markup=start_keyboard()
    )


@dp.callback_query(F.data == "services")
async def show_services(callback: CallbackQuery):
    await callback.message.answer(
        "Наши услуги:\n\n"
        "• Мужская стрижка — от 1200 ₽\n"
        "• Fade — от 1500 ₽\n"
        "• Борода — от 900 ₽\n"
        "• Стрижка + борода — от 1900 ₽"
    )
    await callback.answer()


@dp.callback_query(F.data == "book")
async def book(callback: CallbackQuery):
    await callback.message.answer(
        "Выбери услугу:",
        reply_markup=services_keyboard()
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("service_"))
async def choose_service(callback: CallbackQuery):
    services = {
        "service_haircut": "Мужская стрижка — 1200 ₽",
        "service_fade": "Fade — 1500 ₽",
        "service_beard": "Борода — 900 ₽",
        "service_combo": "Стрижка + борода — 1900 ₽",
    }

    user_data[callback.from_user.id] = {
        "service": services[callback.data],
        "step": "waiting_time"
    }

    await callback.message.answer(
        f"Вы выбрали: {services[callback.data]}\n\n"
        "Напишите удобную дату и время.\n"
        "Например: завтра в 16:00"
    )
    await callback.answer()


@dp.message()
async def collect_data(message: Message):
    user_id = message.from_user.id

    if user_id not in user_data:
        await message.answer("Нажмите /start чтобы начать запись.")
        return

    step = user_data[user_id].get("step")

    if step == "waiting_time":
        user_data[user_id]["time"] = message.text
        user_data[user_id]["step"] = "waiting_name"

        await message.answer("Отлично. Теперь напишите ваше имя.")
        return

    if step == "waiting_name":
        user_data[user_id]["name"] = message.text
        user_data[user_id]["step"] = "waiting_phone"

        await message.answer("Теперь отправьте номер телефона для связи.")
        return

    if step == "waiting_phone":
        user_data[user_id]["phone"] = message.text

        data = user_data[user_id]

        admin_text = (
            "Новая заявка в BLACKLINE BARBERSHOP\n\n"
            f"Услуга: {data['service']}\n"
            f"Время: {data['time']}\n"
            f"Имя: {data['name']}\n"
            f"Телефон: {data['phone']}\n"
            f"Telegram: @{message.from_user.username}"
        )

        await bot.send_message(ADMIN_ID, admin_text)

        await message.answer(
            "Заявка отправлена.\n"
            "Администратор скоро свяжется с вами."
        )

        user_data.pop(user_id, None)
        return


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())