import asyncio
import os
import subprocess
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import FSInputFile
from dotenv import load_dotenv
from database import get_user_vpn, get_user_config_path
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📱 My VPN"), KeyboardButton(text="📄 Get Config")],
        [KeyboardButton(text="➕ Create VPN"), KeyboardButton(text="❌ Delete VPN")]
    ],
    resize_keyboard=True
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Welcome to .vpn bot", reply_markup=main_keyboard)

@dp.message(Command("myvpn"))
async def myvpn(message: types.Message):
    telegram_id = message.from_user.id

    data = get_user_vpn(telegram_id)

    if data:
        vpn_ip, psk = data
        await message.answer(f"Your VPN data:\nIP: {vpn_ip}\nPSK: {psk}")
    else:
        await message.answer("You don't have a VPN yet. Use /create")

@dp.message(Command("config"))
async def config(message: types.Message):
    telegram_id = message.from_user.id

    data = get_user_config_path(telegram_id)

    if data:
        config_path = data[0]

        if os.path.exists(config_path):
            config_file = FSInputFile(config_path)
            await message.answer_document(config_file, caption="Here is your VPN config file.")
        else:
            await message.answer("Config file not found on server.")
    else:
        await message.answer("You don't have a VPN yet. Use /create")

@dp.message(lambda message: message.text == "📱 My VPN")
async def myvpn_button(message: types.Message):
    telegram_id = message.from_user.id
    data = get_user_vpn(telegram_id)

    if data:
        vpn_ip, psk = data
        await message.answer(f"Your VPN data:\nIP: {vpn_ip}\nPSK: {psk}")
    else:
        await message.answer("You don't have a VPN yet. Use /create")


@dp.message(lambda message: message.text == "📄 Get Config")
async def config_button(message: types.Message):
    telegram_id = message.from_user.id
    data = get_user_config_path(telegram_id)

    if data:
        config_path = data[0]
        if os.path.exists(config_path):
            config_file = FSInputFile(config_path)
            await message.answer_document(config_file, caption="Here is your VPN config file.")
        else:
            await message.answer("Config file not found.")
    else:
        await message.answer("You don't have a VPN yet.")

@dp.message(lambda message: message.text == "➕ Create VPN")
async def create_vpn(message: types.Message):
    telegram_id = message.from_user.id
    username = message.from_user.username or f"user_{telegram_id}"

    # Проверяем — есть ли уже VPN
    existing = get_user_vpn(telegram_id)
    if existing:
        await message.answer("You already have a VPN.")
        return

    try:
        # Создаём пользователя
        subprocess.run(
            ["python3", "/root/vpn_bot/create_vpn_user.py", username, str(telegram_id)],
            check=True
        )

        # Пересобираем конфиг
        subprocess.run(
            ["python3", "/root/vpn_bot/rebuild_wg_config.py"],
            check=True
        )

        # Берём config path из БД
        data = get_user_config_path(telegram_id)

        if data:
            config_path = data[0]

            if os.path.exists(config_path):
                config_file = FSInputFile(config_path)
                await message.answer_document(config_file, caption="Your VPN is ready 🚀")
            else:
                await message.answer("VPN created, but config file missing.")
        else:
            await message.answer("VPN created, but not found in DB.")

    except Exception as e:
        await message.answer(f"Error creating VPN: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())