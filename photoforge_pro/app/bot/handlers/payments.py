from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import ContextTypes
from app.config import Config
from app.models.user import UserState

async def cmd_plans(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "💎 *Тарифы*\n\n"
    for key, plan in Config.SUBSCRIPTIONS.items():
        text += f"• *{plan['name']}* — {plan['stars']}⭐ → {plan['credits']} кредитов\n"
    text += "\n⭐ *Микро-платежи:*\n"
    for key, plan in Config.MICRO_PLANS.items():
        text += f"• {plan['stars']}⭐ → {plan['credits']} кредитов\n"
    
    keyboard = [[InlineKeyboardButton("⭐ Купить", callback_data="show_payment")]]
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def cmd_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    st = UserState(context.user_data)
    await update.message.reply_text(f"💰 *Баланс:* {st.credits} кредитов\n\n💡 /plans — пополнить", parse_mode="Markdown")

async def show_balance(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    st = UserState(context.user_data)
    await cmd_balance(update, context)

async def show_payment(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⭐ Микро-платежи", callback_data="show_micro")],
        [InlineKeyboardButton("💎 Подписки", callback_data="show_subscriptions")],
        [InlineKeyboardButton("◀️ Назад", callback_data="back_to_main")],
    ])
    text = "💎 *Способы пополнения*"
    if message:
        await message.edit_text(text, reply_markup=keyboard, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=keyboard, parse_mode="Markdown")

async def show_micro(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    buttons = [[InlineKeyboardButton(f"⭐ {plan['stars']}⭐ → {plan['credits']} кредитов", callback_data=f"buy_micro_{key}")] for key, plan in Config.MICRO_PLANS.items()]
    buttons.append([InlineKeyboardButton("◀️ Назад", callback_data="show_payment")])
    await message.edit_text("⭐ *Микро-платежи*", reply_markup=InlineKeyboardMarkup(buttons), parse_mode="Markdown")

async def show_subscriptions(update: Update, message=None):
    buttons = [[InlineKeyboardButton(f"{plan['name']} — {plan['stars']}⭐", callback_data=f"buy_sub_{key}")] for key, plan in Config.SUBSCRIPTIONS.items()]
    buttons.append([InlineKeyboardButton("◀️ Назад", callback_data="show_payment")])
    await message.edit_text("💎 *Подписки*", reply_markup=InlineKeyboardMarkup(buttons), parse_mode="Markdown")

async def send_invoice(update, context, title, desc, payload, stars):
    await context.bot.send_invoice(
        chat_id=update.effective_chat.id,
        title=title,
        description=desc,
        payload=payload,
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label="Оплата", amount=stars)],
        start_parameter=payload
    )

async def pre_checkout(update, context):
    await update.pre_checkout_query.answer(ok=True)

async def successful_payment(update, context):
    payment = update.message.successful_payment
    payload = payment.invoice_payload
    st = UserState(context.user_data)
    
    if payload.startswith("micro_"):
        plan_key = payload.replace("micro_", "")
        plan = Config.MICRO_PLANS.get(plan_key)
        if plan:
            st.add_credits(plan["credits"])
            await update.message.reply_text(f"✅ Пополнено! +{plan['credits']} кредитов\n💰 Баланс: {st.credits}")
    elif payload.startswith("sub_"):
        plan_key = payload.replace("sub_", "")
        plan = Config.SUBSCRIPTIONS.get(plan_key)
        if plan:
            st.activate_subscription(plan_key)
            await update.message.reply_text(f"🎉 Подписка {plan['name']} активирована!\n💰 Начислено: {plan['credits']} кредитов")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    
    if data == "show_payment":
        await show_payment(update, context, q.message)
    elif data == "show_micro":
        await show_micro(update, context, q.message)
    elif data == "show_subscriptions":
        await show_subscriptions(update, q.message)
    elif data.startswith("buy_micro_"):
        plan_key = data.replace("buy_micro_", "")
        plan = Config.MICRO_PLANS.get(plan_key)
        if plan:
            await send_invoice(update, context, f"PhotoForge — {plan['credits']} кредитов", f"{plan['credits']} кредитов", f"micro_{plan_key}", plan['stars'])
    elif data.startswith("buy_sub_"):
        plan_key = data.replace("buy_sub_", "")
        plan = Config.SUBSCRIPTIONS.get(plan_key)
        if plan:
            await send_invoice(update, context, f"PhotoForge — {plan['name']}", f"{plan['credits']} кредитов на {plan['days']} дней", f"sub_{plan_key}", plan['stars'])
    elif data == "back_to_main":
        from app.bot.handlers.start import cmd_start
        await cmd_start(q.message, context)
