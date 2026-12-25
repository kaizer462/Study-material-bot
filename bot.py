import json
import os
import threading
from flask import Flask
import telebot
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

BOT_TOKEN = os.environ["9047421666:AAHn5Pe3AVX0KrFfhN3iFrxUDkRz_URtnlk"]
CHANNEL_ID = os.environ["-1003918025806"]   # e.g. @my_study_channel or -100...
CHANNEL_URL = os.environ["https://t.me/+XT--lsdx27wwZmY9"]      # e.g. https://t.me/my_study_channel
VIDEOS = json.loads(os.environ.get("VIDEOS_JSON", "{}"))

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

def joined_channel(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ("creator", "administrator", "member")
    except Exception:
        return False

@bot.message_handler(commands=["start"])
def start(message):
    parts = message.text.split(maxsplit=1)
    code = parts[1].strip() if len(parts) > 1 else ""

    if code not in VIDEOS:
        bot.reply_to(message, "Video link not found.")
        return

    if not joined_channel(message.from_user.id):
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("Join Channel", url=https://t.me/+PYI88QmmL9xlYTc1))
        kb.add(
            InlineKeyboardButton(
                "I Joined - Send Video",
                url=f"https://t.me/Study_material9093762bot?start={code}",
            )
        )
        bot.send_message(message.chat.id, "Please join the channel first.", reply_markup=kb)
        return

    storage_chat_id, msg_id = VIDEOS[code]
    bot.copy_message(message.chat.id, storage_chat_id, msg_id)

@app.get("/health")
def health():
    return "ok", 200

def poll():
    bot.infinity_polling(skip_pending=True)

if __name__ == "__main__":
    threading.Thread(target=poll, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
