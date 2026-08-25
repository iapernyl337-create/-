import asyncio
import os
from threading import Thread
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask

# ==================== НАСТРОЙКИ ====================
TOKEN = "8803685447:AAECs7Ke3TVpuWNh3BzZQCARVfNUMme0hvI"
CHANNEL_USERNAME = "@Rhubreal"
KEY_TO_GIVE = "RHUB-BYPASS-2026-KEY-XYZ"
# ===================================================

bot = Bot(token=TOKEN)
dp = Dispatcher()

app = Flask('')

@app.route('/')
def home():
    return "Bot is active!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

async def check_subscription(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        if member.status in ["member", "creator", "administrator"]:
            return True
    except Exception:
        pass
    return False

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    user_id = message.from_user.id
    is_subbed = await check_subscription(user_id)
    
    if is_subbed:
        await message.answer(
            f"🎉 Спасибо за подписку!\n\nВот твой ключ доступа:\n`{KEY_TO_GIVE}`",
            parse_mode="Markdown"
        )
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME.replace('@', '')}")],
            [InlineKeyboardButton(text="✅ Я подписался(-ась)", callback_data="check_sub")]
        ])
        await message.answer(
            "🔒 **Доступ заблокирован!**\n\nЧтобы получить ключ, подпишись на наш Telegram-канал, а затем нажми кнопку ниже:",
            reply_markup=keyboard,
            parse_mode="Markdown"
        )

@dp.callback_query(F.data == "check_sub")
async def process_check_sub(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    is_subbed = await check_subscription(user_id)
    
    if is_subbed:
        await callback.message.edit_text(
            f"🎉 Отлично, подписка подтверждена!\n\nВот твой ключ доступа:\n`{KEY_TO_GIVE}`",
            parse_mode="Markdown"
        )
    else:
        await callback.answer("❌ Ты еще не подписался на канал!", show_alert=True)

async def main():
    keep_alive()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())