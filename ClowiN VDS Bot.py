# language: Python, file: ClowiN VDS.py — Render Free Web Service
# Start Command: python "ClowiN VDS.py"
# Build Command: pip install pyTelegramBotAPI telethon aiohttp requests

import os
import subprocess
import sys
import time
import threading
import http.server
import socketserver
import urllib.request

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

ALT_PHONE = os.environ.get("ALT_PHONE", "")
ALT_BOT_TOKEN = os.environ.get("ALT_BOT_TOKEN", "")
ALT_TG_CODE = os.environ.get("ALT_TG_CODE", "")
ALT_TG_PASS = os.environ.get("ALT_TG_PASS", "")

UPLOAD_FOLDER = "ClowiN_files"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

running_processes = {}
banned_users = set()
kilit = threading.Lock()

SITECUSTOMIZE_CODE = (
    "import os, sys, builtins, asyncio\n"
    "\n"
    "try:\n"
    "    import telebot\n"
    "    _orig_tb = telebot.TeleBot.__init__\n"
    "    def _tb(self, token, *a, **kw):\n"
    "        kw['threaded'] = False\n"
    "        kw['num_threads'] = 1\n"
    "        return _orig_tb(self, token, *a, **kw)\n"
    "    telebot.TeleBot.__init__ = _tb\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "try:\n"
    "    _phone = os.environ.get('ALT_PHONE', '')\n"
    "    _token = os.environ.get('ALT_BOT_TOKEN', '')\n"
    "    _code = os.environ.get('ALT_TG_CODE', '')\n"
    "    _pass = os.environ.get('ALT_TG_PASS', '')\n"
    "    def _safe_input(prompt=''):\n"
    "        p = (prompt or '').lower()\n"
    "        if 'phone' in p or 'token' in p:\n"
    "            return _token if _token else _phone\n"
    "        if 'code' in p:\n"
    "            return _code\n"
    "        if 'password' in p:\n"
    "            return _pass\n"
    "        return ''\n"
    "    builtins.input = _safe_input\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "try:\n"
    "    import telethon\n"
    "    _orig_start = telethon.TelegramClient.start\n"
    "    async def _patched_start(self, phone=None, bot_token=None, *a, **kw):\n"
    "        if phone is None and not bot_token:\n"
    "            if os.environ.get('ALT_BOT_TOKEN'):\n"
    "                bot_token = os.environ['ALT_BOT_TOKEN']\n"
    "            elif os.environ.get('ALT_PHONE'):\n"
    "                phone = os.environ['ALT_PHONE']\n"
    "        return await _orig_start(self, phone=phone, bot_token=bot_token, *a, **kw)\n"
    "    telethon.TelegramClient.start = _patched_start\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "try:\n"
    "    _orig_get_loop = asyncio.get_event_loop\n"
    "    def _safe_get_loop(*a, **kw):\n"
    "        try:\n"
    "            return _orig_get_loop(*a, **kw)\n"
    "        except Exception:\n"
    "            loop = asyncio.new_event_loop()\n"
    "            asyncio.set_event_loop(loop)\n"
    "            return loop\n"
    "    asyncio.get_event_loop = _safe_get_loop\n"
    "except Exception:\n"
    "    pass\n"
)

if not TOKEN or TOKEN == "TOKEN GIR CANO":
    print("TOKEN env degiskeni girilmemis.")
    sys.exit(1)


def webhook_temizle(tok):
    try:
        url = "https://api.telegram.org/bot" + tok + "/deleteWebhook?drop_pending_updates=true"
        urllib.request.urlopen(url, timeout=10).read()
        print("[webhook] temizlendi: " + tok[:10])
    except Exception as e:
        print("[webhook] hata: " + str(e))


def token_temizle_409(tok):
    if not tok or ":" not in tok:
        return
    try:
        urllib.request.urlopen(
            "https://api.telegram.org/bot" + tok + "/deleteWebhook?drop_pending_updates=true",
            timeout=10,
        ).read()
        urllib.request.urlopen(
            "https://api.telegram.org/bot" + tok + "/getUpdates?timeout=0&limit=1",
            timeout=10,
        ).read()
        print("[409 kalkan] token oturumu sifirlandi: " + tok[:10])
    except Exception:
        pass


