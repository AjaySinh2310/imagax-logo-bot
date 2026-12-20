"""IMAGAX Logo Bot (webhook mode for Render).

Telegram bot for ordering IMAGAX logos.
Plans (number of logos: price in INR): 1: 50, 2: 80, 3: 150.

Configuration is read from environment variables only:
  BOT_TOKEN  - Telegram bot token from BotFather (required)
  UPI_ID     - UPI ID for payments (placeholder if not set)
  ADMIN_ID   - Optional Telegram user/chat ID of the admin
  PORT       - Port to listen on (provided by Render)

Webhook URL: https://imagax-logo-bot.onrender.com/<BOT_TOKEN>
The token is read from the environment; never hard-code it here.
"""

import logging
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
UPI_ID = os.getenv("UPI_ID", "your-upi-id@upi")
ADMIN_ID = os.getenv("ADMIN_ID")
PORT = int(os.getenv("PORT", "10000"))
WEBHOOK_BASE_URL = os.getenv(
    "WEBHOOK_BASE_URL", "https://imagax-logo-bot.onrender.com"
).rstrip("/")

# Number of logos -> price in INR
PLANS = {1: 50, 2: 80, 3: 150}


def plans_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(f"{count} Logo - Rs. {price}", callback_data=f"plan_{count}")]
        for count, price in PLANS.items()
    ]
    return InlineKeyboardMarkup(buttons)


def plans_text() -> str:
    lines = ["IMAGAX Logo Plans:", ""]
    for count, price in PLANS.items():
        lines.append(f"{count} Logo: Rs. {price}")
    lines.append("")
    lines.append("Choose a plan below to order.")
    return "\n".join(lines)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Welcome to IMAGAX Logo Bot!\n\n"
        "We design logos for your brand.\n\n" + plans_text(),
        reply_markup=plans_keyboard(),
    )


async def plans(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(plans_text(), reply_markup=plans_keyboard())


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Commands:\n"
        "/start - Start the bot and see plans\n"
        "/plans - View logo plans and prices\n"
        "/help - Show this help\n\n"
        "To order, choose a plan, pay via UPI, then send the payment "
        "screenshot together with your logo name, tagline, colours and style."
    )


async def choose_plan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    try:
        count = int(query.data.removeprefix("plan_"))
        price = PLANS[count]
    except (ValueError, KeyError):
        await query.edit_message_text("Invalid plan. Please send /plans and try again.")
        return
    context.user_data["plan"] = count
    context.user_data["amount"] = price
    await query.edit_message_text(
        f"You selected: {count} Logo - Rs. {price}\n\n"
        f"Pay Rs. {price} via UPI to:\n{UPI_ID}\n\n"
        "After payment, send here:\n"
        "1. Payment screenshot\n"
        "2. Logo / brand name\n"
        "3. Tagline (optional)\n"
        "4. Preferred colours and style\n\n"
        "Your order will be confirmed after payment verification."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    plan = context.user_data.get("plan")
    amount = context.user_data.get("amount")
    if plan:
        text = (
            f"Thanks! Your details for {plan} Logo (Rs. {amount}) have been received.\n"
            "We will verify your payment and confirm your order shortly."
        )
    else:
        text = "Please choose a plan first:\n\n" + plans_text()
    await update.message.reply_text(text, reply_markup=plans_keyboard() if not plan else None)
    if ADMIN_ID:
        try:
            await context.bot.forward_message(
                chat_id=int(ADMIN_ID),
                from_chat_id=update.effective_chat.id,
                message_id=update.message.message_id,
            )
        except Exception:
            logger.exception("Could not forward message to admin")


def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN environment variable is not set.")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("plans", plans))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(choose_plan, pattern=r"^plan_\d+$"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.PHOTO, handle_message))
    webhook_url = f"{WEBHOOK_BASE_URL}/{BOT_TOKEN}"
    logger.info("IMAGAX Logo Bot starting in webhook mode on port %s...", PORT)
    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=BOT_TOKEN,
        webhook_url=webhook_url,
    )


if __name__ == "__main__":
    main()
