from os import getenv
from aiogram import Bot, Dispatcher
import asyncio
from dotenv import load_dotenv
from handlers.routes import router

load_dotenv()

TOKEN = getenv("BOT_TOKEN")


dp = Dispatcher()

dp.include_router(router)




async def main():
    bot = Bot(token=TOKEN)
    
    print("Bot is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

