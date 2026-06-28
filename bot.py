import smtplib
from email.mime.text import MIMEText
from telebot import TeleBot
import random

bot = TeleBot("TELEGRAM_BOT_TOKEN")

# Gmail sozlamalari
EMAIL = "temurbekpython@gmail.com"
PASSWORD = "temmurbekdev2008"  # Google App Password

def send_code(to_email, code):
    msg = MIMEText(f"Sizning kodingiz: {code}")
    msg["Subject"] = "Tasdiqlash kodi"
    msg["From"] = EMAIL
    msg["To"] = to_email
    
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL, PASSWORD)
        server.send_message(msg)

@bot.message_handler(commands=["send"])
def handle_send(message):
    try:
        email = message.text.split()[1]
        code = random.randint(100000, 999999)
        send_code(email, code)
        bot.reply_to(message, f"Kod {email} ga yuborildi!")
    except:
        bot.reply_to(message, "Foydalanish: /send email@example.com")

bot.polling()