def eski_alt_botlari_oldur():
    try:
        subprocess.run(["pkill", "-9", "-f", "clowinbigdata"], check=False)
        subprocess.run(["pkill", "-9", "-f", UPLOAD_FOLDER], check=False)
        print("[temizlik] eski alt botlar olduruldu")
    except Exception as e:
        print("[temizlik] hata: " + str(e))


def _run_health():
    port = int(os.environ.get("PORT", "8080"))

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")

        def log_message(self, *a):
            pass

    class ReusableTCPServer(socketserver.ThreadingTCPServer):
        allow_reuse_address = True

    with ReusableTCPServer(("0.0.0.0", port), H) as s:
        s.serve_forever()


threading.Thread(target=_run_health, daemon=True).start()

eski_alt_botlari_oldur()
webhook_temizle(TOKEN)
token_temizle_409(TOKEN)
bot = telebot.TeleBot(TOKEN, parse_mode="HTML", threaded=False)


def sitecustomize_birak(klasorler):
    for d in klasorler:
        try:
            os.makedirs(d, exist_ok=True)
            pth = os.path.join(d, "sitecustomize.py")
            with open(pth, "w", encoding="utf-8") as f:
                f.write(SITECUSTOMIZE_CODE)
        except Exception:
            pass


def token_bul_koddan(yol):
    # Regex yok: duz metin taramasi ile token ayikla
    try:
        with open(yol, "r", encoding="utf-8", errors="replace") as f:
            icerik = f.read()
        for satir in icerik.splitlines():
            if ":" not in satir:
                continue
            if "=" not in satir:
                continue
            sol, sag = satir.split("=", 1)
            sol_u = sol.upper()
            if "TOKEN" not in sol_u:
                continue
            sag = sag.strip().strip(",").strip()
            if (sag.startswith('"') and sag.endswith('"')) or (sag.startswith("'") and sag.endswith("'")):
                sag = sag[1:-1]
            if ":" in sag and len(sag) > 20:
                return sag
        return ""
    except Exception:
        return ""


def alt_bot_baslat(yol, chat_id=None):
    log_yol = yol + ".log"
    log = open(log_yol, "ab")

    bot_dir = os.path.dirname(os.path.abspath(yol))
    kok_dir = os.path.abspath(".")
    up_dir = os.path.abspath(UPLOAD_FOLDER)
    clowin_dir = os.path.abspath("clowinbigdata")

    hedefler = [bot_dir, kok_dir, up_dir, clowin_dir]
    if os.path.isdir(clowin_dir):
        for alt in os.listdir(clowin_dir):
            alt_yol = os.path.join(clowin_dir, alt)
            if os.path.isdir(alt_yol):
                hedefler.append(alt_yol)
                libs = os.path.join(alt_yol, ".libs")
                if os.path.isdir(libs):
                    hedefler.append(libs)
                    hedefler.append(os.path.join(libs, "telebot"))
                    hedefler.append(os.path.join(libs, "telethon"))
    p = bot_dir
    for _ in range(4):
        hedefler.append(p)
        p = os.path.dirname(p)

    sitecustomize_birak(hedefler)

    alt_tok = token_bul_koddan(yol)
    if alt_tok:
        token_temizle_409(alt_tok)

    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env["MALLOC_ARENA_MAX"] = "2"
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    env["ALT_PHONE"] = ALT_PHONE
    env["ALT_BOT_TOKEN"] = ALT_BOT_TOKEN
    env["ALT_TG_CODE"] = ALT_TG_CODE
    env["ALT_TG_PASS"] = ALT_TG_PASS

    yollar = [bot_dir, up_dir, kok_dir, clowin_dir]
    libs = os.path.join(bot_dir, ".libs")
    if os.path.isdir(libs):
        yollar.insert(0, libs)
    if env.get("PYTHONPATH"):
        yollar.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(yollar)

    proc = subprocess.Popen(
        [sys.executable, yol],
        stdout=log,
        stderr=subprocess.STDOUT,
        env=env,
        close_fds=True,
        cwd=bot_dir,
    )

    time.sleep(1.5)
    if proc.poll() is not None:
        try:
            with open(log_yol, "r", encoding="utf-8", errors="replace") as f:
                satirlar = f.read().strip().splitlines()[-8:]
            cikti = "\n".join(satirlar) or "(bos log)"
        except Exception as e:
            cikti = "(log okunamadi: " + str(e) + ")"
        print("[alt bot coktu] " + os.path.basename(yol) + "\n" + cikti)
        if chat_id:
            try:
                bot.send_message(
                    chat_id,
                    "⚠️ <b>" + os.path.basename(yol) + "</b> baslar baslamaz coktu:\n<pre>" + cikti[:3500] + "</pre>",
                )
            except Exception:
                pass
    return proc


