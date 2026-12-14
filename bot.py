import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv
import requests

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "admin-key-123")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN .env faylda topilmadi")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    text = (
        "Assalomu Aleykum bu crud api yaratadigan bot.\n\n"
        "Buyruqlar:\n"
        "/students - talabalar ro'yxatini ko'rish\n"
        "/add Ism Familiya email Guruh [Tug'ilgan_sana]\n"
        "Masalan:\n"
        "/add Ali Valiyev ali@example.com CS-101 2004-05-12"
    )
    await message.answer(text)


@dp.message(Command("students"))
async def cmd_students(message: types.Message):
    try:
        response = requests.get(f"{API_URL}/students", timeout=10)
    except requests.RequestException:
        await message.answer("API serverga ulanib bo'lmadi. FastAPI ishlab turganini tekshiring.")
        return

    if response.status_code != 200:
        await message.answer(f"Xatolik: {response.status_code}")
        return

    students = response.json()
    if not students:
        await message.answer("Hozircha talabalar yo'q.")
        return

    lines = ["Talabalar ro'yxati:\n"]
    for s in students:
        lines.append(
            f" Talaba | Gruppasi | Email \n  {s['id']}. {s['first_name']} {s['last_name']} | {s['group_name']} | {s['email']}"
        )

    await message.answer("\n".join(lines))


@dp.message(Command("add"))
async def cmd_add(message: types.Message):
    parts = message.text.split()
    # /add Ism Familiya email Guruh [birth_date]
    if len(parts) not in (5, 6):
        await message.answer(
            "Format noto'g'ri!\n"
            "Namuna: /add Ali Valiyev ali@example.com CS-101 2004-05-12"
        )
        return

    _, first_name, last_name, email, group_name, *rest = parts
    birth_date = rest[0] if rest and rest[0] != "-" else None

    payload = {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "group_name": group_name,
        "birth_date": birth_date,
    }
    headers = {"x-api-key": ADMIN_API_KEY}

    try:
        response = requests.post(f"{API_URL}/students", json=payload, headers=headers, timeout=10)
    except requests.RequestException:
        await message.answer("API serverga ulanib bo'lmadi. FastAPI ishlab turganini tekshiring.")
        return

    if response.status_code == 201:
        data = response.json()
        await message.answer(
            f"Talaba qo'shildi!\n"
            f"ID: {data['id']}\n"
            f"Ism: {data['first_name']} {data['last_name']}\n"
            f"Guruh: {data['group_name']}"
        )
    else:
        await message.answer(f"Xatolik ({response.status_code}): {response.text}")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())