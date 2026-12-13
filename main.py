# -*- coding: utf-8 -*-
"""
ربات فالگیر مرحله‌ای سروش‌پلاس
مسیر: 24 کارت -> 12 رنگ -> مکث 10 ثانیه‌ای -> 6 قلب -> یک فال تصادفی
نیازمند: spluspy==2.2.12 و فایل main_fortune.py در کنار این فایل
"""

import os
import re
import asyncio
import logging

from spluspy import Robot
from main_fortune import get_fortune, get_fortune_count

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
log = logging.getLogger("elham-fortune")

TOKEN = os.getenv("SPLUS_TOKEN", "").strip()
if not TOKEN:
    raise RuntimeError("GitHub Secret با نام SPLUS_TOKEN تنظیم نشده است.")

# API نسخه 2.2.12: توکن به‌صورت آرگومان اول Robot داده می‌شود.
bot = Robot(TOKEN)

# وضعیت هر کاربر جداگانه نگهداری می‌شود.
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


def normalize_digits(value):
    """تبدیل ارقام فارسی و عربی به انگلیسی."""
    table = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
    return str(value).translate(table)


def extract_number(value):
    match = re.search(r"\d+", normalize_digits(value))
    return int(match.group()) if match else None


def numbered_list(items):
    return "\n".join(f"{i}. {name}" for i, name in enumerate(items, 1))


def is_fortune_request(text):
    value = str(text or "").strip().lower()
    return value in ("فال", "شروع فال", "🔮 فال", "/fortune", "fortune")


async def reply(event, text):
    await event.reply(text)


@bot.on_message()
async def handle_message(client, event):
    try:
        message = getattr(event, "message", None)
        text = getattr(message, "message", "") or getattr(event, "text", "") or ""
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

        # شروع یک دور تازه؛ حتی اگر قبلاً در حال انتخاب بوده باشد.
        if is_fortune_request(text):
            user_sessions[user_id] = {"step": "card"}
            await reply(
                event,
                "🔮✨ به تالار رازهای الهام خوش اومدی!\n\n"
                "اولین انتخاب: یکی از ۲۴ کارت اسرارآمیز رو با حس خودت انتخاب کن.\n\n"
                + numbered_list(CARDS)
                + "\n\nفقط شماره‌ی کارت رو بفرست."
            )
            return

        session = user_sessions.get(user_id)
        if not session:
            if text.lower() in ("سلام", "شروع", "/start", "salam", "hello"):
                await reply(
                    event,
                    "🌙 سلام به دنیای فال‌های الهام خوش اومدی!\n\n"
                    "هر وقت آماده بودی فقط بنویس «فال» تا آیین انتخاب کارت، رنگ و قلب شروع بشه. 🔮"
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
                "بذار این چند لحظه، فرصتی برای تمرکز و حال خوبت باشه..."
            )
            await asyncio.sleep(10)

            # اگر کاربر در این فاصله دور تازه‌ای را شروع کرده باشد، این پیام را نفرست.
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
            await reply(event, "⏳ هنوز چند لحظه برای تمرکزت وقت داریم؛ بعد از پیام قلب‌ها، شماره‌ی قلبت رو انتخاب کن. 💗")
            return

        if step == "heart":
            if number is None or not 1 <= number <= len(HEARTS):
                await reply(event, "💗 لطفاً فقط یک شماره از ۱ تا ۶ برای انتخاب قلب بفرست.")
                return

            session["heart_number"] = number
            session["heart"] = HEARTS[number - 1]

            # پاک‌کردن مرحله قبل تا درخواست بعدی، فال تازه‌ای شروع کند.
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
                "🌙 هر وقت خواستی یک تجربه‌ی تازه داشته باشی، دوباره بنویس «فال»."
            )
            await reply(event, result)
            return

    except Exception:
        log.exception("خطا در پردازش پیام فالگیر")


if __name__ == "__main__":
    log.info("ربات فالگیر آماده است؛ تعداد فال‌های بانک: %s", get_fortune_count())
    bot.run()
