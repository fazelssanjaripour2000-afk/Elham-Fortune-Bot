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
