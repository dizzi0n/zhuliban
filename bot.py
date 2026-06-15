import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message

import os
from database import (
    init_db,
    register_user,
    add_amount,
    get_user_total,
    get_all_users
)

from database import (
    init_db,
    register_user,
    add_amount,
    get_user_total,
    get_all_users,
    update_username
)

bot = Bot(os.getenv("TOKEN"))
dp = Dispatcher()


@dp.message(Command("setname"))
async def set_name_handler(message: Message):
    args = message.text.split(maxsplit=1)

    if len(args) < 2:
        await message.answer(
            "Использование:\n"
            "/setname Иван Иванов"
        )
        return

    new_name = args[1].strip()

    if len(new_name) > 50:
        await message.answer(
            "Имя не должно превышать 50 символов."
        )
        return

    await update_username(
        message.from_user.id,
        new_name
    )

    await message.answer(
        f"✅ Ваше имя изменено на: {new_name}"
    )

@dp.message(Command("start"))
async def start_handler(message: Message):
    registered = await register_user(
        message.from_user.id,
        message.from_user.username or message.from_user.full_name
    )

    if registered:
        await message.answer(
    "✅ Вы успешно зарегистрированы.\n\n"
    "Команды:\n"
    "/add 100 - добавить сумму\n"
    "/mytotal - мои итоги\n"
    "/alltotals - все пользователи\n"
    "/setname Имя - изменить имя"
)
    else:
        await message.answer("Вы уже зарегистрированы.")


@dp.message(Command("add"))
async def add_handler(message: Message):
    args = message.text.split()

    if len(args) != 2:
        await message.answer("Пример: /add 100")
        return

    try:
        amount = float(args[1])
    except ValueError:
        await message.answer("Введите число.")
        return

    await add_amount(message.from_user.id, amount)

    total = await get_user_total(message.from_user.id)

    await message.answer(
        f"✅ Добавлено: {amount}\n"
        f"Текущий итог: {total}"
    )


@dp.message(Command("mytotal"))
async def my_total_handler(message: Message):
    total = await get_user_total(message.from_user.id)

    await message.answer(
        f"📊 Ваш общий итог: {total}"
    )


@dp.message(Command("alltotals"))
async def all_totals_handler(message: Message):
    users = await get_all_users()

    if not users:
        await message.answer("Нет данных.")
        return

    text = "📈 Общие итоги:\n\n"

    for i, (username, total) in enumerate(users, start=1):
        text += f"{i}. {username} — {total}\n"

    await message.answer(text)


async def main():
    await init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())