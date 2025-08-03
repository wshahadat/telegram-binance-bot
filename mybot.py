import logging
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = "8468208286:AAHjLSIQyy0J8jCHr8AQkw6okf9IXtG2ZoM"

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Timeframe Mapping (command ➤ Binance interval)
timeframes = {
    "1m": "1 মিনিট",
    "5m": "5 মিনিট",
    "15m": "15 মিনিট",
    "1h": "1 ঘণ্টা",
    "4h": "4 ঘণ্টা",
    "1d": "1 দিন"
}

# Function to get top coins by price change
def get_top_movers(interval, top_n=5):
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "AVAXUSDT", "XRPUSDT", "DOGEUSDT", "MATICUSDT", "OPUSDT", "LTCUSDT"]
    results = []

    for symbol in symbols:
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit=2"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            open_price = float(data[0][1])
            close_price = float(data[1][4])
            volume = float(data[1][5])
            price_change_percent = ((close_price - open_price) / open_price) * 100

            results.append({
                "symbol": symbol,
                "price_change_percent": price_change_percent,
                "volume": volume
            })

    # Sort by price change descending
    sorted_coins = sorted(results, key=lambda x: x["price_change_percent"], reverse=True)
    return sorted_coins[:top_n]


# Dynamic handler for commands like /topmovers_1m, /topmovers_5m etc.
async def topmovers_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    command = update.message.text.strip()
    if "_" in command:
        _, tf = command.split("_")
        if tf in timeframes:
            movers = get_top_movers(tf)
            reply = f"📊 {timeframes[tf]} এর শীর্ষ ৫ গেইনার:\n\n"
            for coin in movers:
                reply += f"• {coin['symbol']}: 📈 {coin['price_change_percent']:.2f}% | ভলিউম: {coin['volume']:.2f}\n"
            await update.message.reply_text(reply)
        else:
            await update.message.reply_text("⛔️ টাইমফ্রেম সাপোর্ট করা হয়নি!")
    else:
        await update.message.reply_text("❓ টাইমফ্রেম সহ কমান্ড দিন যেমন: /topmovers_1h")

# /start কমান্ড
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 স্বাগতম!\n\nনিচের কমান্ডগুলো ব্যবহার করো টাইমফ্রেম অনুযায়ী:\n"
        "/topmovers_1m\n/topmovers_5m\n/topmovers_15m\n"
        "/topmovers_1h\n/topmovers_4h\n/topmovers_1d\n"
        "\nআরো সাহায্যের জন্য /help কমান্ড দিন।"
    )

# ✅ নতুন /help কমান্ড
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🆘 সাহায্য:\n\n"
        "আমি Binance এর সবচেয়ে গেইন করা কয়েনগুলো দেখাই টাইমফ্রেম অনুযায়ী।\n\n"
        "ব্যবহারযোগ্য কমান্ড:\n"
        "/start - পরিচিতি বার্তা\n"
        "/topmovers_1m - গত ১ মিনিটে শীর্ষ কয়েন\n"
        "/topmovers_5m - গত ৫ মিনিটে\n"
        "/topmovers_15m - গত ১৫ মিনিটে\n"
        "/topmovers_1h - ১ ঘণ্টা\n"
        "/topmovers_4h - ৪ ঘণ্টা\n"
        "/topmovers_1d - ১ দিন\n"
        "/help - এই সাহায্য মেসেজ"
    )

# Main Function
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))  # ✅ Add help command
    for tf in timeframes.keys():
        app.add_handler(CommandHandler(f"topmovers_{tf}", topmovers_handler))

    print("🚀 Bot চালু হচ্ছে...")
    app.run_polling()

if __name__ == '__main__':
    main()

