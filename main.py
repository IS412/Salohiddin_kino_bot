import telebot
import sqlite3
import random
import string
import re
import threading
import time

from telebot import types

# Replace with your bot token from @BotFather
BOT_TOKEN = '8740712633:AAHeLMGtzgc6DVHUf1hgH1VsRmDzUPlGMOY'

# Replace with your channel usernames (e.g., ['@Channel1', '@Channel2'])
CHANNELS = ['@FlutterDailySamandarIbroximov']  # Update with your actual channel usernames

# Replace with your Telegram user ID (as admin)
ADMIN_ID = 5318998532

# The private channel where movies are posted (e.g., '@FlutterDailySamandarIbroximov')
ADMIN_CHANNEL = '@FlutterDailySamandarIbroximov'

# The numerical ID of the private channel (starting with -100)
# To find it: Forward a message from your channel to @userinfobot
# Or use: https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates after posting something
ADMIN_CHANNEL_ID = -1002656118856  # Replace with your actual channel ID

bot = telebot.TeleBot(BOT_TOKEN)

def init_db():
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        user_id INTEGER UNIQUE,
        joined INTEGER DEFAULT 0
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY,
        code TEXT UNIQUE,
        file_id TEXT,
        file_type TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS kino_codes (
        id INTEGER PRIMARY KEY,
        kino_code TEXT UNIQUE,
        message_id INTEGER,
        channel TEXT
        ,full_text TEXT
    )''')
    conn.commit()
    conn.close()

init_db()

def check_sub(user_id):
    for ch in CHANNELS:
        try:
            member = bot.get_chat_member(ch, user_id)
            if member.status not in ['member', 'administrator', 'creator']:
                return False
        except Exception as e:
            print(f"Error checking subscription for {ch}: {e}")
            return False
    return True

def generate_code():
    return 'movie_' + ''.join(random.choices(string.ascii_letters + string.digits, k=6))

def extract_kino_code(text):
    """Extract kino code from text like 'Kino Code: 123'"""
    if not text:
        return None
    match = re.search(r'Kino Code:\s*(\d+)', text, re.IGNORECASE)
    if match:
        return match.group(1)
    return None

def save_kino_code(kino_code, message_id, channel_id, full_text=None):
    """Save kino code and message ID to database"""
    try:
        conn = sqlite3.connect('bot.db')
        c = conn.cursor()
        c.execute('INSERT OR REPLACE INTO kino_codes (kino_code, message_id, channel, full_text) VALUES (?, ?, ?, ?)',
                  (kino_code, message_id, channel_id, full_text))
        conn.commit()
        conn.close()
        print(f"Saved kino code {kino_code} with message_id {message_id} from channel {channel_id}")
    except Exception as e:
        print(f"Error saving kino code: {e}")

def get_kino_message_id(kino_code):
    """Retrieve message ID for a given kino code"""
    try:
        conn = sqlite3.connect('bot.db')
        c = conn.cursor()
        c.execute('SELECT message_id, channel FROM kino_codes WHERE kino_code = ?', (kino_code,))
        result = c.fetchone()
        conn.close()
        return result
    except Exception as e:
        print(f"Error retrieving kino code: {e}")
        return None

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('INSERT OR IGNORE INTO users (user_id, joined) VALUES (?, 0)', (user_id,))
    conn.commit()
    conn.close()

    if not check_sub(user_id):
        markup = types.InlineKeyboardMarkup()
        for ch in CHANNELS:
            if str(ch).startswith('-100'):
                url = f'https://t.me/c/{str(ch)[4:]}'
            else:
                url = f'https://t.me/{str(ch).lstrip("@")}'
            markup.add(types.InlineKeyboardButton(f'Join {ch}', url=url))
        markup.add(types.InlineKeyboardButton('✅ Tasdiqlash', callback_data='check_membership'))
        bot.send_message(message.chat.id, 'Siz hamma kanallarga a\'zo bo\'lishingiz kerak.', reply_markup=markup)
        return

    # Mark as joined
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('UPDATE users SET joined = 1 WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()

    # Check for deep link parameter
    parts = message.text.split()
    if len(parts) > 1:
        code = parts[1]
        send_file(message, code)
    else:
        # Send welcome message with main menu
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add('🔍 Kino qidirish', '📋 Qo\'shimcha')
        markup.add('ℹ️ Bot haqida', '📞 Bog\'lanish')
        bot.send_message(message.chat.id, "👋 Xush kelibsiz! Bot orqali kinolarni qidiring.", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data == 'check_membership')
def check_membership_callback(call):
    user_id = call.from_user.id
    if check_sub(user_id):
        bot.edit_message_text(
            "Tabriklaymiz! Endi botdan foydalanishingiz mumkin.",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=None
        )
        # Mark as joined
        conn = sqlite3.connect('bot.db')
        c = conn.cursor()
        c.execute('UPDATE users SET joined = 1 WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
    else:
        bot.answer_callback_query(call.id, "Siz hali hamma kanallarga a'zo bo'lmadingiz!", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data == 'close_panel')
def close_panel_callback(call):
    bot.delete_message(call.message.chat.id, call.message.message_id)

# Text-based handlers for keyboard buttons
@bot.message_handler(func=lambda message: message.text == '🔍 Kino qidirish')
def button_search(message):
    bot.send_message(message.chat.id, '🔍 Kino kodini yuboring (faqat raqamlar)...')

@bot.message_handler(func=lambda message: message.text == 'ℹ️ Bot haqida')
def button_about(message):
    bot.send_message(message.chat.id, '🎬 Movie Bot - Professional Movie Sharing Bot\n\nBu bot orqali siz yuqori sifatli kinolarni osongina topib, ko\'rishingiz mumkin.\n\nAdmin: @@wr_salih\nVersion: 1.0')

@bot.message_handler(func=lambda message: message.text == '📞 Bog\'lanish')
def button_contact(message):
    bot.send_message(message.chat.id, '📞 Contact Us:\n\nEmail: support@moviebot.com\nTelegram: @MovieBotSupport\n\nAgar savollaringiz bo\'lsa, biz bilan bog\'laning!')

@bot.message_handler(func=lambda message: message.text == '📁 Qo\'shimcha')
def button_extra(message):
    try:
        conn = sqlite3.connect('bot.db')
        c = conn.cursor()
        
        # Get total subscribers
        c.execute('SELECT COUNT(*) FROM users')
        total_users = c.fetchone()[0]
        
        # Get today's new users (default to 0 since we don't have joined_at timestamp in current schema)
        # You can update this query if you add a timestamp column to users table
        daily_users = 0
        
        conn.close()
    except Exception as e:
        print(f"Error fetching statistics: {e}")
        total_users = 0
        daily_users = 0
    
    response_text = (
        "🎬 Kino olamida o'z biznesingizni reklama qiling!\n"
        "Botingizda yoki kanalingizda mijozlar sonini ko'paytirmoqchimisiz? Bizning botimiz orqali maqsadli auditoriyaga reklama bering.\n\n"
        "📊 Statistika:\n"
        f"• Jami obunachilar: {total_users} ta\n"
        f"• Kunlik yangi foydalanuvchilar: {daily_users} ta\n\n"
        "🤝 Hamkorlik va reklama masalalari bo'yicha bizga yozing:\n"
        "👉 @wr_salih"
    )
    
    bot.send_message(message.chat.id, response_text)

@bot.message_handler(content_types=['video', 'document'])
def handle_file(message):
    if message.from_user.id != ADMIN_ID:
        bot.send_message(message.chat.id, 'Only admin can upload files.')
        return

    if message.video:
        file_id = message.video.file_id
        file_type = 'video'
    elif message.document:
        file_id = message.document.file_id
        file_type = 'document'
    else:
        return

    code = generate_code()
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('INSERT INTO files (code, file_id, file_type) VALUES (?, ?, ?)', (code, file_id, file_type))
    conn.commit()
    conn.close()

    bot.send_message(message.chat.id, f'File saved with code: {code}')

@bot.message_handler(commands=['admin'])
def admin(message):
    if message.from_user.id != ADMIN_ID:
        return
    bot.send_message(message.chat.id, 'Admin commands:\n/broadcast <message>\n/stats')

@bot.message_handler(commands=['broadcast'])
def broadcast(message):
    if message.from_user.id != ADMIN_ID:
        return

    text = message.text.replace('/broadcast', '').strip()
    if not text:
        bot.send_message(message.chat.id, 'Usage: /broadcast <message>')
        return

    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('SELECT user_id FROM users WHERE joined = 1')
    users = c.fetchall()
    conn.close()

    sent_count = 0
    for user in users:
        try:
            bot.send_message(user[0], text)
            sent_count += 1
        except Exception as e:
            print(f"Failed to send to {user[0]}: {e}")

    bot.send_message(message.chat.id, f'Broadcast sent to {sent_count} users.')

@bot.message_handler(commands=['stats'])
def stats(message):
    if message.from_user.id != ADMIN_ID:
        return

    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM users')
    total_users = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM users WHERE joined = 1')
    joined_users = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM files')
    total_files = c.fetchone()[0]
    conn.close()

    bot.send_message(message.chat.id, f'Total users: {total_users}\nJoined users: {joined_users}\nTotal files: {total_files}')

@bot.message_handler(commands=['search'])
def search(message):
    bot.send_message(message.chat.id, '🔍 Kino kodini yuboring (faqat raqamlar)...')

@bot.message_handler(commands=['about'])
def about(message):
    bot.send_message(message.chat.id, '🎬 Movie Bot - Professional Movie Sharing Bot\n\nBu bot orqali siz yuqori sifatli kinolarni osongina topib, ko\'rishingiz mumkin.\n\nAdmin: @YourUsername\nVersion: 1.0')

@bot.message_handler(commands=['contact'])
def contact(message):
    bot.send_message(message.chat.id, '📞 Contact Us:\n\nEmail: support@moviebot.com\nTelegram: @MovieBotSupport\n\nAgar savollaringiz bo\'lsa, biz bilan bog\'laning!')

@bot.message_handler(commands=['panel'])
def panel(message):
    if message.from_user.id != ADMIN_ID:
        return  # Completely ignore non-admin users

    try:
        conn = sqlite3.connect('bot.db')
        c = conn.cursor()
        c.execute('SELECT COUNT(*) FROM users')
        user_count = c.fetchone()[0]
        c.execute('SELECT COUNT(*) FROM kino_codes')
        movie_count = c.fetchone()[0]
        conn.close()
    except Exception as e:
        bot.send_message(message.chat.id, f'Error: {e}')
        return

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('🗑 Panelni yopish', callback_data='close_panel'))

    bot.send_message(message.chat.id, f'📊 **ADMIN PANEL**\n-------------------------\n👥 Foydalanuvchilar: {user_count} ta\n🎬 Jami kinolar: {movie_count} ta\n-------------------------', reply_markup=markup)

@bot.channel_post_handler(content_types=['text', 'photo', 'video', 'document', 'animation'])
def handle_channel_post(message):
    """Listen to channel posts and extract kino codes from text and captions"""
    # Extract text or caption from message
    full_content = message.text or message.caption

    # Debug: Print the exact content the bot sees
    print(f"[DEBUG] Channel post (ID: {message.message_id}) content: {full_content}")

    if full_content:
        kino_code = extract_kino_code(full_content)
        if kino_code:
            save_kino_code(kino_code, message.message_id, ADMIN_CHANNEL_ID, full_text=full_content)
            print(f"[SUCCESS] Indexed Movie {kino_code} from Channel {ADMIN_CHANNEL_ID}")
        else:
            print(f"[INFO] Channel post (ID: {message.message_id}) has no 'Kino Code:' pattern")
    else:
        print(f"[INFO] Channel post (ID: {message.message_id}) has no text or caption, skipping.")

@bot.message_handler(commands=['scan'])
def scan(message):
    if message.from_user.id != ADMIN_ID:
        return

    channel_id = ADMIN_CHANNEL_ID
    added = 0
    posts = []

    try:
        posts = bot.get_chat_history(channel_id, limit=50)
    except Exception as e:
        print(f"get_chat_history failed: {e}, falling back to get_updates")
        try:
            updates = bot.get_updates(limit=100)
            for u in updates:
                if getattr(u, 'channel_post', None) and getattr(u.channel_post.chat, 'id', None) == channel_id:
                    posts.append(u.channel_post)
        except Exception as e2:
            print(f"get_updates fallback failed: {e2}")

    for post in posts:
        content = ''
        if getattr(post, 'text', None):
            content += post.text
        if getattr(post, 'caption', None):
            if content:
                content += '\n'
            content += post.caption

        kino_code = extract_kino_code(content)
        if kino_code:
            existing = get_kino_message_id(kino_code)
            if existing is None or existing[0] != post.message_id:
                save_kino_code(kino_code, post.message_id, channel_id, full_text=content)
                added += 1

    bot.reply_to(message, f"Scan complete! {added} new movies added to database.")

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    # Ignore if message starts with / or is not purely digits
    if message.text.startswith('/') or not message.text.isdigit():
        return
    
    code = message.text.strip()
    send_file(message, code)

def send_file(message, code):
    if not check_sub(message.from_user.id):
        markup = types.InlineKeyboardMarkup()
        for ch in CHANNELS:
            if str(ch).startswith('-100'):
                url = f'https://t.me/c/{str(ch)[4:]}'
            else:
                url = f'https://t.me/{str(ch).lstrip("@")}'
            markup.add(types.InlineKeyboardButton(f'Join {ch}', url=url))
        markup.add(types.InlineKeyboardButton('✅ Tasdiqlash', callback_data='check_membership'))
        bot.send_message(message.chat.id, 'Botdan foydalanish uchun quyidagi kanallarga a\'zo bo\'lishingiz kerak.', reply_markup=markup)
        return

    # First, try to find in kino_codes table
    kino_result = get_kino_message_id(code)
    if not kino_result:
        conn = sqlite3.connect('bot.db')
        c = conn.cursor()
        c.execute('SELECT message_id, channel FROM kino_codes WHERE full_text LIKE ?', (f'%Kino Code: {code}%',))
        kino_result = c.fetchone()
        conn.close()

    if kino_result:
        message_id, channel_id = kino_result
        try:
            sent_message = bot.copy_message(chat_id=message.chat.id, from_chat_id=channel_id, message_id=message_id)
            # Auto-delete after 10 minutes
            threading.Timer(600, lambda: bot.delete_message(message.chat.id, sent_message.message_id)).start()
            return
        except Exception as e:
            print(f"Error copying message: {e}")
            bot.send_message(message.chat.id, f'Error retrieving kino: {e}')
            return

    # If not found in kino_codes, check legacy files table
    conn = sqlite3.connect('bot.db')
    c = conn.cursor()
    c.execute('SELECT file_id, file_type FROM files WHERE code = ?', (code,))
    result = c.fetchone()
    conn.close()

    if result:
        file_id, file_type = result
        try:
            if file_type == 'video':
                sent_message = bot.send_video(message.chat.id, file_id)
            else:
                sent_message = bot.send_document(message.chat.id, file_id)
            # Auto-delete after 10 minutes
            threading.Timer(600, lambda: bot.delete_message(message.chat.id, sent_message.message_id)).start()
        except Exception as e:
            bot.send_message(message.chat.id, f'Error sending file: {e}')
    else:
        bot.send_message(message.chat.id, 'Kechirasiz, bunday kodli kino topilmadi.')

if __name__ == '__main__':
    print("Bot is running...")
    while True:
        try:
            bot.polling(none_stop=True, interval=0)
        except Exception as e:
            print(f"Polling error: {e}")
            time.sleep(5)