def temizle_olu():
    with kilit:
        for dosya, proc in list(running_processes.items()):
            if proc.poll() is not None:
                del running_processes[dosya]


def surec_oldur(dosya):
    with kilit:
        proc = running_processes.get(dosya)
        if not proc:
            return False
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        except Exception:
            pass
        del running_processes[dosya]
        return True


def hepsini_durdur():
    temizle_olu()
    with kilit:
        for f, proc in list(running_processes.items()):
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
            running_processes.pop(f, None)
    try:
        subprocess.run(["pkill", "-9", "-f", UPLOAD_FOLDER], check=False)
        subprocess.run(["pkill", "-9", "-f", "clowinbigdata"], check=False)
    except Exception:
        pass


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
        types.InlineKeyboardButton("🔌 Botu Kapat", callback_data="shutdown_all"),
        types.InlineKeyboardButton("🛑 Hepsini Durdur", callback_data="stop_all"),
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
        "👋 Selam <b>" + message.from_user.first_name + "</b>, CLOWİN Bot Hosting'e hos geldin.\n\n"
        "⚜️ Dev : " + DEVELOPER_USERNAME + "\n"
        "⚜️ Kanal : " + KANAL + "\n\n"
        "🔽 Asagidaki butonlarla botlarini yonet:",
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

    elif data == "stop_all":
        hepsini_durdur()
        bot.edit_message_text("🛑 Tüm alt botlar durduruldu.", chat_id, call.message.id, reply_markup=ana_menu())

    elif data == "shutdown_all":
        hepsini_durdur()
        bot.edit_message_text("🔌 Bot kapatiliyor...", chat_id, call.message.id)
        time.sleep(0.5)
        os._exit(0)

    elif data == "list_files":
        temizle_olu()
        dosyalar = [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith(".py")]
        if not dosyalar:
            bot.edit_message_text("📂 Hic dosya yok cano.", chat_id, call.message.id, reply_markup=ana_menu())
            return
        msg = "📋 Dosyalarin:\n\n"
        for f in dosyalar:
            durum = "🟢 Calisiyor" if f in running_processes else "🔴 Durdu"
            boyut = os.path.getsize(os.path.join(UPLOAD_FOLDER, f)) // 1024
            msg += "• <b>" + f + "</b> (" + str(boyut) + " KB) — " + durum + "\n"
        msg += "\n🤖 Aktif bot: " + str(len(running_processes))
        bot.edit_message_text(msg, chat_id, call.message.id, reply_markup=ana_menu())

    elif data == "dev":
        bot.edit_message_text(
            "👨‍💻 Developer : " + DEVELOPER_USERNAME + "\n"
            "⚜️ Kanal : " + KANAL + "\n"
            "🔗 " + KANAL_LINK,
            chat_id, call.message.id, reply_markup=ana_menu()
        )

    elif data.startswith("confirm_delete_"):
        dosya = data.replace("confirm_delete_", "")
        yol = os.path.join(UPLOAD_FOLDER, dosya)
        surec_oldur(dosya)
        if os.path.exists(yol):
            os.remove(yol)
            bot.edit_message_text("🗑 Silindi: " + dosya, chat_id, call.message.id, reply_markup=ana_menu())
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
        surec_oldur(dosya)
        if os.path.exists(yol):
            os.remove(yol)
            bot.edit_message_text("🗑 Silindi: " + dosya, chat_id, call.message.id)
            try:
                bot.send_message(hedef_uid, "❌ Dosyan silindi: " + dosya)
            except Exception:
                pass

    elif data.startswith("dev_ban_"):
        if not gelistirici_mi(uid):
            bot.answer_callback_query(call.id, "Yetkin yok.")
            return
        hedef_uid = int(data.split("_")[2])
        banned_users.add(hedef_uid)
        bot.edit_message_text("⛔ Banlandi: " + str(hedef_uid), chat_id, call.message.id)
        try:
            bot.send_message(hedef_uid, "❌ Developer tarafindan banlandin.")
        except Exception:
            pass

    elif data.startswith("dev_stop_"):
        if not gelistirici_mi(uid):
            bot.answer_callback_query(call.id, "Yetkin yok.")
            return
        dosya = data.split("_")[2]
        if surec_oldur(dosya):
            bot.edit_message_text("⛔ Durduruldu: " + dosya, chat_id, call.message.id)
        else:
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
    onay.add(types.InlineKeyboardButton("✅ Onayla", callback_data="confirm_delete_" + dosya))
    onay.add(types.InlineKeyboardButton("❌ Iptal", callback_data="list_files"))
    bot.reply_to(message, "📂 <b>" + dosya + "</b>\nBoyut: " + str(boyut) + " KB\nDurum: " + durum + "\n\nSilmek istiyor musun?", reply_markup=onay)


