import os
import re
import threading
from flask import Flask
import telebot
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHANNEL_ID = os.environ["CHANNEL_CHAT_ID"]
CHANNEL_URL = os.environ["CHANNEL_URL"]
OWNER_ID = int(os.environ.get("OWNER_ID", "8896890301"))

BOT_USERNAME = "Study_material9093762bot"
ADMIN_DENIED_MSG = "admin ban ne ki aukat hai!?"

# Extra admins kept in memory (also seeded from EXTRA_ADMINS env var)
extra_admins = set()
for raw in os.environ.get("EXTRA_ADMINS", "").split(","):
    raw = raw.strip()
    if raw.isdigit():
        extra_admins.add(int(raw))

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)


def is_owner(user_id: int) -> bool:
    return user_id == OWNER_ID


def is_admin(user_id: int) -> bool:
    return user_id == OWNER_ID or user_id in extra_admins


def joined_channel(user_id: int) -> bool:
    try:
        member = bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ("creator", "administrator", "member")
    except Exception:
        return False


def parse_video_link(text: str):
    # Matches https://t.me/c/<internal_id>/<msg_id>
    m_priv = re.search(r"https?://t\.me/c/(\d+)/(\d+)", text)
    if m_priv:
        chat_id = int(f"-100{m_priv.group(1)}")
        msg_id = int(m_priv.group(2))
        code = f"p{m_priv.group(1)}_{msg_id}"
        return chat_id, msg_id, code

    # Matches https://t.me/<username>/<msg_id>
    m_pub = re.search(r"https?://t\.me/([A-Za-z0-9_]+)/(\d+)", text)
    if m_pub and m_pub.group(1) != "c":
        username = m_pub.group(1)
        msg_id = int(m_pub.group(2))
        code = f"u{username}_{msg_id}"
        return f"@{username}", msg_id, code

    return None


def decode_code(code: str):
    m_priv = re.fullmatch(r"p(\d+)_(\d+)", code)
    if m_priv:
        return int(f"-100{m_priv.group(1)}"), int(m_priv.group(2))

    m_pub = re.fullmatch(r"u([A-Za-z0-9_]+)_(\d+)", code)
    if m_pub:
        return f"@{m_pub.group(1)}", int(m_pub.group(2))

    return None


@bot.message_handler(commands=["addvdo"])
def add_video(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, ADMIN SE APNI MAA XUDWA AUR ADMIN KA ACCESS LELE)
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "Usage: /addvdo https://t.me/c/1234567890/15")
        return

    parsed = parse_video_link(parts[1].strip())
    if not parsed:
        bot.reply_to(message, "VDO NHI MILEGA M44DARCH8D HILA HILA KE LAKDI BAN GYA HAI")
        return

    chat_id, msg_id, code = parsed
    try:
        copied = bot.copy_message(message.chat.id, chat_id, msg_id)
        bot.delete_message(message.chat.id, copied.message_id)
    except Exception:
        bot.reply_to(
            message,
            "Bot cannot access that message. Make sure the bot is Admin in that channel.",
        )
        return

    share_link = f"https://t.me/{BOT_USERNAME}?start={code}"
    bot.reply_to(message, f"Added! Share this link:\n{share_link}")


@bot.message_handler(commands=["addadmin"])
def add_admin(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, ADMIN_DENIED_MSG)
        return

    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "Usage: /addadmin <user_id>")
        return

    target_id = int(parts[1])
    if target_id == OWNER_ID:
        bot.reply_to(message, "YOU ARE THE BOSS")
        return

    extra_admins.add(target_id)
    bot.reply_to(message, f"Added admin: {target_id}")


@bot.message_handler(commands=["removeadmin"])
def remove_admin(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, ADMIN KO BAAP BOL)
        return

    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "Usage: /removeadmin <user_id>")
        return

    target_id = int(parts[1])
    if target_id == OWNER_ID:
        bot.reply_to(message, "BAAP KO KICK KAREGA?")
        return

    extra_admins.discard(target_id)
    bot.reply_to(message, f"Removed admin: {target_id}")


@bot.message_handler(commands=["admins"])
def list_admins(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, ADMIN SE APNI MAA CHUDWA)
        return

    extras = ", ".join(str(i) for i in sorted(extra_admins)) or "None"
    bot.reply_to(message, f"Owner: {OWNER_ID}\nExtra admins: {extras}")


@bot.message_handler(commands=["start"])
def start(message):
    parts = message.text.split(maxsplit=1)
    code = parts[1].strip() if len(parts) > 1 else ""

    decoded = decode_code(code)
    if not decoded:
        bot.reply_to(message, "PADHAI BHI KRLE")
        return

    if not joined_channel(message.from_user.id):
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("Join Channel", url=CHANNEL_URL))
        kb.add(
            InlineKeyboardButton(
                "I Joined - Send Video",
                url=f"https://t.me/{BOT_USERNAME}?start={code}",
            )
        )
        bot.send_message(message.chat.id, "Please join the channel first.", reply_markup=kb)
        return

    chat_id, msg_id = decoded
    try:
        bot.copy_message(message.chat.id, chat_id, msg_id)
    except Exception:
        bot.reply_to(message, "vdo nhi bhejunga m44darch8d")


@app.get("/health")
def health():
    return "ok", 200


def poll():
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    threading.Thread(target=poll, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
