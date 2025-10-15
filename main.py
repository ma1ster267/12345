import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
import requests
import base64
import json
from datetime import datetime

TOKEN = "7549222758:AAF3SX5CSiK1Sv6QfCDbchsmpPp59P1iCpM"
bot = telebot.TeleBot(TOKEN)

GITHUB_TOKEN = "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"
REPO_OWNER = "ma1ster267"
REPO_NAME = "homework-files"
BRANCH = "main"

OWNER_ID = 5223717297
SECOND_OWNER_ID = 1234567890

homework_dict = {}
user_state = {}

HOMEWORK_FILE = "homework.json"

def load_homework():
    global homework_dict
    try:
        with open(HOMEWORK_FILE, "r", encoding="utf-8") as f:
            homework_dict = json.load(f)
    except:
        homework_dict = {
            "фізика 🪐": "",
            "фізкультура 🏋️‍♂️": "",
            "географія 🌍": "",
            "іноземна мова 🌐": "",
            "технології ⚙️": "",
            "історія україни ⚔️": "",
            "зарубіжна література 📚": "",
            "всесвітня історія ⚔️": "",
            "хімія 🧪": "",
            "інформатика 💻": "",
            "захист україни 🪖": "",
            "українська мова 📝": "",
            "українська література 📖": "",
            "математика ➗": "",
            "біологія 🦠": "",
        }
        save_homework()

def save_homework():
    with open(HOMEWORK_FILE, "w", encoding="utf-8") as f:
        json.dump(homework_dict, f, ensure_ascii=False, indent=4)

# --- GitHub --- #
def github_upload_file(filename, content_bytes):
    url = f"https://api.github.com/repos/{ma1ster267}/{homework-files}/contents/{filename}"
    encoded_content = base64.b64encode(content_bytes).decode()
    data = {
        "message": f"Add {filename}",
        "content": encoded_content,
        "branch": BRANCH
    }
    headers = {
        "Authorization": f"token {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}",
        "Accept": "application/vnd.github+json"
    }
    r = requests.put(url, headers=headers, data=json.dumps(data))
    if r.status_code in [201, 200]:
        return r.json()["content"]["download_url"]
    else:
        print("GitHub upload error:", r.json())
        return None

# --- Клавіатури --- #
def create_main_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("📖 Домашнє завдання"), KeyboardButton("✏️ Редагувати"))
    kb.add(KeyboardButton("❓ Запитання"), KeyboardButton("ℹ️ Інформація"))
    return kb

def create_subjects_keyboard():
    kb = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    for s in homework_dict.keys():
        kb.add(KeyboardButton(s))
    kb.add(KeyboardButton("⬅️ Назад"))
    return kb

def create_edit_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("📝 Додати текст"), KeyboardButton("📎 Додати файл"))
    kb.add(KeyboardButton("✅ Завершити редагування"))
    return kb

def create_question_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("🆕 Нове запитання"), KeyboardButton("⬅️ Назад"))
    return kb

def delete_user_message(message):
    try:
        bot.delete_message(message.chat.id, message.message_id)
    except:
        pass

# --- Команди --- #
@bot.message_handler(commands=["start"])
def start(message):
    delete_user_message(message)
    bot.send_message(
        message.chat.id,
        "<b>👋 Привіт!</b>\nВиберіть опцію:",
        parse_mode='HTML',
        reply_markup=create_main_keyboard()
    )

@bot.message_handler(func=lambda m: m.text == "📖 Домашнє завдання")
def homework_menu(message):
    delete_user_message(message)
    bot.send_message(message.chat.id, "<b>📚 Виберіть предмет:</b>", parse_mode='HTML', reply_markup=create_subjects_keyboard())

@bot.message_handler(func=lambda m: m.text == "✏️ Редагувати")
def edit_menu(message):
    delete_user_message(message)
    if message.from_user.id not in [OWNER_ID, SECOND_OWNER_ID]:
        bot.send_message(message.chat.id, "🚫 У вас немає прав для редагування.")
        return
    bot.send_message(message.chat.id, "<b>✏️ Виберіть предмет:</b>", parse_mode='HTML', reply_markup=create_subjects_keyboard())
    user_state[message.from_user.id] = 'editing_homework'
    bot.register_next_step_handler(message, prompt_new_homework)

@bot.message_handler(func=lambda m: m.text == "❓ Запитання")
def questions_menu(message):
    delete_user_message(message)
    bot.send_message(message.chat.id, "💬 Відправте запитання адміністратору:", parse_mode='HTML', reply_markup=create_question_keyboard())

