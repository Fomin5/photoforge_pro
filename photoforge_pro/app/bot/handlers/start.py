from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from app.config import Config

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    name = update.effective_user.first_name
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📸 Изображение", callback_data="cmd_image")],
        [InlineKeyboardButton("✨ PRO стиль", callback_data="cmd_custom_image")],
        [InlineKeyboardButton("⭐ Купить кредиты", callback_data="show_payment")],
        [InlineKeyboardButton("💰 Баланс", callback_data="show_balance")],
    ])
    
    await update.message.reply_text(
        f"👋 Привет, {name}!\n\n"
        f"🤖 *PhotoForge Pro — AI Хаб*\n\n"
        f"🎁 Бесплатно: {Config.FREE_CREDITS} кредитов\n\n"
        f"📸 /image — обычное изображение\n"
        f"✨ /proimage — PRO стиль\n"
        f"💬 текст — ChatGPT\n\n"
        f"💎 Купить кредиты — в меню",
        parse_mode="Markdown",
        reply_markup=keyboard
    )
