# language: Python, file: ClowiN VDS.py
# Build: pip install pyTelegramBotAPI
# Start: python "ClowiN VDS.py"

import os, sys, time, subprocess, threading, socketserver, http.server, urllib.request

try:
    import telebot
    from telebot import types
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pyTelegramBotAPI"], check=False)
    import telebot
    from telebot import types

TOKEN = os.environ.get("TOKEN", "")
DEV_ID = int(os.environ.get("DEVELOPER_ID", "8564682967"))
DEV_USER = "@ClowiNBiG"
KANAL = "@onorj"
KANAL_LINK = "https://t.me/onorj"
ALT_PHONE = os.environ.get("ALT_PHONE", "")
ALT_TOKEN = os.environ.get("ALT_BOT_TOKEN", "")
FOLDER = "ClowiN_files"
os.makedirs(FOLDER, exist_ok=True)

procs = {}
kilit = threading.Lock()

if not TOKEN:
    sys.exit("TOKEN yok")


def health():
    port = int(os.environ.get("PORT", "8080"))

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")

        def log_message(self, *a):
            pass

    class S(socketserver.ThreadingTCPServer):
        allow_reuse_address = True

    S(("0.0.0.0", port), H).serve_forever()


threading.Thread(target=health, daemon=True).start()


def clean_token(tok):
    if ":" not in tok:
        return
    try:
        urllib.request.urlopen("https://api.telegram.org/bot" + tok + "/deleteWebhook?drop_pending_updates=true", timeout=10).read()
        urllib.request.urlopen("https://api.telegram.org/bot" + tok + "/getUpdates?timeout=0&limit=1", timeout=10).read()
    except Exception:
        pass


clean_token(TOKEN)
bot = telebot.TeleBot(TOKEN, parse_mode="HTML", threaded=False)

