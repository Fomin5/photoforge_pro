from telegram import Update
from telegram.ext import ContextTypes
from app.config import Config
from app.models.user import UserState
from app.ai.router import AIRouter

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    st = UserState(context.user_data)
    prompt = update.message.text.strip()
    if not prompt or prompt.startswith("/"):
        return
    
    model = st.selected_model
    cost = Config.MODELS.get(model, {}).get("cost", 1)
    
    if st.credits < cost:
        await update.message.reply_text(f"🛑 Нужно {cost} кредитов. /plans")
        return
    
    status = await update.message.reply_text(f"{Config.MODELS[model]['name']} думает...")
    try:
        response = await AIRouter.generate_text(model, prompt)
        if response and st.deduct_credits(cost):
            await update.message.reply_text(
                f"{Config.MODELS[model]['name']}:\n\n{response[:3000]}\n\n"
                f"💳 Списано: {cost}\n💰 Осталось: {st.credits}"
            )
        else:
            await update.message.reply_text("❌ Ошибка")
    except Exception as e:
        await update.message.reply_text(f"❌ {str(e)[:100]}")
    finally:
        await status.delete()

async def cmd_gpt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    st = UserState(context.user_data)
    prompt = " ".join(context.args) if context.args else None
    if not prompt:
        await update.message.reply_text("🤖 /gpt [вопрос]")
        return
    await handle_ai(update, context, "gpt4", "GPT-4", prompt)

async def cmd_claude(update: Update, context: ContextTypes.DEFAULT_TYPE):
    st = UserState(context.user_data)
    prompt = " ".join(context.args) if context.args else None
    if not prompt:
        await update.message.reply_text("🧠 /claude [вопрос]")
        return
    await handle_ai(update, context, "claude", "Claude", prompt)

async def cmd_gemini(update: Update, context: ContextTypes.DEFAULT_TYPE):
    st = UserState(context.user_data)
    prompt = " ".join(context.args) if context.args else None
    if not prompt:
        await update.message.reply_text("✨ /gemini [вопрос]")
        return
    await handle_ai(update, context, "gemini", "Gemini", prompt)

async def handle_ai(update, context, model, name, prompt):
    st = UserState(context.user_data)
    cost = Config.MODELS.get(model, {}).get("cost", 1)
    
    if st.credits < cost:
        await update.message.reply_text(f"🛑 Нужно {cost} кредитов")
        return
    
    status = await update.message.reply_text(f"{name} думает...")
    try:
        response = await AIRouter.generate_text(model, prompt)
        if response and st.deduct_credits(cost):
            await update.message.reply_text(
                f"{name}:\n\n{response[:3000]}\n\n"
                f"💳 Списано: {cost}\n💰 Осталось: {st.credits}"
            )
        else:
            await update.message.reply_text("❌ Ошибка")
    except Exception as e:
        await update.message.reply_text(f"❌ {str(e)[:100]}")
    finally:
        await status.delete()
