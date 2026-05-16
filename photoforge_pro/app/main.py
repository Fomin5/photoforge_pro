#!/usr/bin/env python3
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from telegram.ext import (
    Application, CommandHandler, MessageHandler, PreCheckoutQueryHandler,
    filters, CallbackQueryHandler, PicklePersistence
)

from app.config import Config
from app.bot.handlers.start import cmd_start
from app.bot.handlers.image import (
    cmd_image, cmd_custom_image,
    cmd_upload_example, cmd_train_model
)
from app.bot.handlers.text import handle_text, cmd_gpt, cmd_claude, cmd_gemini
from app.bot.handlers.payments import (
    cmd_plans, cmd_balance, show_balance, show_payment,
    button_handler, pre_checkout, successful_payment
)

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def post_init(application: Application):
    """Выполняется после инициализации бота"""
    logger.info("🚀 PhotoForge Pro запущен!")
    logger.info(f"👤 Админ: {Config.ADMIN_ID}")
    logger.info(f"📸 Кастомная модель: {Config.CUSTOM_MODEL_ID or 'не настроена'}")
    logger.info(f"🎯 Триггер: {Config.CUSTOM_TRIGGER_WORD}")


def main():
    persistence = PicklePersistence(filepath=Config.PICKLE_FILE)
    app = Application.builder() \
        .token(Config.BOT_TOKEN) \
        .persistence(persistence) \
        .post_init(post_init) \
        .build()

    # ========== ОСНОВНЫЕ КОМАНДЫ ==========
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("image", cmd_image))
    app.add_handler(CommandHandler("proimage", cmd_custom_image))

    # ========== ТЕКСТОВЫЕ МОДЕЛИ ==========
    app.add_handler(CommandHandler("gpt", cmd_gpt))
    app.add_handler(CommandHandler("claude", cmd_claude))
    app.add_handler(CommandHandler("gemini", cmd_gemini))

    # ========== ПЛАТЕЖИ И БАЛАНС ==========
    app.add_handler(CommandHandler("plans", cmd_plans))
    app.add_handler(CommandHandler("balance", cmd_balance))

    # ========== ОБУЧЕНИЕ МОДЕЛИ (НОВЫЕ КОМАНДЫ) ==========
    app.add_handler(CommandHandler("upload_example", cmd_upload_example))
    app.add_handler(CommandHandler("train_model", cmd_train_model))

    # ========== CALLBACK ОБРАБОТЧИКИ ==========
    app.add_handler(CallbackQueryHandler(button_handler))

    # ========== ПЛАТЕЖИ ==========
    app.add_handler(PreCheckoutQueryHandler(pre_checkout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))

    # ========== ТЕКСТОВЫЕ СООБЩЕНИЯ ==========
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("🤖 Бот инициализирован, запускаем polling...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        sys.exit(1)