# =========================================================================
# SITECODE: Alt botlarin icindeki TUM thread acma / input / kutuphane
# cagrilarini kisitlayan merkezi yama.
# =========================================================================
SITE_CODE = (
    "import os, sys, builtins, asyncio, concurrent.futures, threading\n"
    "\n"
    "# 1) ThreadPoolExecutor / asyncio executor: max_workers=1'e zorla\n"
    "try:\n"
    "    _orig_tpe_init = concurrent.futures.ThreadPoolExecutor.__init__\n"
    "    def _tpe_init(self, max_workers=None, *a, **kw):\n"
    "        return _orig_tpe_init(self, max_workers=1, *a, **kw)\n"
    "    concurrent.futures.ThreadPoolExecutor.__init__ = _tpe_init\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "# 2) asyncio.to_thread / run_in_executor: executor kullanma, dogrudan cagir\n"
    "try:\n"
    "    async def _no_thread(fn, *a, **kw):\n"
    "        return fn(*a, **kw)\n"
    "    asyncio.to_thread = _no_thread\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "# 3) telebot: threaded=False + num_threads=1\n"
    "try:\n"
    "    import telebot\n"
    "    _tb_orig = telebot.TeleBot.__init__\n"
    "    def _tb_patch(self, t, *a, **k):\n"
    "        k['threaded'] = False\n"
    "        k['num_threads'] = 1\n"
    "        return _tb_orig(self, t, *a, **k)\n"
    "    telebot.TeleBot.__init__ = _tb_patch\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "# 4) python-telegram-bot (v13 + v20+): concurrent_updates=False, worker=1\n"
    "try:\n"
    "    import telegram\n"
    "    import telegram.ext as _te\n"
    "    if hasattr(_te, 'Application'):\n"
    "        _app_orig = _te.Application.__init__\n"
    "        def _app_patch(self, *a, **k):\n"
    "            k['concurrent_updates'] = False\n"
    "            return _app_orig(self, *a, **k)\n"
    "        _te.Application.__init__ = _app_patch\n"
    "    if hasattr(_te, 'Updater'):\n"
    "        _upd_orig = _te.Updater.__init__\n"
    "        def _upd_patch(self, *a, **k):\n"
    "            k.setdefault('workers', 1)\n"
    "            return _upd_orig(self, *a, **k)\n"
    "        _te.Updater.__init__ = _upd_patch\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "# 5) aiogram: Dispatcher worker thread'lerini 1'e cek\n"
    "try:\n"
    "    import aiogram\n"
    "    from aiogram import Dispatcher\n"
    "    _dp_orig = Dispatcher.__init__\n"
    "    def _dp_patch(self, *a, **k):\n"
    "        return _dp_orig(self, *a, **k)\n"
    "    # aiogram zaten tek loop, ek thread acmaz; sadece import tetikle\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "# 6) telethon: input() sormadan otomatik token/phone + start()\n"
    "try:\n"
    "    _p = os.environ.get('ALT_PHONE', '')\n"
    "    _t = os.environ.get('ALT_BOT_TOKEN', '')\n"
    "    _c = os.environ.get('ALT_TG_CODE', '')\n"
    "    _pw = os.environ.get('ALT_TG_PASS', '')\n"
    "    def _in(prompt=''):\n"
    "        p = (prompt or '').lower()\n"
    "        if 'phone' in p or 'token' in p:\n"
    "            return _t or _p\n"
    "        if 'code' in p:\n"
    "            return _c\n"
    "        if 'password' in p:\n"
    "            return _pw\n"
    "        return ''\n"
    "    builtins.input = _in\n"
    "    import telethon\n"
    "    _ts_orig = telethon.TelegramClient.start\n"
    "    async def _ts_patch(self, phone=None, bot_token=None, *a, **kw):\n"
    "        if phone is None and not bot_token:\n"
    "            if os.environ.get('ALT_BOT_TOKEN'):\n"
    "                bot_token = os.environ['ALT_BOT_TOKEN']\n"
    "            elif os.environ.get('ALT_PHONE'):\n"
    "                phone = os.environ['ALT_PHONE']\n"
    "        return await _ts_orig(self, phone=phone, bot_token=bot_token, *a, **kw)\n"
    "    telethon.TelegramClient.start = _ts_patch\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "# 7) asyncio.get_event_loop: loop yoksa sessizce yeni loop ac\n"
    "try:\n"
    "    _gl_orig = asyncio.get_event_loop\n"
    "    def _gl_patch(*a, **kw):\n"
    "        try:\n"
    "            return _gl_orig(*a, **kw)\n"
    "        except Exception:\n"
    "            loop = asyncio.new_event_loop()\n"
    "            asyncio.set_event_loop(loop)\n"
    "            return loop\n"
    "    asyncio.get_event_loop = _gl_patch\n"
    "except Exception:\n"
    "    pass\n"
    "\n"
    "# 8) threading.Thread.start(): limit asimi yerine sessizce calistir\n"
    "try:\n"
    "    _th_orig_start = threading.Thread.start\n"
    "    def _th_patch(self):\n"
    "        try:\n"
    "            return _th_orig_start(self)\n"
    "        except RuntimeError as e:\n"
    "            if 'start new thread' in str(e):\n"
    "                # thread acilamadi -> hedefi ayni thread'de senkron calistir\n"
    "                try:\n"
    "                    self.run()\n"
    "                except Exception:\n"
    "                    pass\n"
    "                return None\n"
    "            raise\n"
    "    threading.Thread.start = _th_patch\n"
    "except Exception:\n"
    "    pass\n"
)


def write_site(folder):
    try:
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "sitecustomize.py"), "w", encoding="utf-8") as f:
            f.write(SITE_CODE)
    except Exception:
        pass


def kill_proc(name):
    with kilit:
        p = procs.pop(name, None)
        if not p:
            return False
        p.terminate()
        try:
            p.wait(timeout=4)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
        return True


