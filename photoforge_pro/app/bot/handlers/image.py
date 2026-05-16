import os
import zipfile
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from app.config import Config
from app.models.user import UserState


async def cmd_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обычная генерация изображения через Flux"""
    st = UserState(context.user_data)
    prompt = " ".join(context.args) if context.args else None

    if not prompt:
        await update.message.reply_text("📸 /image [описание]\nПример: /image белые кроссовки")
        return

    cost = Config.PRICES["image"]
    if st.credits < cost:
        await update.message.reply_text(f"🛑 Нужно {cost} кредитов. /plans")
        return

    status = await update.message.reply_text(f"🎨 Генерация: {prompt[:50]}...")

    from app.ai.image_generator import ImageGenerator
    generator = ImageGenerator()
    img = await generator.generate_flux(prompt, st.market)

    if img and st.deduct_credits(cost):
        await update.message.reply_photo(
            photo=img,
            caption=f"✅ Готово! Осталось: {st.credits} кредитов"
        )
    else:
        await update.message.reply_text("❌ Ошибка генерации")
    await status.delete()


async def cmd_custom_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Генерация через кастомную LoRA модель (PRO стиль)"""
    st = UserState(context.user_data)
    prompt = " ".join(context.args) if context.args else None

    if not Config.CUSTOM_MODEL_ID:
        await update.message.reply_text("❌ PRO стиль временно недоступен")
        return

    if not prompt:
        await update.message.reply_text("✨ /proimage [описание]")
        return

    cost = Config.PRICES["custom_image"]
    if st.credits < cost:
        await update.message.reply_text(f"🛑 Нужно {cost} кредитов. /plans")
        return

    status = await update.message.reply_text(f"🎨 Генерация в PRO стиле: {prompt[:50]}...")

    from app.ai.image_generator import ImageGenerator
    generator = ImageGenerator()
    img = await generator.generate_custom(prompt, st.market)

    if img and st.deduct_credits(cost):
        await update.message.reply_photo(
            photo=img,
            caption=f"✨ PRO стиль готов! Осталось: {st.credits} кредитов"
        )
    else:
        await update.message.reply_text("❌ Ошибка генерации")
    await status.delete()


async def cmd_upload_example(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Загрузка примера идеальной карточки для обучения модели"""
    st = UserState(context.user_data)

    # Проверяем, есть ли фото в ответе
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        await update.message.reply_text(
            "📸 *Как загрузить пример:*\n\n"
            "1. Отправьте фото идеальной карточки товара\n"
            "2. Напишите в ответ на это фото:\n"
            "   `/upload_example название товара`\n\n"
            "✨ *Бонус:* +5 кредитов за каждый пример\n"
            "🎯 *Цель:* Обучим ИИ вашему стилю!",
            parse_mode="Markdown"
        )
        return

    # Получаем фото
    photo = update.message.reply_to_message.photo[-1]
    file = await photo.get_file()
    image_data = await file.download_as_bytearray()

    # Получаем название товара
    product_name = " ".join(context.args) if context.args else "product"

    # Сохраняем в папку пользователя
    folder = f"training_data/{update.effective_user.id}"
    os.makedirs(folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = product_name.replace(' ', '_').replace('/', '_')[:50]
    filename = f"{folder}/{timestamp}_{safe_name}.jpg"

    with open(filename, 'wb') as f:
        f.write(image_data)

    # Начисляем бонус
    bonus = 5
    st.add_credits(bonus)

    # Считаем сколько всего примеров
    total_examples = len([f for f in os.listdir(folder) if f.endswith('.jpg')])

    await update.message.reply_text(
        f"✅ *Пример сохранён!*\n\n"
        f"📸 Товар: {product_name}\n"
        f"🎁 Бонус: +{bonus} кредитов\n"
        f"💰 Баланс: {st.credits} кредитов\n"
        f"📊 Всего примеров в базе: {total_examples}\n\n"
        f"💡 Когда наберётся 20+ примеров, модель станет умнее!",
        parse_mode="Markdown"
    )

    # Если набралось достаточно примеров, уведомляем админа
    if total_examples >= 10 and Config.ADMIN_ID:
        await context.bot.send_message(
            Config.ADMIN_ID,
            f"📊 *Доступно для обучения!*\n\n"
            f"Пользователь @{update.effective_user.username} загрузил {total_examples} примеров.\n"
            f"Запустить обучение: /train_model",
            parse_mode="Markdown"
        )


async def cmd_train_model(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Запуск дообучения модели (только для админа)"""
    if update.effective_user.id != Config.ADMIN_ID:
        await update.message.reply_text("⛔ Доступ запрещён")
        return

    status = await update.message.reply_text("🔄 Собираю примеры для обучения...")

    # Собираем все примеры
    training_dir = "training_data"
    if not os.path.exists(training_dir):
        await status.edit_text("❌ Нет данных для обучения")
        return

    all_images = []
    for root, dirs, files in os.walk(training_dir):
        for file in files:
            if file.endswith('.jpg') or file.endswith('.png'):
                all_images.append(os.path.join(root, file))

    if len(all_images) < 5:
        await status.edit_text(f"⚠️ Недостаточно данных. Нужно минимум 5, есть {len(all_images)}")
        return

    await status.edit_text(f"📦 Найдено {len(all_images)} примеров. Упаковываю...")

    # Создаём ZIP-архив
    zip_path = "training_data_export.zip"
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        for img in all_images:
            zipf.write(img, os.path.basename(img))

    await status.edit_text("🚀 Запускаю обучение модели на Replicate...")

    try:
        import replicate
        replicate.Client(api_token=Config.REPLICATE_TOKEN)

        # Запускаем обучение
        training = replicate.trainings.create(
            version="ostris/flux-dev-lora-trainer:4f2b6c8d8e3c8f3e9c8d8e3c8f3e9c8d",
            input={
                "input_images": open(zip_path, "rb"),
                "trigger_word": Config.CUSTOM_TRIGGER_WORD,
                "steps": 1000,
                "autocaption": True,
                "resolution": 1024
            },
            destination=Config.CUSTOM_MODEL_ID
        )

        await status.edit_text(
            f"✅ *Обучение запущено!*\n\n"
            f"🆔 ID: `{training.id}`\n"
            f"📊 Примеров: {len(all_images)}\n"
            f"⏱️ Ожидайте 20-40 минут\n\n"
            f"📨 Результат придёт сюда, когда модель будет готова.",
            parse_mode="Markdown"
        )

        # Сохраняем ID тренировки
        with open("last_training.txt", "w") as f:
            f.write(training.id)

    except ImportError:
        await status.edit_text("❌ Библиотека replicate не установлена. Выполните: pip install replicate")
    except Exception as e:
        await status.edit_text(f"❌ Ошибка: {str(e)[:200]}")