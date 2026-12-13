# -*- coding: utf-8 -*-
"""
ربات فالگیر مرحله‌ای سروش‌پلاس
مسیر: منوی دائمی -> 24 کارت -> 12 رنگ -> مکث 10 ثانیه‌ای -> 6 قلب -> فال تصادفی
نیازمند: spluspy==2.2.12 و فایل main_fortune.py در کنار این فایل
"""

import os
import re
import asyncio
import logging

from spluspy import Robot, ReplyKeyboardBuilder
from main_fortune import get_fortune, get_fortune_count

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
log = logging.getLogger("elham-fortune")

TOKEN = os.getenv("SPLUS_TOKEN", "").strip()
if not TOKEN:
    raise RuntimeError("GitHub Secret با نام SPLUS_TOKEN تنظیم نشده است.")

bot = Robot(TOKEN)

# منوی دائمی صفحه‌کلید کاربر
MAIN_MENU = ReplyKeyboardBuilder(
    resize_keyboard=True,
    is_persistent=True
)
for button_text in (
    "🔮 شروع فال",
    "💗 فال جدید",
    "🌙 راهنمای ربات",
    "✨ درباره الهام",
):
    MAIN_MENU.add_button(button_text)
MAIN_MENU.adjust(2)

def menu_markup():
    return MAIN_MENU.as_markup()

user_sessions = {}

CARDS = [
    "ماه‌نشان", "آینه‌ی راز", "شاه‌کلید", "ققنوس سپید",
    "باغ پنهان", "ستاره‌ی قطبی", "ساعت شنی", "پرنده‌ی زرین",
    "دروازه‌ی مه", "چراغ دریا", "تاج یاقوت", "ماه‌گرفتگی",
    "چشمه‌ی بلور", "اسب بالدار", "کتاب سرنوشت", "گل نیلوفر",
    "کشتی رویا", "خورشید خاموش", "ققنوس آبی", "پل رنگین",
    "گنجینه‌ی شب", "فرشته‌ی سپیده", "کلید نقره‌ای", "درخت آرزو"
]

COLORS = [
    "یاقوتی ❤️", "لاجوردی 💙", "زمردی 💚", "یاسی 💜",
    "طلایی 💛", "صورتی 🌸", "فیروزه‌ای 🩵", "نقره‌ای 🩶",
    "کهربایی 🧡", "ارغوانی 🪻", "سپید 🤍", "مشکیِ ستاره‌ای 🖤"
]

HEARTS = [
    "قلبِ سپیده 🌅", "قلبِ ماه 🌙", "قلبِ آتش 🔥",
    "قلبِ اقیانوس 🌊", "قلبِ شکوفه 🌷", "قلبِ ستاره ✨"
]

MENU_STARTS = ("🔮 شروع فال", "💗 فال جدید")

def normalize_digits(value):
    table = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789"
    )
    return str(value).translate(table)

def extract_number(value):
    match = re.search(r"\d+", normalize_digits(value))
    return int(match.group()) if match else None

def numbered_list(items):
    return "\n".join(f"{i}. {name}" for i, name in enumerate(items, 1))

def is_fortune_request(text):
    value = str(text or "").strip().lower()
    return value in (
        "فال", "شروع فال", "🔮 فال", "/fortune", "fortune",
        "🔮 شروع فال", "💗 فال جدید"
    )

async def reply(event, text):
    await event.reply(text)

async def reply_with_menu(client, event, text):
    """ارسال پیام همراه با صفحه‌کلید دائمی."""
    chat = getattr(event, "chat", None)
    chat_id = getattr(chat, "id", None)
    if chat_id is None:
        # مسیر جایگزین برای eventهایی که شناسه چت را مستقیم ندارند
        await event.reply(text)
        return
    await client.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=menu_markup()
    )