def kill_all():
    for n in list(procs.keys()):
        kill_proc(n)
    subprocess.run(["pkill", "-9", "-f", FOLDER], check=False)
    subprocess.run(["pkill", "-9", "-f", "clowinbigdata"], check=False)


def find_token(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if "TOKEN" in line.upper() and "=" in line and ":" in line:
                    val = line.split("=", 1)[1].strip().strip(",").strip().strip('"').strip("'")
                    if ":" in val and len(val) > 20:
                        return val
    except Exception:
        pass
    return ""


def start_bot(path, chat_id=None):
    if not os.path.isabs(path):
        if os.path.exists(path):
            path = os.path.abspath(path)
        else:
            path = os.path.abspath(os.path.join(os.path.abspath("."), FOLDER, os.path.basename(path)))
    base = os.path.dirname(path)
    for d in [base, os.path.abspath("."), os.path.abspath(FOLDER)]:
        write_site(d)
    alt_tok = find_token(path)
    if alt_tok:
        clean_token(alt_tok)
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env["MALLOC_ARENA_MAX"] = "2"
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    env["ALT_PHONE"] = ALT_PHONE
    env["ALT_BOT_TOKEN"] = ALT_TOKEN
    env["PYTHONPATH"] = base + os.pathsep + os.path.abspath(".") + os.pathsep + env.get("PYTHONPATH", "")
    log = open(path + ".log", "ab")
    p = subprocess.Popen([sys.executable, path], stdout=log, stderr=subprocess.STDOUT, env=env, cwd=os.path.abspath("."), close_fds=True)
    time.sleep(1.3)
    if p.poll() is not None and chat_id:
        try:
            with open(path + ".log", "r", encoding="utf-8", errors="replace") as f:
                txt = "\n".join(f.read().strip().splitlines()[-5:])
            bot.send_message(chat_id, "⚠️ " + os.path.basename(path) + " çöktü:\n<pre>" + txt[:3000] + "</pre>")
        except Exception:
            pass
    return p


def menu():
    m = types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton("📥 Dosya Yükle", callback_data="up"), types.InlineKeyboardButton("🗑 Dosya Sil", callback_data="del"))
    m.add(types.InlineKeyboardButton("🛠 Kütüphane Kur", callback_data="lib"), types.InlineKeyboardButton("📝 Bot Oluştur", callback_data="mk"))
    m.add(types.InlineKeyboardButton("⛔ Durdur", callback_data="stop1"), types.InlineKeyboardButton("🟢 Başlat", callback_data="start1"))
    m.add(types.InlineKeyboardButton("🔌 Botu Kapat", callback_data="exit"), types.InlineKeyboardButton("🛑 Hepsini Durdur", callback_data="stopall"))
    m.add(types.InlineKeyboardButton("📂 Dosyalarım", callback_data="ls"), types.InlineKeyboardButton("👨‍💻 Developer", callback_data="dev"))
    return m


@bot.message_handler(commands=["start"])
def cmd_start(m):
    bot.send_message(m.chat.id, "👋 Selam <b>" + m.from_user.first_name + "</b>\n\n⚜️ Dev: " + DEV_USER + "\n⚜️ Kanal: " + KANAL, reply_markup=menu())


