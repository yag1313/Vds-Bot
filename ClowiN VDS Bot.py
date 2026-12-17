import os
import subprocess
import sys
import time
import json
import threading

try:
    import telebot
    from telebot import types
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pyTelegramBotAPI"], capture_output=True)
    import telebot
    from telebot import types

TOKEN = os.environ.get("TOKEN", "")
DEVELOPER_ID = int(os.environ.get("DEVELOPER_ID", "8564682967"))
DEVELOPER_USERNAME = "@ClowiNBiG"
KANAL = "@onorj"
KANAL_LINK = "https://t.me/onorj"

UPLOAD_FOLDER = "ClowiN_files"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

running_processes = {}
banned_users = set()
kilit = threading.Lock()

if not TOKEN or TOKEN == "TOKEN GIR CANO":
    print("TOKEN girilmemis cano, kodu duzenle.")
    sys.exit(1)

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

def ana_menu():
    m = types.InlineKeyboardMarkup(row_width=2)
    m.add(
        types.InlineKeyboardButton("📥 Dosya Yukle", callback_data="upload"),
        types.InlineKeyboardButton("🗑 Dosya Sil", callback_data="delete_file"),
    )
    m.add(
        types.InlineKeyboardButton("🛠 Kutuphane Kur", callback_data="install_lib"),
        types.InlineKeyboardButton("📝 Bot Olustur", callback_data="make_bot"),
    )
    m.add(
        types.InlineKeyboardButton("⛔ Botu Durdur", callback_data="stop_one"),
        types.InlineKeyboardButton("🟢 Botu Baslat", callback_data="start_one"),
    )
    m.add(
        types.InlineKeyboardButton("📂 Dosyalarim", callback_data="list_files"),
        types.InlineKeyboardButton("👨‍💻 Developer", callback_data="dev"),
    )
    return m

def banli_mi(uid):
    return uid in banned_users

def gelistirici_mi(uid):
    return uid == DEVELOPER_ID

