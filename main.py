import telebot
import requests
import datetime
import talib
import numpy as np

# === TOKEN VA RUXSAT BERILGAN CHAT ID ===
TOKEN = '7944925535:AAGc2qVD5dVGvFDlMhPRFsT53QurXNs7V0c'
ALLOWED_CHAT_ID = 787582821  # Sizning Telegram ID’ingiz

bot = telebot.TeleBot(TOKEN)

# === FOREX JUFTLIKLARINI TANLASH ===
FOREX_PAIRS = ['XAUUSD', 'EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD', 'NZDUSD']

# === MA'LUMOTNI OLISH (Free API) ===
def get_forex_data(pair):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{pair}=X"
    try:
        res = requests.get(url).json()
        result = res['chart']['result'][0]
        timestamps = result['timestamp']
        closes = result['indicators']['quote'][0]['close']
        return timestamps, closes
    except Exception:
        return None, None

# === TAHLIL: RSI VA MACD ===
def analyze(pair):
    timestamps, closes = get_forex_data(pair)
    if not timestamps or not closes:
        return "Xatolik yuz berdi yoki juftlik topilmadi."

    np_closes = np.array(closes)
    rsi = talib.RSI(np_closes, timeperiod=14)[-1]
    macd, signal, hist = talib.MACD(np_closes)

    analysis = f"📊 *{pair} ANALYSIS*\n"
    analysis += f"🔹 RSI: {round(rsi, 2)} {'(Overbought)' if rsi > 70 else '(Oversold)' if rsi < 30 else ''}\n"
    analysis += f"🔸 MACD: {round(macd[-1], 4)}\n"
    analysis += f"🔸 Signal: {round(signal[-1], 4)}\n"

    if macd[-1] > signal[-1]:
        analysis += "📈 Signal: *BUY*\n"
    elif macd[-1] < signal[-1]:
        analysis += "📉 Signal: *SELL*\n"
    else:
        analysis += "➖ Signal: *NEUTRAL*\n"

    return analysis

# === /start komandasi ===
@bot.message_handler(commands=['start'])
def start(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    bot.send_message(message.chat.id, "🤖 Salom! Forex Tahlilchi bot tayyor. Juftlikni yuboring (masalan: XAUUSD)")

# === Foydalanuvchi xabari tahlili ===
@bot.message_handler(func=lambda message: True)
def handle_msg(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return

    text = message.text.upper()
    if text in FOREX_PAIRS:
        bot.send_message(message.chat.id, "⏳ Tahlil qilinmoqda...")
        result = analyze(text)
        bot.send_message(message.chat.id, result, parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "❗ Noto‘g‘ri juftlik. Masalan: EURUSD, XAUUSD, GBPUSD va hokazo.")

bot.polling()
