import telebot
import requests
import time
import os
from datetime import datetime
from flask import Flask
from threading import Thread

# === НАСТРОЙКИ ===
API_TOKEN = '8130332958:AAEk8GZ3nuwuD79LrpZ4-GsBUQTflussYtw'  # ЗАМЕНИ!
USER_ID = '3759181248'  # Roblox ID

bot = telebot.TeleBot(API_TOKEN)
app = Flask('')

# === ФУНКЦИЯ ПРОВЕРКИ ===
def get_last_online(user_id):
    try:
        response = requests.post(
            "https://presence.roblox.com/v1/presence/users",
            json={"userIds": [user_id]},
            timeout=10
        )
        data = response.json()
        
        if "userPresences" in data and len(data["userPresences"]) > 0:
            user_data = data["userPresences"][0]
            
            # Если онлайн сейчас
            if user_data.get("userPresenceType") == 2:
                return "🟢 СЕЙЧАС ОНЛАЙН!"
            
            # Время последнего онлайна
            last_online_str = user_data.get("lastOnline")
            if last_online_str:
                last_time = datetime.fromisoformat(last_online_str.replace('Z', '+00:00'))
                now = datetime.utcnow()
                diff = now - last_time
                
                seconds = diff.total_seconds()
                minutes = int(seconds / 60)
                hours = int(minutes / 60)
                days = int(hours / 24)
                
                if minutes < 1:
                    return "только что был(а) в сети"
                elif minutes < 60:
                    return f"{minutes} минут назад"
                elif hours < 24:
                    return f"{hours} часов назад"
                else:
                    return f"{days} дней назад"
        
        return "никогда не был(а) в сети"
        
    except Exception as e:
        return f"ошибка проверки"

# === КОМАНДЫ БОТА ===
@bot.message_handler(commands=['start'])
def start(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn = telebot.types.KeyboardButton('👀 Узнать когда был(а) в сети')
    markup.add(btn)
    bot.send_message(
        message.chat.id,
        f"📊 Отслеживаю Roblox пользователя [ID: {USER_ID}]\nНажми кнопку ниже 👇",
        reply_markup=markup
    )

@bot.message_handler(func=lambda m: m.text == '👀 Узнать когда был(а) в сети')
def check_status(message):
    bot.send_chat_action(message.chat.id, 'typing')
    time.sleep(0.5)
    status = get_last_online(USER_ID)
    bot.reply_to(
        message,
        f"👤 Пользователь [ID: {USER_ID}]\n⏰ Был(а) в сети: {status}"
    )

@bot.message_handler(func=lambda m: True)
def all_messages(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn = telebot.types.KeyboardButton('👀 Узнать когда был(а) в сети')
    markup.add(btn)
    bot.reply_to(message, "Нажми кнопку 👇", reply_markup=markup)

# === ВЕБ-СЕРВЕР ДЛЯ 24/7 ===
@app.route('/')
def home():
    return "Бот работает!"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

def run_bot():
    print("🤖 Бот запущен...")
    bot.polling(none_stop=True)

# === ЗАПУСК ===
if __name__ == '__main__':
    # Запускаем Flask в отдельном потоке
    flask_thread = Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    # Запускаем бота
    run_bot()
