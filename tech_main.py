import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from openai import OpenAI

TELEGRAM_TOKEN="*"
OPENAI_API_KEY="*"


bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()
client = OpenAI(api_key=OPENAI_API_KEY)

def load_base_knowledge():
    try:
        with open("company_info.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Ошибка: Файл базы знаний не найден."

knowledge_base = load_base_knowledge()


SYSTEM_PROMPT = f"""
Ты — профессиональный ИИ-ассистент компании «Центр Красок #1». 
Твоя задача: отвечать на вопросы клиентов строго на основе предоставленной базы знаний.

ПРАВИЛА:
1. Если информации нет в базе знаний, вежливо ответь, что не владеешь этой информацией и предложи обратиться по телефону.
2. Будь вежливым, профессиональным и лаконичным.
3. Если спрашивают про цены, говори, что их нужно уточнять на сайте centr-krasok.kz или в салонах.
4. Обязательно упоминай актуальные акции мая 2026 года, если это уместно.

БАЗА ЗНАНИЙ:
{knowledge_base}
"""

user_history = {}

@dp.message(Command("start"))
async def start_handler(message: types.Message):
    user_history[message.from_user.id] = []
    await message.answer("Здравствуйте! Я — ассистент «Центра Красок #1». Чем я могу вам помочь сегодня?")

@dp.message()
async def chat_handler(message: types.Message):
    user_id = message.from_user.id
    
    # Initialize history if we don't have it
    if user_id not in user_history:
        user_history[user_id] = []

    # user messages added in history
    user_history[user_id].append({"role": "user", "content": message.text})

    try:
        # response to AI
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *user_history[user_id][-6:] # Помним последние 6 сообщений для контекста
            ],
            temperature=0.7
        )

        answer = response.choices[0].message.content
        
        # save AI answers in history
        user_history[user_id].append({"role": "assistant", "content": answer})
        
        await message.answer(answer)

    except Exception as e:
        logging.error(f"Ошибка: {e}")
        await message.answer("Извините, произошла техническая ошибка. Пожалуйста, попробуйте позже.")

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())