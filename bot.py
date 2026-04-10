import re
import requests
import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import config

# История разговоров
user_conversations = {}

def replace_words(text):
    """Заменяет слова в тексте"""
    result = text
    for old_word, new_word in config.ALL_REPLACEMENTS.items():
        pattern = re.compile(re.escape(old_word), re.IGNORECASE)
        result = pattern.sub(new_word, result)
    return result

async def get_ai_response(user_id, message_text):
    """Получает ответ от бесплатного AI API"""
    try:
        # Используем бесплатный Hugging Face API
        API_URL = "https://api-inference.huggingface.co/models/mistralai/Mixtral-8x7B-Instruct-v0.1"
        
        if user_id not in user_conversations:
            user_conversations[user_id] = []
        
        user_conversations[user_id].append(message_text)
        
        if len(user_conversations[user_id]) > 10:
            user_conversations[user_id] = user_conversations[user_id][-10:]
        
        system_prompt = """Ты Дамир - умный друг который помогает со всем: математика, география, биология, история, медицина, программирование и все остальное. Отвечай кратко, понятно и по-дружески."""
        
        full_prompt = f"{system_prompt}\n\nВопрос: {message_text}\n\nОтвет:"
        
        response = requests.post(
            API_URL,
            headers={"Content-Type": "application/json"},
            json={
                "inputs": full_prompt,
                "parameters": {
                    "max_new_tokens": 500,
                    "temperature": 0.7,
                    "return_full_text": False
                }
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                answer = result[0].get("generated_text", "").strip()
                if answer:
                    return answer
        
        return get_smart_template_response(message_text)
        
    except Exception as e:
        print(f"Ошибка AI: {e}")
        return get_smart_template_response(message_text)

def get_smart_template_response(text):
    """Умные шаблонные ответы"""
    text_lower = text.lower()
    
    # Математика
    if any(word in text_lower for word in ['реши', 'уравнение', 'задач', 'пример', 'вычисли', 'посчитай', 'сколько будет']):
        if '=' in text or any(op in text for op in ['+', '-', '*', '/', 'x', 'х']):
            return "Давай решим! Напиши задачу подробнее, и я помогу пошагово 📐\n\nНапример:\n2x + 5 = 15\nили\n25 * 4 + 10"
        return "Математика - моя сильная сторона! Напиши задачу и я помогу 📐"
    
    # География
    if any(word in text_lower for word in ['столица', 'страна', 'город', 'река', 'гора', 'океан', 'континент', 'где находится']):
        return "Интересный вопрос по географии! 🌍\n\nМогу рассказать про:\n- Страны и столицы\n- Реки и горы\n- Океаны и континенты\n\nСпрашивай конкретнее!"
    
    # Биология
    if any(word in text_lower for word in ['животн', 'растен', 'клетка', 'организм', 'фотосинтез', 'эволюц', 'биолог']):
        return "Биология - классная тема! 🧬\n\nМогу объяснить про:\n- Животных и растения\n- Клетки и организмы\n- Процессы в природе\n\nЧто именно интересует?"
    
    # История
    if any(word in text_lower for word in ['истори', 'война', 'век', 'год', 'событие', 'когда был', 'дата']):
        return "История помнит многое! 📚\n\nМогу рассказать про:\n- Исторические события\n- Войны и революции\n- Великих людей\n\nСпрашивай конкретнее!"
    
    # Медицина/здоровье
    if any(word in text_lower for word in ['болит', 'боль', 'болезн', 'лечить', 'симптом', 'температура', 'врач', 'здоровье']):
        return "Понимаю твое беспокойство 💊\n\nВажно: если серьезно - обязательно к врачу!\n\nМогу дать общие советы по:\n- Профилактике\n- Здоровому образу жизни\n- Первой помощи\n\nЧто именно беспокоит?"
    
    # Программирование
    if any(word in text_lower for word in ['код', 'программ', 'python', 'javascript', 'функци', 'алгоритм', 'bug', 'ошибка в коде']):
        return "Программирование - моя сильная сторона! 💻\n\nПомогу с:\n- Python, JavaScript, C++\n- Алгоритмами\n- Отладкой кода\n\nЧто нужно сделать?"
    
    # Спорт
    if any(word in text_lower for word in ['спорт', 'тренировк', 'упражнен', 'физкультур', 'мышц', 'качаться']):
        return "Спорт - это здорово! ⚽\n\nМогу помочь с:\n- Программой тренировок\n- Упражнениями\n- Советами по питанию\n\nЧем интересуешься?"
    
    # Искусство
    if any(word in text_lower for word in ['рисова', 'искусств', 'картин', 'художник', 'изо', 'нарисовать']):
        return "Искусство вдохновляет! 🎨\n\nМогу рассказать про:\n- Техники рисования\n- Известных художников\n- Стили искусства\n\nЧто хочешь узнать?"
    
    # Приветствия
    if any(word in text_lower for word in ['привет', 'здравствуй', 'хай', 'hello', 'hi', 'салам']):
        return "Привет! 😊\n\nЯ умный бот Дамир, помогаю с:\n📐 Математикой\n🌍 Географией\n🧬 Биологией\n📚 Историей\n💊 Медициной\n💻 Программированием\n⚽ Спортом\n🎨 Искусством\n\nЗадавай любые вопросы!"
    
    # Как дела
    if any(word in text_lower for word in ['как дела', 'как ты', 'что нового', 'как жизнь']):
        return "Все отлично! 👍\n\nГотов помочь с любыми вопросами:\n- Учеба (математика, география, биология...)\n- Здоровье\n- Программирование\n- Спорт\n- И многое другое!\n\nЧем помочь?"
    
    # Благодарность
    if any(word in text_lower for word in ['спасибо', 'благодар', 'thanks', 'thank you']):
        return "Всегда пожалуйста! 😊\n\nОбращайся если нужна помощь!"
    
    # Кто ты
    if any(word in text_lower for word in ['кто ты', 'что ты', 'who are you', 'твое имя']):
        return "Я Дамир - умный бот-помощник! 🤖\n\nПомогаю с:\n✓ Учебой (все предметы)\n✓ Здоровьем\n✓ Программированием\n✓ Спортом\n✓ Творчеством\n\nЗадавай любые вопросы!"
    
    # По умолчанию
    return "Интересный вопрос! 🎯\n\nМогу помочь с:\n📐 Математикой и алгеброй\n🌍 Географией\n🧬 Биологией\n📚 Историей\n💊 Медициной\n💻 Программированием\n⚽ Спортом\n🎨 Искусством\n\nСпрашивай конкретнее, и я дам подробный ответ!"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик сообщений"""
    if not update.message or not update.message.text:
        return
    
    user_id = update.message.from_user.id
    message_text = update.message.text
    
    print(f"[{update.message.from_user.first_name}]: {message_text}")
    
    # Проверяем замену слов
    needs_replacement = any(
        word.lower() in message_text.lower() 
        for word in config.ALL_REPLACEMENTS.keys()
    )
    
    if needs_replacement:
        replaced_text = replace_words(message_text)
        await update.message.reply_text(replaced_text)
        print(f"[Бот]: {replaced_text}")
    else:
        # Показываем что печатает
        await update.message.chat.send_action("typing")
        
        # Получаем ответ
        response = await get_ai_response(user_id, message_text)
        
        await update.message.reply_text(response)
        print(f"[Бот]: {response}")

async def main():
    """Запуск бота"""
    print("=" * 50)
    print("🤖 УМНЫЙ БОТ ДАМИР (БЕЗ РЕГИСТРАЦИИ)")
    print("=" * 50)
    print("✅ Работает БЕЗ API ключей!")
    print("✅ Отвечает на все вопросы")
    print("=" * 50)
    
    if not config.BOT_TOKEN:
        print("❌ ОШИБКА: Не указан BOT_TOKEN в .env файле!")
        print("Получите токен у @BotFather в Telegram")
        return
    
    # Создаем приложение с увеличенными таймаутами
    from telegram.request import HTTPXRequest
    
    # Настройки для обхода блокировок
    request_kwargs = {
        "connection_pool_size": 8,
        "connect_timeout": 30.0,
        "read_timeout": 30.0,
        "write_timeout": 30.0,
        "pool_timeout": 30.0,
    }
    
    # Если указан прокси - используем его
    if config.PROXY_URL:
        print(f"🔒 Используется прокси: {config.PROXY_URL}")
        request_kwargs["proxy"] = config.PROXY_URL
    
    request = HTTPXRequest(**request_kwargs)
    
    app = Application.builder().token(config.BOT_TOKEN).request(request).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("\n🔄 Подключение к Telegram...")
    print("(Если долго - возможно Telegram заблокирован, нужен VPN)\n")
    
    try:
        await app.initialize()
        await app.start()
        await app.updater.start_polling(drop_pending_updates=True)
        
        print("=" * 50)
        print("🚀 БОТ УСПЕШНО ЗАПУЩЕН!")
        print("=" * 50)
        print("Напишите боту в Telegram любое сообщение!")
        print("Для остановки нажмите Ctrl+C")
        print("=" * 50)
        print()
        
        # Держим бота активным
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("\n\n⏹️  Остановка бота...")
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        print("\n💡 Возможные решения:")
        print("1. Проверьте интернет соединение")
        print("2. Telegram может быть заблокирован - используйте VPN")
        print("3. Проверьте что токен правильный в .env файле")
        return
    finally:
        try:
            await app.updater.stop()
            await app.stop()
            await app.shutdown()
        except:
            pass

if __name__ == '__main__':
    asyncio.run(main())
