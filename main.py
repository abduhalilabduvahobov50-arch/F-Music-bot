import asyncio
import os

import yt_dlp

from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.types import FSInputFile
from aiogram.client.session.aiohttp import AiohttpSession

from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

dp = Dispatcher()


async def start(message: types.Message):
    await message.answer(
        "Assalomu alaykum! 👋\n\n"
        "F Music Bot ga xush kelibsiz! 🎵\n\n"
        "Instagram Reels havolasini yuboring."
    )


async def help_command(message: types.Message):
    await message.answer(
        "F Music Bot dan foydalanish:\n\n"
        "1. Instagram Reels havolasini yuboring.\n"
        "2. Bot videoni yuklab beradi."
    )


def download_video(url):
    os.makedirs("downloads", exist_ok=True)

    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": "downloads/%(id)s.%(ext)s",
        "noplaylist": True,
        "quiet": True
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)


async def handle_message(message: types.Message):
    url = message.text

    if not url or "instagram.com/" not in url:
        await message.answer(
            "Iltimos, Instagram Reels havolasini yuboring! ⚠️"
        )
        return

    await message.answer("Video yuklanmoqda... ⏳")

    try:
        file_path = await asyncio.to_thread(download_video, url)

        if os.path.getsize(file_path) > 50 * 1024 * 1024:
            await message.answer(
                "Video 50 MB dan katta. Telegram orqali yubora olmayman."
            )
            os.remove(file_path)
            return

        video = FSInputFile(file_path)

        await message.answer_video(
            video,
            caption="F Music Bot 🎵"
        )

        os.remove(file_path)

    except Exception as e:
        print("XATOLIK:", repr(e))

        await message.answer(
            "Videoni yuklab bo'lmadi. "
            "Havolani tekshiring yoki keyinroq urinib ko'ring. ⚠️"
        )


async def main():
    if not TOKEN:
        raise ValueError(
            "BOT_TOKEN topilmadi! .env faylini tekshiring."
        )

    session = AiohttpSession(timeout=180)
    bot = Bot(token=TOKEN, session=session)

    dp.message.register(start, CommandStart())
    dp.message.register(help_command, Command("help"))
    dp.message.register(handle_message)

    print("F Music Bot ishga tushdi!")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