@bot.on_message()
async def handle_message(client, event):
    try:
        message = getattr(event, "message", None)
        text = (
            getattr(message, "message", "")
            or getattr(event, "text", "")
            or ""
        )
        text = str(text).strip()
        if not text:
            return

        user_id = (
            getattr(event, "sender_id", None)
            or getattr(event, "user_id", None)
            or getattr(message, "sender_id", None)
            or getattr(message, "author_id", None)
            or "unknown-user"
        )
        user_id = str(user_id)

        if is_fortune_request(text):
            user_sessions[user_id] = {"step": "card"}
            await reply_with_menu(
                client,
                event,
                "🔮✨ به تالار رازهای الهام خوش اومدی!\n\n"
                "اولین انتخاب: یکی از ۲۴ کارت اسرارآمیز رو با حس خودت انتخاب کن.\n\n"
                + numbered_list(CARDS)
                + "\n\nفقط شماره‌ی کارت رو بفرست."
            )
            return

        if text in ("🌙 راهنمای ربات", "راهنما"):
            user_sessions.pop(user_id, None)
            await reply_with_menu(
                client,
                event,
                "🌙 راهنمای تالار رازها\n\n"
                "۱) از منوی پایین «شروع فال» رو بزن.\n"
                "۲) شماره یکی از ۲۴ کارت رو انتخاب کن.\n"
                "۳) شماره یکی از ۱۲ رنگ رو بفرست.\n"
                "۴) ده ثانیه به خواسته‌ات فکر کن.\n"
                "۵) یکی از ۶ قلب رو انتخاب کن تا فالت نمایش داده بشه.\n\n"
                "برای تجربه‌ی تازه، هر بار «فال جدید» رو بزن. 💗"
            )
            return

        if text in ("✨ درباره الهام", "درباره الهام"):
            user_sessions.pop(user_id, None)
            await reply_with_menu(
                client,
                event,
                "💗 من دستیار الهامم؛ راهنمای کوچولوی تالار رازها!\n\n"
                "اینجا می‌تونی کارت‌ها، رنگ‌ها و قلب‌ها رو انتخاب کنی "
                "و در پایان یک متن فال تصادفی و سرگرم‌کننده دریافت کنی. 🔮"
            )
            return

        session = user_sessions.get(user_id)
        if not session:
            if text.lower() in ("سلام", "شروع", "/start", "salam", "hello"):
                await reply_with_menu(
                    client,
                    event,
                    "🌙 سلام! به دنیای فال‌های الهام خوش اومدی. 💗\n\n"
                    "از صفحه‌کلید پایین «🔮 شروع فال» رو انتخاب کن "
                    "تا آیین کارت، رنگ و قلب آغاز بشه."
                )
            return

        number = extract_number(text)
        step = session.get("step")

        if step == "card":
            if number is None or not 1 <= number <= len(CARDS):
                await reply(event, "🌟 لطفاً فقط یک شماره از ۱ تا ۲۴ برای انتخاب کارت بفرست.")
                return
            session["card_number"] = number
            session["card"] = CARDS[number - 1]
            session["step"] = "color"
            await reply(
                event,
                f"🃏 کارت «{session['card']}» انتخاب شد.\n\n"
                "حالا از میان ۱۲ رنگ رازآلود، رنگی رو انتخاب کن که بیشتر به دلت می‌شینه:\n\n"
                + numbered_list(COLORS)
                + "\n\nفقط شماره‌ی رنگ رو بفرست."
            )
            return

        if step == "color":
            if number is None or not 1 <= number <= len(COLORS):
                await reply(event, "🎨 لطفاً فقط یک شماره از ۱ تا ۱۲ برای انتخاب رنگ بفرست.")
                return
            session["color_number"] = number
            session["color"] = COLORS[number - 1]
            session["step"] = "heart_wait"
            await reply(
                event,
                f"🎨 رنگ «{session['color']}» انتخاب شد.\n\n"
                "حالا ۱۰ ثانیه به خواسته‌ای که در دلت داری فکر کن...\n"
                "نفس عمیقی بکش و ذهنت رو از شلوغی‌ها دور کن. ✨\n"
                "این چند لحظه رو به تمرکز و حال خوبت اختصاص بده..."
            )
            await asyncio.sleep(10)

            current = user_sessions.get(user_id)
            if current is not session or current.get("step") != "heart_wait":
                return

            session["step"] = "heart"
            await reply(
                event,
                "💗 حالا با حس قلبت یکی از شش قلب رو انتخاب کن:\n\n"
                + numbered_list(HEARTS)
                + "\n\nفقط شماره‌ی قلب رو بفرست."
            )
            return

        if step == "heart_wait":
            await reply(event, "⏳ هنوز زمان تمرکز تموم نشده؛ به‌زودی قلب‌ها نمایش داده می‌شن. 💗")
            return

        if step == "heart":
            if number is None or not 1 <= number <= len(HEARTS):
                await reply(event, "💗 لطفاً فقط یک شماره از ۱ تا ۶ برای انتخاب قلب بفرست.")
                return

            session["heart_number"] = number
            session["heart"] = HEARTS[number - 1]
            user_sessions.pop(user_id, None)

            fortune = get_fortune(user_id)
            result = (
                "✨🔮 فال تو آماده‌ست 🔮✨\n\n"
                f"🃏 کارت انتخابی: {session['card']}\n"
                f"🎨 رنگ انتخابی: {session['color']}\n"
                f"💗 قلب انتخابی: {session['heart']}\n\n"
                "━━━━━━━━━━━━━━\n\n"
                f"{fortune}\n\n"
                "━━━━━━━━━━━━━━\n"
                "🌙 برای یک تجربه‌ی تازه، از منوی پایین «فال جدید» رو بزن."
            )
            await reply_with_menu(client, event, result)
            return

    except Exception:
        log.exception("خطا در پردازش پیام فالگیر")

if __name__ == "__main__":
    log.info(
        "ربات فالگیر آماده است؛ تعداد فال‌های بانک: %s",
        get_fortune_count()
    )
    bot.run()
