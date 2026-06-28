import os
import random
import requests
import logging
from telebot import TeleBot
from dotenv import load_dotenv

# Environment o'zgaruvchilarni yuklash
load_dotenv()

# ==================== LOGGING ====================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== SOZLAMALAR ====================
BOT_TOKEN = os.getenv("BOT_TOKEN")
BREVO_API_KEY = os.getenv("BREVO_API_KEY")
SENDER_NAME = os.getenv("SENDER_NAME", "Temur")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")

if not BOT_TOKEN or not BREVO_API_KEY or not SENDER_EMAIL:
    logger.error("❌ Muhim environment o'zgaruvchilar topilmadi!")
    exit(1)

bot = TeleBot(BOT_TOKEN)

# ==================== FUNKSIYALAR ====================
def send_code_via_brevo(to_email, code):
    """
    Brevo API orqali kod yuborish
    """
    url = "https://api.brevo.com/v3/smtp/email"
    
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json"
    }
    
    data = {
        "sender": {
            "name": SENDER_NAME,
            "email": SENDER_EMAIL
        },
        "to": [
            {
                "email": to_email
            }
        ],
        "subject": "Tasdiqlash kodi - TemurAuth",
        "htmlContent": f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #e0e0e0; border-radius: 10px;">
                <h2 style="color: #4CAF50;">👤 TemurAuth xizmati</h2>
                <p>Hurmatli foydalanuvchi!</p>
                <div style="background: #f0f8ff; padding: 15px; border-radius: 5px; text-align: center; margin: 20px 0;">
                    <h1 style="color: #4CAF50; font-size: 36px; margin: 0;">{code}</h1>
                </div>
                <p>Kod <b>5 daqiqa</b> davomida amal qiladi.</p>
                <hr style="border: 1px solid #e0e0e0;">
                <p style="color: #666; font-size: 12px;"><i>TemurAuth - Xavfsiz avtorizatsiya</i></p>
            </div>
        </body>
        </html>
        """,
        "textContent": f"""
TemurAuth xizmati

Hurmatli foydalanuvchi!

Sizning tasdiqlash kodingiz: {code}

Kod 5 daqiqa davomida amal qiladi.
________________________________
TemurAuth - Xavfsiz avtorizatsiya
        """
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        if response.status_code == 201:
            logger.info(f"✅ Kod {to_email} ga yuborildi")
            return True, "Kod muvaffaqiyatli yuborildi!"
        else:
            error_data = response.json()
            error_msg = error_data.get("message", "Noma'lum xatolik")
            logger.error(f"❌ Brevo xatosi: {error_msg}")
            return False, f"Xatolik: {error_msg}"
            
    except requests.exceptions.Timeout:
        logger.error("❌ So'rov vaqti tugadi")
        return False, "Server bilan bog'lanish vaqti tugadi. Iltimos, qaytadan urinib ko'ring."
    except requests.exceptions.RequestException as e:
        logger.error(f"❌ So'rov xatosi: {str(e)}")
        return False, f"Tarmoq xatosi: {str(e)}"
    except Exception as e:
        logger.error(f"❌ Kutilmagan xatolik: {str(e)}")
        return False, f"Xatolik: {str(e)}"

# ==================== BOT HANDLERLAR ====================
@bot.message_handler(commands=["start"])
def handle_start(message):
    """Boshlash buyrug'i"""
    bot.reply_to(
        message,
        f"👋 Salom {message.from_user.first_name}!\n\n"
        "📧 Kod yuborish uchun:\n"
        "/send email@example.com\n\n"
        "📝 Misol:\n"
        "/send temur@gmail.com\n\n"
        "🛠 /help - Yordam"
    )

@bot.message_handler(commands=["help"])
def handle_help(message):
    """Yordam buyrug'i"""
    bot.reply_to(
        message,
        "📖 Yordam:\n\n"
        "/start - Botni ishga tushirish\n"
        "/send email@example.com - Kod yuborish\n"
        "/status - Bot holati\n"
        "/help - Yordam\n\n"
        "🔧 Bot Brevo SMTP orqali ishlaydi."
    )

@bot.message_handler(commands=["status"])
def handle_status(message):
    """Bot holati"""
    bot.reply_to(
        message,
        "✅ Bot ishlamoqda!\n"
        f"📧 Jo'natuvchi: {SENDER_NAME} <{SENDER_EMAIL}>\n"
        f"🤖 Bot token: {BOT_TOKEN[:10]}...\n"
        "🔄 Brevo API ulangan"
    )

@bot.message_handler(commands=["send"])
def handle_send(message):
    """
    /send email@example.com - emailga kod yuborish
    """
    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.reply_to(message, "❌ To'g'ri format: /send email@example.com")
            return
        
        to_email = parts[1].strip()
        
        # Oddiy email validatsiyasi
        if "@" not in to_email or "." not in to_email:
            bot.reply_to(message, "❌ Noto'g'ri email manzili!")
            return
        
        # 6 xonalik tasodifiy kod yaratish
        code = random.randint(100000, 999999)
        
        # Kodni yuborish
        bot.reply_to(message, f"⏳ Kod yuborilmoqda...")
        
        success, result = send_code_via_brevo(to_email, code)
        
        if success:
            bot.reply_to(
                message,
                f"✅ Kod {to_email} ga muvaffaqiyatli yuborildi!\n"
                f"🔑 Kod: {code}\n\n"
                "📌 Kod 5 daqiqa davomida amal qiladi."
            )
        else:
            bot.reply_to(message, f"❌ {result}")
            
    except IndexError:
        bot.reply_to(message, "❌ Foydalanish: /send email@example.com")
    except Exception as e:
        logger.error(f"❌ Handler xatosi: {str(e)}")
        bot.reply_to(message, f"❌ Kutilmagan xatolik: {str(e)}")

@bot.message_handler(func=lambda message: True)
def handle_unknown(message):
    """Noma'lum xabarlar"""
    bot.reply_to(
        message,
        "❌ Noma'lum buyruq! /help yozib yordam oling."
    )

# ==================== BOTNI ISHGA TUSHIRISH ====================
if __name__ == "__main__":
    logger.info("🚀 Bot ishga tushmoqda...")
    logger.info(f"📧 Jo'natuvchi: {SENDER_NAME} <{SENDER_EMAIL}>")
    logger.info("✅ Bot tayyor!")
    
    try:
        bot.polling(none_stop=True)
    except Exception as e:
        logger.error(f"❌ Bot ishlamadi: {str(e)}")
