
import sqlite3
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8303638063:AAFHKTgS7iUof4RluW1Pp-f8QYKPZbeSCR0"
ADMIN_ID = 8385395266

# ===== DATABASE =====
conn = sqlite3.connect("kino.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS kinolar (
    name TEXT,
    file_id TEXT
)
""")
conn.commit()

def save_kino(name, file_id):
    cursor.execute("INSERT INTO kinolar VALUES (?, ?)", (name, file_id))
    conn.commit()

def get_kino(name):
    cursor.execute("SELECT file_id FROM kinolar WHERE name=?", (name,))
    result = cursor.fetchone()
    return result[0] if result else None

def get_all_kino():
    cursor.execute("SELECT name FROM kinolar")
    return [i[0] for i in cursor.fetchall()]

# ===== MENU =====
menu = [["🎬 Kino qidirish"], ["🔥 Top kinolar"]]
markup = ReplyKeyboardMarkup(menu, resize_keyboard=True)

# ===== START =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎬 Kino Time botiga xush kelibsiz!", reply_markup=markup)

# ===== ADMIN ADD =====
async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    try:
        name = context.args[0].lower()
        context.user_data["new_kino"] = name
        await update.message.reply_text(f"📥 Endi '{name}' kinoni yubor (video yoki file)")
    except:
        await update.message.reply_text("❗ Format: /add kino_nomi")

# ===== VIDEO QABUL =====
async def video_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return

    if "new_kino" in context.user_data:
        name = context.user_data["new_kino"]

        if update.message.video:
            file_id = update.message.video.file_id
        elif update.message.document:
            file_id = update.message.document.file_id
        else:
            return

        save_kino(name, file_id)
        del context.user_data["new_kino"]

        await update.message.reply_text(f"✅ '{name}' saqlandi!")

# ===== USER MESSAGE =====
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()

    if text == "🎬 kino qidirish":
        await update.message.reply_text("🔎 Kino nomini yozing:")

    elif text == "🔥 top kinolar":
        kinolar = get_all_kino()
        if kinolar:
            await update.message.reply_text("🔥 Kinolar:\n" + "\n".join(kinolar))
        else:
            await update.message.reply_text("❌ Hali kino yo‘q")

    else:
        file_id = get_kino(text)
        if file_id:
            await update.message.reply_video(file_id)
        else:
            await update.message.reply_text("❌ Kino topilmadi")

# ===== APP =====
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("add", add))
app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, video_handler))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

print("✅ Bot ishga tushdi...")
app.run_polling()

from bot import Bot, Dispatcher, types
from bot.utils import executor

API_TOKEN = '8303638063:AAFHKTgS7iUof4RluW1Pp-f8QYKPZbeSCR0'

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

movies = []


# Kino qo‘shish
@dp.message_handler(commands=['add'])
async def add_movie(message: types.Message):
    text = message.get_args()

    try:
        name, link = text.split("|")
        movies.append({"name": name, "link": link})
        await message.answer("✅ Kino qo‘shildi")
    except:
        await message.answer("❌ Format xato\nMisol:\n/add Titanic|https://link")


# Kino chiqarish
@dp.message_handler(commands=['movie'])
async def get_movie(message: types.Message):
    name = message.get_args()

    for m in movies:
        if m["name"].lower() == name.lower():
            await message.answer(f"🎬 {m['name']}\n📎 {m['link']}")
            return

    await message.answer("❌ Kino topilmadi")


if name == '__main__':
    executor.start_polling(dp)
