import telebot
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import os

TOKEN = "8092276245:AAHmJeZLts3e3Ghhai7fHPjtjHJ0cbwN9g8"
MY_ID = 486550604

SYMBOLS = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", "RMS.PA", "EEFT", "SPOT", "1810.HK", "MPCC.OL", "MCD", "TTE", "SAP.DE", "MC.PA"]

bot = telebot.TeleBot(TOKEN)

def get_rsi_and_plot(symbol):
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="60d", interval="1d")
        if df.empty or len(df) < 15:
            return "Нет данных", None
        close = df['Close']
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        rsi_val = round(df['RSI'].iloc[-1], 2)
        
        plt.figure(figsize=(6, 3))
        plt.plot(df.index[-20:], df['Close'].tail(20), marker='o', color='#0088cc', linewidth=2)
        plt.title(f"{symbol} - Last 20 Days", fontsize=10)
        plt.grid(True, linestyle='--', alpha=0.5)
        
        img_path = f"{symbol}.png"
        plt.savefig(img_path, bbox_inches='tight')
        plt.close()
        return rsi_val, img_path
    except:
        return "Ошибка", None

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    if message.from_user.id != MY_ID:
        return
    bot.reply_to(message, "Привет! Твой Woll-Борг готов к круглосуточной работе. Напиши /status")

@bot.message_handler(commands=['status'])
def send_status(message):
    if message.from_user.id != MY_ID:
        return
    bot.reply_to(message, "⏳ Считаю RSI и строю графики для всего списка акций...")
    for symbol in SYMBOLS:
        rsi_val, img_path = get_rsi_and_plot(symbol)
        status = "neutral"
        if isinstance(rsi_val, float):
            if rsi_val >= 70:
                status = "🔥 overbought"
            elif rsi_val <= 30:
                status = "🟢 oversold"
        caption = f"📊 **Акция: {symbol}**\n📈 RSI: **{rsi_val}**\n🎯 Статус: {status}"
        if img_path and os.path.exists(img_path):
            with open(img_path, 'rb') as photo:
                bot.send_photo(message.chat.id, photo, caption=caption, parse_mode="Markdown")
            os.remove(img_path)
        else:
            bot.send_message(message.chat.id, caption, parse_mode="Markdown")

bot.infinity_polling()