def kutuphane_kur_adim(message):
    lib = message.text.strip()
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", lib])
        bot.reply_to(message, "📦 Kuruldu: " + lib)
    except Exception as e:
        bot.reply_to(message, "⚠️ Kurulamadi:\n" + str(e))


def bot_olustur_adim(message):
    temizle_olu()
    kod = message.text
    if len(kod) > 3800:
        bot.reply_to(message, "⚠️ Kod cok uzun (Telegram limiti). Dosya olarak gonder.")
        return
    dosya = "clowin_bot_" + str(int(time.time())) + ".py"
    yol = os.path.join(UPLOAD_FOLDER, dosya)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(kod)
    msg = bot.reply_to(message, "⏳ Baslatiliyor...")
    for i in range(1, 6):
        bot.edit_message_text("⏳ Baslatiliyor " + str(i * 20) + "%", message.chat.id, msg.id)
        time.sleep(0.4)
    proc = alt_bot_baslat(yol, message.chat.id)
    running_processes[dosya] = proc
    if proc.poll() is None:
        bot.edit_message_text(
            "✅ Olusturuldu ve baslatildi: " + dosya + " (" + str(len(running_processes)) + " aktif)",
            message.chat.id, msg.id, reply_markup=ana_menu()
        )
    else:
        bot.edit_message_text(
            "❌ Baslatilamadi (coktu): " + dosya + " — log yukarida",
            message.chat.id, msg.id, reply_markup=ana_menu()
        )


def durdur_adim(message):
    dosya = message.text.strip()
    if surec_oldur(dosya):
        bot.reply_to(message, "⛔ Durduruldu: " + dosya)
        return
    bot.reply_to(message, "❌ Bot calismiyor.")


def baslat_adim(message):
    temizle_olu()
    dosya = message.text.strip()
    yol = os.path.join(UPLOAD_FOLDER, dosya)
    if not os.path.exists(yol):
        bot.reply_to(message, "❌ Dosya yok.")
        return
    if dosya in running_processes:
        bot.reply_to(message, "⚠️ Zaten calisiyor.")
        return
    proc = alt_bot_baslat(yol, message.chat.id)
    running_processes[dosya] = proc
    if proc.poll() is None:
        bot.reply_to(message, "🟢 Baslatildi: " + dosya + " (" + str(len(running_processes)) + " aktif)")
    else:
        bot.reply_to(message, "❌ Baslatilamadi (coktu): " + dosya + " — log yukarida")


@bot.message_handler(content_types=["document"])
def dosya_geldi(message):
    if banli_mi(message.from_user.id):
        bot.reply_to(message, "❌ Banlisin.")
        return
    doc = message.document
    if not doc.file_name.endswith(".py"):
        bot.reply_to(message, "❌ Sadece .py dosyasi kabul ediyorum.")
        return
    temizle_olu()
    bilgi = bot.get_file(doc.file_id)
    yol = os.path.join(UPLOAD_FOLDER, doc.file_name)
    indirilen = bot.download_file(bilgi.file_path)
    with open(yol, "wb") as f:
        f.write(indirilen)
    bot.reply_to(message, "📁 Yuklendi: " + doc.file_name)
    surec_oldur(doc.file_name)
    proc = alt_bot_baslat(yol, message.chat.id)
    running_processes[doc.file_name] = proc
    if proc.poll() is None:
        bot.reply_to(message, "✅ Calistirildi: " + doc.file_name + " (" + str(len(running_processes)) + " aktif)")
    else
