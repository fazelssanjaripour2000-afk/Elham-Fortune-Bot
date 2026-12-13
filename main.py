# -*- coding: utf-8 -*-
"""
ربات فالگیر سروش‌پلاس
این فایل به main_fortune.py وصل می‌شود.
توکن را فقط در GitHub Secrets با نام SPLUS_TOKEN قرار دهید.
"""

import os
import asyncio
import logging

from spluspy import Robot
from main_fortune import process_fortune, get_fortune_count

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
log = logging.getLogger("fortune-bot")

TOKEN = os.getenv("SPLUS_TOKEN", "").strip()

if not TOKEN:
    raise RuntimeError(
        "توکن پیدا نشد. در GitHub Secrets یک Secret با نام SPLUS_TOKEN بسازید."
    )

# توجه: این ربات از الگوی ساده‌ی spluspy استفاده می‌کند.
# اگر نسخه‌ی نصب‌شده API متفاوتی داشته باشد، متن خطا در Actions مشخص می‌کند.
bot = Robot(
    secret_token=TOKEN,
    parse_mode="html",
    db_path="fortune_bot.db",
    rate_limit=1,
)


async def on_message(message):
    """پیام‌های دریافتی را بررسی و در صورت درخواست فال پاسخ می‌دهد."""
    try:
        text = getattr(message, "text", None) or getattr(message, "body", None) or ""
        user = getattr(message, "author_id", None) or getattr(message, "user_id", None) or "anonymous"

        handled, reply = process_fortune(user, text)
        if not handled:
            normalized = str(text).strip().lower()
            if normalized in ("سلام", "salam", "hello", "شروع", "/start"):
                reply = (
                    "🔮 سلام به دنیای رازها خوش اومدی!\n\n"
                    "برای گرفتن فال، فقط بنویس «فال».\n"
                    "می‌تونی بنویسی: فال عشق، فال امروز، فال آینده یا فال."
                )
            else:
                return

        # سازگاری با شکل‌های رایج شیء پیام در نسخه‌های مختلف کتابخانه
        if hasattr(message, "reply"):
            result = message.reply(reply)
            if asyncio.iscoroutine(result):
                await result
        elif hasattr(message, "answer"):
            result = message.answer(reply)
            if asyncio.iscoroutine(result):
                await result
        else:
            log.warning("پیام دریافتی متد reply/answer ندارد: %s", type(message).__name__)

    except Exception:
        log.exception("خطا هنگام پردازش پیام")


def register_handlers():
    """ثبت handler با نام‌های متداول در spluspy؛ خطا را واضح گزارش می‌کند."""
    candidates = ("on_message", "message", "message_handler")
    for name in candidates:
        decorator = getattr(bot, name, None)
        if callable(decorator):
            try:
                decorator()(on_message)
                log.info("Message handler registered using bot.%s()", name)
                return
            except TypeError:
                try:
                    decorator(on_message)
                    log.info("Message handler registered using bot.%s", name)
                    return
                except Exception:
                    log.exception("ثبت handler با %s ناموفق بود", name)
    raise RuntimeError(
        "API ثبت پیام در نسخه نصب‌شده spluspy شناسایی نشد. "
        "لطفاً لاگ GitHub Actions را بفرست تا دقیقاً مطابق همان نسخه تنظیم کنم."
    )


def run_bot():
    register_handlers()
    log.info("ربات فالگیر آماده است؛ تعداد فال‌ها: %s", get_fortune_count())

    for method_name in ("run", "polling", "start"):
        method = getattr(bot, method_name, None)
        if callable(method):
            result = method()
            if asyncio.iscoroutine(result):
                asyncio.run(result)
            return

    raise RuntimeError(
        "متد اجرای ربات در نسخه نصب‌شده پیدا نشد. لاگ Actions را ارسال کنید."
    )


if __name__ == "__main__":
    run_bot()
