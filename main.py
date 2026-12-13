# -*- coding: utf-8 -*-
"""ربات فالگیر سروش‌پلاس؛ متصل به بانک main_fortune.py"""

import os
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
        "Secret با نام SPLUS_TOKEN پیدا نشد؛ تنظیمات GitHub Secrets را بررسی کنید."
    )

# در spluspy 2.2.12 توکن باید آرگومان اول Robot باشد.
bot = Robot(TOKEN)


@bot.on_message()
async def handle_message(client, event):
    try:
        message_obj = getattr(event, "message", None)
        text = getattr(message_obj, "message", "") or ""
        text = str(text).strip()

        sender_id = (
            getattr(event, "sender_id", None)
            or getattr(message_obj, "sender_id", None)
            or "anonymous"
        )

        handled, reply = process_fortune(sender_id, text)

        if not handled:
            if text.lower() in ("سلام", "شروع", "/start", "salam", "hello"):
                reply = (
                    "🔮 به دنیای فال‌های الهام خوش اومدی!\n\n"
                    "برای گرفتن فال، فقط بنویس «فال».\n"
                    "مثلاً: فال عشق، فال امروز، فال کار یا فال آینده."
                )
            else:
                return

        await event.reply(reply)

    except Exception:
        log.exception("خطا هنگام پاسخ به پیام")


if __name__ == "__main__":
    log.info("ربات فالگیر آماده اجراست؛ تعداد خروجی‌های بانک: %s", get_fortune_count())
    bot.run()
