# IMAGAX Logo Bot

Telegram bot for ordering IMAGAX logos.

## Plans

| Logos | Price |
| --- | --- |
| 1 Logo | Rs. 50 |
| 2 Logos | Rs. 80 |
| 3 Logos | Rs. 150 |

## How it works

1. Send `/start` or `/plans` to the bot.
2. Choose a plan (1, 2 or 3 logos).
3. Pay the plan amount via UPI to the UPI ID shown by the bot.
4. Send the payment screenshot with your logo/brand name, tagline, preferred colours and style.
5. Your order is confirmed after payment verification.

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Set environment variables (never commit real secrets to this repo):

```bash
export BOT_TOKEN="your-telegram-bot-token"
export UPI_ID="your-upi-id@upi"
# Optional: Telegram user/chat ID to forward customer messages to
export ADMIN_ID="123456789"
```

Run the bot:

```bash
python bot.py
```

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `BOT_TOKEN` | Yes | Telegram bot token from BotFather |
| `UPI_ID` | No | UPI ID for payments (placeholder `your-upi-id@upi` if not set) |
| `ADMIN_ID` | No | Admin Telegram user/chat ID |

## Files

- `bot.py` - Bot code
- `requirements.txt` - Python dependencies
