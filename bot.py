import asyncio, os
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

bot = Bot(os.environ["BOT_TOKEN"])
dp = Dispatcher()

@dp.message(CommandStart())
async def start(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
        text="🎰 Открыть апгрейд", web_app=WebAppInfo(url=os.environ["WEBAPP_URL"]))]])
    await m.answer("Прокачай подарок на рулетке. Монеты игровые.", reply_markup=kb)

asyncio.run(dp.start_polling(bot))