@bot.message_handler(commands=["start"])
def start(message):
    if banli_mi(message.from_user.id):
        bot.reply_to(message, "❌ Banlandin cano.")
        return
    bot.send_message(
        message.chat.id,
        f"👋 Selam <b>{message.from_user.first_name}</b>, CLOWİN Bot Hosting'e hos geldin.\n\n"
        f"⚜️ Dev : {DEVELOPER_USERNAME}\n"
        f"⚜️ Kanal : {KANAL}\n\n"
        f"🔽 Asagidaki butonlarla botlarini yonet:",
        reply_markup=ana_menu(),
    )

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    uid = call.from_user.id
    chat_id = call.message.chat.id
    if banli_mi(uid):
        bot.answer_callback_query(call.id, "Banlisin cano.")
        return
    data = call.data

    if data == "upload":
        bot.edit_message_text("📤 Bir .py dosyasi gonder, kaydedip calistiririm:", chat_id, call.message.id)

    elif data == "delete_file":
        msg = bot.edit_message_text("🗑 Silmek istedigin dosya adini yaz:", chat_id, call.message.id)
        bot.register_next_step_handler(msg, dosya_sil_adim)

    elif data == "install_lib":
        msg = bot.edit_message_text("📦 Kurmak istedigin kutuphane adini yaz (orn: requests):", chat_id, call.message.id)
        bot.register_next_step_handler(msg, kutuphane_kur_adim)

    elif data == "make_bot":
        msg = bot.edit_message_text("✏️ Bot kodunu <code>.py</code> olarak gonder:", chat_id, call.message.id)
        bot.register_next_step_handler(msg, bot_olustur_adim)

    elif data == "stop_one":
        msg = bot.edit_message_text("⛔ Durdurmak istedigin bot adini yaz:", chat_id, call.message.id)
        bot.register_next_step_handler(msg, durdur_adim)

    elif data == "start_one":
        msg = bot.edit_message_text("🟢 Baslatmak istedigin bot adini yaz:", chat_id, call.message.id)
        bot.register_next_step_handler(msg, baslat_adim)

    elif data == "list_files":
        dosyalar = [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith(".py")]
        if not dosyalar:
            bot.edit_message_text("📂 Hic dosya yok cano.", chat_id, call.message.id, reply_markup=ana_menu())
            return
        msg = "📋 Dosyalarin:\n\n"
        for f in dosyalar:
            durum = "🟢 Calisiyor" if f in running_processes else "🔴 Durdu"
            boyut = os.path.getsize(os.path.join(UPLOAD_FOLDER, f)) // 1024
            msg += f"• <b>{f}</b> ({boyut} KB) — {durum}\n"
        bot.edit_message_text(msg, chat_id, call.message.id, reply_markup=ana_menu())

    elif data == "dev":
        bot.edit_message_text(
            f"👨‍💻 Developer : {DEVELOPER_USERNAME}\n"
            f"⚜️ Kanal : {KANAL}\n"
            f"🔗 {KANAL_LINK}",
            chat_id, call.message.id, reply_markup=ana_menu()
        )

    elif data.startswith("confirm_delete_"):
        dosya = data.replace("confirm_delete_", "")
        yol = os.path.join(UPLOAD_FOLDER, dosya)
        with kilit:
            if dosya in running_processes:
                running_processes[dosya].terminate()
                del running_processes[dosya]
        if os.path.exists(yol):
            os.remove(yol)
            bot.edit_message_text(f"🗑 Silindi: {dosya}", chat_id, call.message.id, reply_markup=ana_menu())
        else:
            bot.edit_message_text("❌ Dosya yok.", chat_id, call.message.id, reply_markup=ana_menu())

    elif data.startswith("dev_delete_"):
        if not gelistirici_mi(uid):
            bot.answer_callback_query(call.id, "Yetkin yok.")
            return
        parcalar = data.split("_")
        dosya = parcalar[2]
        hedef_uid = int(parcalar[3])
        yol = os.path.join(UPLOAD_FOLDER, dosya)
        with kilit:
            if dosya in running_processes:
                running_processes[dosya].terminate()
                del running_processes[dosya]
        if os.path.exists(yol):
            os.remove(yol)
            bot.edit_message_text(f"🗑 Silindi: {dosya}", chat_id, call.message.id)
            try:
                bot.send_message(hedef_uid, f"❌ Dosyan silindi: {dosya}")
            except:
                pass

    elif data.startswith("dev_ban_"):
        if not gelistirici_mi(uid):
            bot.answer_callback_query(call.id, "Yetkin yok.")
            return
        hedef_uid = int(data.split("_")[2])
        banned_users.add(hedef_uid)
        bot.edit_message_text(f"⛔ Banlandi: {hedef_uid}", chat_id, call.message.id)
        try:
            bot.send_message(hedef_uid, "❌ Developer tarafindan banlandin.")
        except:
            pass

    elif data.startswith("dev_stop_"):
        if not gelistirici_mi(uid):
            bot.answer_callback_query(call.id, "Yetkin yok.")
            return
        dosya = data.split("_")[2]
        with kilit:
            if dosya in running_processes:
                running_processes[dosya].terminate()
                del running_processes[dosya]
                bot.edit_message_text(f"⛔ Durduruldu: {dosya}", chat_id, call.message.id)
                return
        bot.answer_callback_query(call.id, "Bot calismiyor.")

def dosya_sil_adim(message):
    dosya = message.text.strip()
    yol = os.path.join(UPLOAD_FOLDER, dosya)
    if not os.path.exists(yol):
        bot.reply_to(message, "❌ Dosya yok.")
        return
    boyut = os.path.getsize(yol) // 1024
    durum = "🟢 Calisiyor" if dosya in running_processes else "🔴 Durdu"
    onay = types.InlineKeyboardMarkup()
    onay.add(types.InlineKeyboardButton("✅ Onayla", callback_data=f"confirm_delete_{dosya}"))
    onay.add(types.InlineKeyboardButton("❌ Iptal", callback_data="list_files"))
    bot.reply_to(message, f"📂 <b>{dosya}</b>\nBoyut: {boyut} KB\nDurum: {durum}\n\nSilmek istiyor musun?", reply_markup=onay)

def kutuphane_kur_adim(message):
    lib = message.text.strip()
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", lib])
        bot.reply_to(message, f"📦 Kuruldu: {lib}")
    except Exception as e:
        bot.reply_to(message, f"⚠️ Kurulamadi:\n{e}")

