from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from app.config import Config

def main_keyboard(st) -> InlineKeyboardMarkup:
    """Главная клавиатура бота"""
    seg = Config.SEGMENTS.get(st.segment, Config.SEGMENTS["regular"])
    model_name = Config.MODELS.get(st.selected_model, {}).get("name", "🤖 Модель")
    
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"{seg['emoji']} {seg['name']} ▼", callback_data="show_segments")],
        [InlineKeyboardButton(f"🧠 {model_name} ▼", callback_data="show_models")],
        [InlineKeyboardButton(f"🏪 Маркет: {st.market} ▼", callback_data="show_markets")],
        [InlineKeyboardButton("📸 Изображение", callback_data="cmd_image")],
        [InlineKeyboardButton("✨ PRO стиль", callback_data="cmd_custom_image")],
        [InlineKeyboardButton("💬 Текст", callback_data="cmd_text")],
        [InlineKeyboardButton("⭐ Купить кредиты", callback_data="show_payment")],
        [InlineKeyboardButton("💰 Баланс", callback_data="show_balance")],
    ])

def settings_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура настроек"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👤 Сменить сегмент", callback_data="show_segments")],
        [InlineKeyboardButton("🧠 Сменить модель", callback_data="show_models")],
        [InlineKeyboardButton("🏪 Сменить маркет", callback_data="show_markets")],
        [InlineKeyboardButton("◀️ Назад", callback_data="back_to_main")],
    ])