@bot.callback_query_handler(func=lambda c: True)
def cb(c):
    cid = c.message.chat.id
    mid = c.message.id
    d = c.data
    if d == "up":
        bot.edit_message_text("📤 .py dosyası gönder:", cid, mid)
    elif d == "del":
        msg = bot.edit_message_text("🗑 Silinecek dosya adı:", cid, mid)
        bot.register_next_step_handler(msg, step_del)
    elif d == "lib":
        msg = bot.edit_message_text("📦 Kütüphane adı:", cid, mid)
        bot.register_next_step_handler(msg, step_lib)
    elif d == "mk":
        msg = bot.edit_message_text("✏️ Bot kodunu .py olarak gönder:", cid, mid)
        bot.register_next_step_handler(msg, step_mk)
    elif d == "stop1":
        msg = bot.edit_message_text("⛔ Durdurulacak bot adı:", cid, mid)
        bot.register_next_step_handler(msg, step_stop)
    elif d == "start1":
        msg = bot.edit_message_text("🟢 Başlatılacak bot adı:", cid, mid)
        bot.register_next_step_handler(msg, step_start)
    elif d == "stopall":
        kill_all()
        bot.edit_message_text("🛑 Hepsi durduruldu.", cid, mid, reply_markup=menu())
    elif d == "exit":
        kill_all()
        bot.edit_message_text("🔌 Kapatılıyor...", cid, mid)
        time.sleep(0.5)
        os._exit(0)
    elif d == "ls":
        files = [f for f in os.listdir(FOLDER) if f.endswith(".py")]
        txt = "📋 Dosyalar:\n" + ("\n".join("• " + f for f in files) if files else "(boş)")
        bot.edit_message_text(txt, cid, mid, reply_markup=menu())
    elif d == "dev":
        bot.edit_message_text("👨‍💻 " + DEV_USER + "\n⚜️ " + KANAL + "\n🔗 " + KANAL_LINK, cid, mid, reply_markup=menu())
    elif d.startswith("okdel_"):
        f = d[6:]
        kill_proc(f)
        try:
            os.remove(os.path.join(FOLDER, f))
        except Exception:
            pass
        bot.edit_message_text("🗑 Silindi: " + f, cid, mid, reply_markup=menu())
    elif d.startswith("devdel_"):
        parts = d.split("_")
        f = parts[1]
        u = int(parts[2])
        kill_proc(f)
        try:
            os.remove(os.path.join(FOLDER, f))
        except Exception:
            pass
        bot.edit_message_text("🗑 Silindi: " + f, cid, mid)


def step_del(m):
    f = m.text.strip()
    if not os.path.exists(os.path.join(FOLDER, f)):
        bot.reply_to(m, "❌ Dosya yok.")
        return
    k = types.InlineKeyboardMarkup()
    k.add(types.InlineKeyboardButton("✅ Onayla", callback_data="okdel_" + f))
    bot.reply_to(m, "Silinsin mi: " + f, reply_markup=k)


def step_lib(m):
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", m.text.strip()])
        bot.reply_to(m, "📦 Kuruldu.")
    except Exception as e:
        bot.reply_to(m, "⚠️ " + str(e))


def step_mk(m):
    f = "bot_" + str(int(time.time())) + ".py"
    p = os.path.join(FOLDER, f)
    with open(p, "w", encoding="utf-8") as fp:
        fp.write(m.text)
    pr = start_bot(p, m.chat.id)
    procs[f] = pr
    bot.reply_to(m, "✅ Başlatıldı: " + f)


def step_stop(m):
    f = m.text.strip()
    ok = kill_proc(f)
    bot.reply_to(m, "⛔ Durduruldu." if ok else "❌ Çalışmıyor.")


def step_start(m):
    f = m.text.strip()
    p = os.path.join(FOLDER, f)
    if not os.path.exists(p):
        bot.reply_to(m, "❌ Dosya yok.")
        return
    procs[f] = start_bot(p, m.chat.id)
    bot.reply_to(m, "🟢 Başlatıldı: " + f)


@bot.message_handler(content_types=["document"])
def on_doc(m):
    doc = m.document
    if not doc.file_name.endswith(".py"):
        bot.reply_to(m, "❌ Sadece .py")
        return
    info = bot.get_file(doc.file_id)
    p = os.path.abspath(os.path.join(FOLDER, doc.file_name))
    with open(p, "wb") as fp:
        fp.write(bot.download_file(info.file_path))
    kill_proc(doc.file_name)
    procs[doc.file_name] = start_bot(p, m.chat.id)
    bot.reply_to(m, "✅ Çalıştırıldı: " + doc.file_name)


print("🚀 CLOWİN Bot Hosting çalışıyor...")
bot.infinity_polling()