@bot.message_handler(func=lambda m: m.text == "ℹ️ Інформація")
def info(message):
    delete_user_message(message)
    bot.send_message(message.chat.id, "ℹ️ Бот для домашнього завдання з підтримкою файлів через GitHub.", parse_mode='HTML')

@bot.message_handler(func=lambda m: m.text == "⬅️ Назад")
def go_back(message):
    delete_user_message(message)
    bot.send_message(message.chat.id, "⬅️ Головне меню", parse_mode='HTML', reply_markup=create_main_keyboard())

# --- Перегляд ДЗ --- #
@bot.message_handler(func=lambda m: m.text in homework_dict)
def show_homework(message):
    delete_user_message(message)
    text = homework_dict[message.text] or "❌ Завдання ще не додано"
    bot.send_message(message.chat.id, f"<b>{message.text}</b>\n\n{text}", parse_mode='HTML', reply_markup=create_subjects_keyboard())

# --- Редагування ДЗ --- #
def prompt_new_homework(message):
    delete_user_message(message)
    subject = message.text
    if subject not in homework_dict:
        bot.send_message(message.chat.id, "⚠️ Невідомий предмет")
        return
    user_state[message.from_user.id] = {"subject": subject, "new_homework": ""}
    bot.send_message(message.chat.id, f"🆕 Надішліть текст або файл для <b>{subject}</b>:", parse_mode='HTML', reply_markup=create_edit_keyboard())

@bot.message_handler(func=lambda m: m.text == "📝 Додати текст")
def add_text(message):
    delete_user_message(message)
    bot.send_message(message.chat.id, "✍️ Надішліть текст:", parse_mode='HTML')
    bot.register_next_step_handler(message, handle_homework_input)

def handle_homework_input(message):
    delete_user_message(message)
    state = user_state.get(message.from_user.id)
    if not state: return
    state["new_homework"] += "\n\n" + (message.text or "")
    bot.send_message(message.chat.id, "✅ Текст додано", reply_markup=create_edit_keyboard())

@bot.message_handler(func=lambda m: m.text == "📎 Додати файл")
def add_file(message):
    delete_user_message(message)
    bot.send_message(message.chat.id, "📎 Надішліть файл або фото:", parse_mode='HTML')

@bot.message_handler(content_types=['document', 'photo'])
def handle_file(message):
    delete_user_message(message)
    state = user_state.get(message.from_user.id)
    if not state: return
    file_bytes, filename = None, None
    if message.document:
        file_info = bot.get_file(message.document.file_id)
        file_bytes = bot.download_file(file_info.file_path)
        filename = f"{state['subject']}_{int(datetime.now().timestamp())}_{message.document.file_name}"
    elif message.photo:
        file_info = bot.get_file(message.photo[-1].file_id)
        file_bytes = bot.download_file(file_info.file_path)
        filename = f"{state['subject']}_{int(datetime.now().timestamp())}.jpg"
    if file_bytes and filename:
        url = github_upload_file(filename, file_bytes)
        if url:
            state["new_homework"] += f"\n📎 [Файл]({url})"
            bot.send_message(message.chat.id, f"✅ Файл додано: {url}", parse_mode='Markdown', reply_markup=create_edit_keyboard())
        else:
            bot.send_message(message.chat.id, "❌ Не вдалося завантажити файл на GitHub.", reply_markup=create_edit_keyboard())

@bot.message_handler(func=lambda m: m.text == "✅ Завершити редагування")
def finish_edit(message):
    delete_user_message(message)
    state = user_state.get(message.from_user.id)
    if not state: return
    homework_dict[state["subject"]] = state["new_homework"]
    save_homework()
    bot.send_message(message.chat.id, f"✅ Завдання з <b>{state['subject']}</b> оновлено.", parse_mode='HTML', reply_markup=create_main_keyboard())
    user_state.pop(message.from_user.id, None)

# --- Запитання --- #
@bot.message_handler(func=lambda m: m.text == "🆕 Нове запитання")
def new_question(message):
    delete_user_message(message)
    user_state[message.from_user.id] = 'new_question'
    bot.send_message(message.chat.id, "✉️ Напишіть своє запитання:", parse_mode='HTML')

@bot.message_handler(func=lambda m: user_state.get(m.from_user.id) == 'new_question')
def handle_question(message):
    delete_user_message(message)
    text = message.text
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bot.send_message(OWNER_ID, f"📩 Нове запитання\n👤 {message.from_user.first_name} (@{message.from_user.username})\n🕒 {now}\n💬 {text}")
    bot.send_message(message.chat.id, "✅ Запитання надіслано адміністратору.", reply_markup=create_main_keyboard())
    user_state.pop(message.from_user.id, None)

# --- Запуск бота --- #
load_homework()
bot.polling(non_stop=True)
