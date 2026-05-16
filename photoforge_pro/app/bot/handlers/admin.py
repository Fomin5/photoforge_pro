from telegram import Update
from telegram.ext import ContextTypes
from app.config import Config


async def cmd_admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Только для админа"""
    if update.effective_user.id != Config.ADMIN_ID:
        await update.message.reply_text("⛔ Доступ запрещён")
        return

    # Здесь будет статистика из БД
    await update.message.reply_text(
        "📊 *Admin Stats*\n\n"
        "👥 Users: ...\n"
        "💰 Revenue: ...\n"
        "⭐ Stars: ...",
        parse_mode="Markdown"
    )


async def cmd_admin_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Только для админа"""
    if update.effective_user.id != Config.ADMIN_ID:
        await update.message.reply_text("⛔ Доступ запрещён")
        return

    await update.message.reply_text("👥 Список пользователей: (здесь будет список)")