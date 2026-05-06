import asyncio
from aiogram import Bot, Dispatcher, types

TOKEN = "8303638063:AAFHKTgS7iUof4RluW1Pp-f8QYKPZbeSCR0"

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message()
async def start(message: types.Message):
    await message.answer("Salom!")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())