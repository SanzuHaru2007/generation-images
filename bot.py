import telebot
import time
import os
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from logic import generate_image
from config import key
bot = telebot.TeleBot(key)
users = {}
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(message.chat.id, "Привет! Я бот, который может генерировать изображения на основе текста. Просто выбери стиль, размер, а потом отправь мне описание того, что ты хочешь увидеть, и я постараюсь создать изображение для тебя!")

    users[message.from_user.id] = {"step": "style"}
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(text='Anime', callback_data='style_аниме'),
        InlineKeyboardButton(text='Realistic', callback_data='style_реализм'),
        InlineKeyboardButton(text='Cartoon', callback_data='style_арт')
    )
    bot.send_message(message.chat.id, "Шаг 1/3: Выбери стиль:", reply_markup=kb)

@bot.message_handler(commands=['help'])
def send_help(message):
    bot.send_message(message.chat.id, "Вот все существующие команды на данный момент:\n\n/start - Начало работы с ботом\n/help - Получить справку по командам\n/styles - Список доступных стилей генерации изображений.")

@bot.message_handler(commands=['styles'])
def send_styles(message):
    users[message.from_user.id] = {"step": "style"}
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(text='Anime', callback_data='style_аниме'),
        InlineKeyboardButton(text='Realistic', callback_data='style_реализм'),
        InlineKeyboardButton(text='Cartoon', callback_data='style_арт')
    )
    bot.send_message(message.chat.id, "Выбери стиль:", reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith('style_'))
def choose_style(call):
    style = call.data.replace('style_', '')
    users[call.from_user.id] = {"style": style, "step": "size"}
    bot.answer_callback_query(call.id)
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(
        InlineKeyboardButton(text='Квадрат: 1024x1024', callback_data='size_1024_1024'),
        InlineKeyboardButton(text='Вертикальная: 768x1024', callback_data='size_768_1024'),
        InlineKeyboardButton(text='Широкая: 1024x768', callback_data='size_1024_768')
    )
    bot.send_message(call.message.chat.id, f"Стиль {style} выбран. Выбери размер:", reply_markup=kb)

@bot.callback_query_handler(func=lambda call: call.data.startswith('size_'))
def choose_size(call):
    _, w, h = call.data.split('_')
    users[call.from_user.id]["width"] = int(w)
    users[call.from_user.id]["height"] = int(h)
    users[call.from_user.id]["step"] = "prompt"
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "напиши, что сгенерировать:")

@bot.message_handler(func=lambda message: True)
def handle_prompt(message):
    user = users.get(message.from_user.id)
    if not user or user.get("step") != "prompt":
        bot.reply_to(message, "Сначала нажми /start")
        return
    prompt = message.text
    bot.send_chat_action(message.chat.id, 'typing')
    wait_msg = bot.reply_to(message, "Генерирую, подождити чутьчуть...")
    time.sleep(1)
    result = generate_image(prompt, style=user["style"], width=user["width"], height=user["height"])
    if result:
        with open(result, "rb") as photo:
            bot.send_photo(message.chat.id, photo)
        bot.delete_message(message.chat.id, wait_msg.message_id)
        os.remove(result)
        bot.send_message(message.chat.id, "Гатова")
    else:
        bot.delete_message(message.chat.id, wait_msg.message_id)
        bot.reply_to(message, "ашибка лол, попробуй еще раз")

bot.infinity_polling()