def bot_olustur_adim(message):
    kod = message.text
    dosya = f"clowin_bot_{int(time.time())}.py"
    yol = os.path.join(UPLOAD_FOLDER, dosya)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(kod)
    msg = bot.reply_to(message, "⏳ Baslatiliyor...")
    for i in range(1, 6):
        bot.edit_message_text(f"⏳ Baslatiliyor {i*20}%", message.chat.id, msg.id)
        time.sleep(0.4)
    p = subprocess.Popen([sys.executable, yol])
    running_processes[dosya] = p
    bot.edit_message_text(f"✅ Olusturuldu ve baslatildi: {dosya}", message.chat.id, msg.id, reply_markup=ana_menu())

def durdur_adim(message):
    dosya = message.text.strip()
    with kilit:
        if dosya in running_processes:
            running_processes[dosya].terminate()
            del running_processes[dosya]
            bot.reply_to(message, f"⛔ Durduruldu: {dosya}")
            return
    bot.reply_to(message, "❌ Bot calismiyor.")

def baslat_adim(message):
    dosya = message.text.strip()
    yol = os.path.join(UPLOAD_FOLDER, dosya)
    if not os.path.exists(yol):
        bot.reply_to(message, "❌ Dosya yok.")
        return
    with kilit:
        if dosya in running_processes:
            bot.reply_to(message, "⚠️ Zaten calisiyor.")
            return
    p = subprocess.Popen([sys.executable, yol])
    running_processes[dosya] = p
    bot.reply_to(message, f"🟢 Baslatildi: {dosya}")

@bot.message_handler(content_types=["document"])
def dosya_geldi(message):
    if banli_mi(message.from_user.id):
        bot.reply_to(message, "❌ Banlisin.")
        return
    doc = message.document
    if not doc.file_name.endswith(".py"):
        bot.reply_to(message, "❌ Sadece .py dosyasi kabul ediyorum.")
        return
    bilgi = bot.get_file(doc.file_id)
    yol = os.path.join(UPLOAD_FOLDER, doc.file_name)
    indirilen = bot.download_file(bilgi.file_path)
    with open(yol, "wb") as f:
        f.write(indirilen)
    bot.reply_to(message, f"📁 Yuklendi: {doc.file_name}")
    with kilit:
        if doc.file_name in running_processes:
            running_processes[doc.file_name].terminate()
            del running_processes[doc.file_name]
    p = subprocess.Popen([sys.executable, yol])
    running_processes[doc.file_name] = p
    bot.reply_to(message, f"✅ Calistirildi: {doc.file_name}")
    if message.from_user.id != DEVELOPER_ID and DEVELOPER_ID:
        butonlar = types.InlineKeyboardMarkup()
        butonlar.add(
            types.InlineKeyboardButton("🗑 Sil", callback_data=f"dev_delete_{doc.file_name}_{message.from_user.id}"),
            types.InlineKeyboardButton("⛔ Banla", callback_data=f"dev_ban_{message.from_user.id}"),
            types.InlineKeyboardButton("⛔ Durdur", callback_data=f"dev_stop_{doc.file_name}")
        )
        boyut = os.path.getsize(yol) // 1024
        try:
            bot.send_message(
                DEVELOPER_ID,
                f"📤 Yeni dosya yuklendi\n\n"
                f"• Ad: {doc.file_name}\n"
                f"• Boyut: {boyut} KB\n"
                f"• User: @{message.from_user.username or message.from_user.first_name}\n"
                f"• ID: {message.from_user.id}",
                reply_markup=butonlar
            )
        except:
            pass

print("🚀 CLOWİN Bot Hosting calisiyor...")
# --- Render Web Service portu ---
import http.server, socketserver

def _run_health():
    port = int(os.environ.get("PORT", "8080"))
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        def log_message(self, *a): pass
    with socketserver.TCPServer(("0.0.0.0", port), H) as s:
        s.serve_forever()

threading.Thread(target=_run_health, daemon=True).start()# --- Render Web Service portu ---
import http.server, socketserver

def _run_health():
    port = int(os.environ.get("PORT", "8080"))
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        def log_message(self, *a): pass
    with socketserver.TCPServer(("0.0.0.0", port), H) as s:
        s.serve_forever()

threading.Thread(target=_run_health, daemon=True).start()
bot.infinity_polling()
