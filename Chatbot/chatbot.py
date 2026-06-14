import json
import os
import asyncio
import requests

from aiogram import Bot, Dispatcher
from aiogram.types import Message
from aiogram.filters import CommandStart
from dotenv import load_dotenv

# 🔥 завантаження .env
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN не знайдено")
if not OPENROUTER_API_KEY:
    raise ValueError("❌ OPENROUTER_API_KEY не знайдено")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# 📚 база знань
with open("knowledge.json", "r", encoding="utf-8") as f:
    knowledge = json.load(f)

# 🧠 памʼять
user_memory = {}

# 🧠 SYSTEM PROMPT
SYSTEM_PROMPT = f"""
Ти менеджер IT-школи для дітей.

Пиши як жива людина:
- коротко
- дружньо
- без офіційності
- іноді легкий гумор 🙂

Твоя задача:
1. Дізнатись вік дитини
2. Порекомендувати курс
3. Запропонувати пробне заняття

ІНФОРМАЦІЯ:
{knowledge}

ВАЖЛИВО:
- не вигадуй нічого
- не кажи що ти AI
- завжди веди діалог (став питання)
"""

# 🤖 функція ШІ
def ai_reply(user_id, user_message):
    url = "https://openrouter.ai/api/v1/chat/completions"

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if user_id in user_memory:
        messages += user_memory[user_id]

    messages.append({"role": "user", "content": user_message})

    response = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "IT School Bot"
        },
        json={
            "model": "openai/gpt-4o-mini",
            "messages": messages
        }
    )

    result = response.json()

    if "choices" not in result:
        return "⚠️ Щось пішло не так, спробуйте ще раз"

    reply = result["choices"][0]["message"]["content"]

    # 💾 зберігаємо памʼять
    history = user_memory.get(user_id, [])
    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": reply})

    user_memory[user_id] = history[-10:]

    return reply


# 🚀 старт
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привіт 🙂 Я менеджер IT-школи.\nСкільки років дитині?"
    )


# 💬 чат
@dp.message()
async def chat(message: Message):
    user_id = str(message.from_user.id)
    text = message.text

    reply = ai_reply(user_id, text)

    await message.answer(reply)


# ▶️ запуск
if __name__ == "__main__":
    print("🚀 Бот запущений...")
    asyncio.run(dp.start_polling(bot))
