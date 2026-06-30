import asyncio
import logging
import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from config import BOT_TOKEN, ADMIN_ID, TARGET_URL

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

last_site_status = "Ещё не проверялся"

@dp.message(Command("start", "status"))
async def cmd_status(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer(
            f"🤖 **Статус чекера:** Работает стабильно 24/7\n"
            f"🎯 **Цель:** {TARGET_URL}\n"
            f"📊 **Последняя проверка:** {last_site_status}"
        )

async def check_site_loop():
    global last_site_status
    logging.info(f"Начинаю фоновый мониторинг сайта: {TARGET_URL}")
    
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                async with session.get(TARGET_URL, timeout=10) as response:
                    if response.status != 200:
                        last_site_status = f"❌ Ошибка (Код: {response.status})"
                        error_msg = f"⚠️ Внимание! Сайт {TARGET_URL} вернул статус: {response.status}"
                        logging.warning(error_msg)
                        await bot.send_message(chat_id=ADMIN_ID, text=error_msg)
                    else:
                        last_site_status = "✅ Доступен (Код: 200)"
                        logging.info(f"Сайт {TARGET_URL} доступен. Статус: 200")
                        
            except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                last_site_status = "🚨 НЕ ДОСТУПЕН (Ошибка подключения)"
                fail_msg = f"🚨 Сайт {TARGET_URL} НЕ ДОСТУПЕН!\nПодробности: {e}"
                logging.error(fail_msg)
                try:
                    await bot.send_message(chat_id=ADMIN_ID, text=fail_msg)
                except Exception as send_error:
                    logging.error(f"Не удалось отправить сообщение: {send_error}")
            
            await asyncio.sleep(60)

async def main():
    logging.info("Запуск приложения...")
    
    try:
        await bot.send_message(chat_id=ADMIN_ID, text="🚀 Бот-чекер успешно запущен на сервере и начал мониторинг сайта!")
    except Exception as e:
        logging.error(f"Не удалось отправить приветственное сообщение: {e}")

    asyncio.create_task(check_site_loop())
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен.")