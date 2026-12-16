import os, asyncio, json
from aiohttp import web
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# --- ENV ---
TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
if not TOKEN:
    print("XATO: BOT_TOKEN env da yo'q!")
    exit()

bot = Bot(TOKEN)
dp = Dispatcher()
DB_FILE = "/data/db.json" if os.path.exists("/data") else "db.json"

def load():
    try:
        with open(DB_FILE) as f:
            d = json.load(f)
            if isinstance(d.get("channels"), dict):
                new_list = []
                for uid, ch in d["channels"].items():
                    ch["owner"] = uid
                    new_list.append(ch)
                d["channels"] = new_list
            if "active" not in d: d["active"] = {}
            if "global_mandatory" not in d: d["global_mandatory"] = None
            return d
    except:
        return {"channels": [], "active": {}, "global_mandatory": None}

def save(d):
    try: os.makedirs(os.path.dirname(DB_FILE) or ".", exist_ok=True)
    except: pass
    with open(DB_FILE, "w") as f:
        json.dump(d, f, ensure_ascii=False)

db = load()

def get_my_channels(uid):
    return [c for c in db["channels"] if str(c.get("owner")) == str(uid)]

def get_active(uid):
    my = get_my_channels(uid)
    if not my: return None
    idx = db.get("active", {}).get(str(uid), 0)
    if idx >= len(my):
        idx = 0
        db["active"][str(uid)] = 0
        save(db)
    return my[idx]

def set_active(uid, idx):
    db.setdefault("active", {})[str(uid)] = idx
    save(db)

class States(StatesGroup):
    wait_channel = State()
    wait_mandatory = State()
    wait_global_mandatory = State()
    wait_broadcast = State()
    wait_custom_gift = State()

# --- KNOPKALAR ---
def start_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="➕ Kanalga Qo'shish")],
        [KeyboardButton(text="📖 Qanday O'ynash?")],
    ], resize_keyboard=True)

def admin_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="▶️ O'yinni Boshlash"), KeyboardButton(text="⏹️ O'yinni Tugash")],
        [KeyboardButton(text="📌 Majburiy Yoqish"), KeyboardButton(text="❌ Majburiy O'chirish")],
        [KeyboardButton(text="🏆 G'oliblar"), KeyboardButton(text="📊 Holat")],
        [KeyboardButton(text="📋 Mening Kanallarim"), KeyboardButton(text="➕ Yangi Kanal Qo'shish")],
    ], resize_keyboard=True)

def games_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🎰 Slot"), KeyboardButton(text="🎲 Kubik")],
        [KeyboardButton(text="🎯 Darts"), KeyboardButton(text="🎳 Bowling")],
        [KeyboardButton(text="🥅 Futbol"), KeyboardButton(text="🏀 Basketbol")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ], resize_keyboard=True)

def slot_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🎰 777"), KeyboardButton(text="🍇 Uzum")],
        [KeyboardButton(text="🍋 Limon"), KeyboardButton(text="BAR BAR")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ], resize_keyboard=True)

def dice_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="1️⃣"), KeyboardButton(text="2️⃣"), KeyboardButton(text="3️⃣")],
        [KeyboardButton(text="4️⃣"), KeyboardButton(text="5️⃣"), KeyboardButton(text="6️⃣")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ], resize_keyboard=True)

def gift_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="✏️ Boshqa Stars...")],
        [KeyboardButton(text="15 ⭐"), KeyboardButton(text="25 ⭐")],
        [KeyboardButton(text="50 ⭐"), KeyboardButton(text="100 ⭐")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ], resize_keyboard=True)

def glavni_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="📋 Kanallar")],
        [KeyboardButton(text="📌 Majburiy Hammaga"), KeyboardButton(text="📌 Majburiy Adminlarga")],
        [KeyboardButton(text="📌 Majburiy Obunachilarga")],
        [KeyboardButton(text="🗑️ Majburiylarni Ko'rish"), KeyboardButton(text="📢 Hammaga Xabar")],
        [KeyboardButton(text="🏆 Barcha G'oliblar"), KeyboardButton(text="⬅️ Orqaga")],
    ], resize_keyboard=True)

def my_channels_kb(uid):
    my = get_my_channels(uid)
    kb = []
    active = get_active(uid)
    for c in my:
        mark = "✅ " if c == active else ""
        kb.append([KeyboardButton(text=f"{mark}📺 {c['channel']}")])
    kb.append([KeyboardButton(text="⬅️ Orqaga")])
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

# --- /start ---
@dp.message(Command("start"))
async def start(m: types.Message):
    gm = db.get("global_mandatory")
    if gm:
        ch_name = gm["channel"] if isinstance(gm, dict) else gm
        mode = gm.get("mode", "all") if isinstance(gm, dict) else "all"
        is_admin = len(get_my_channels(m.from_user.id)) > 0
        need_check = False
        if mode == "all": need_check = True
        elif mode == "admins" and is_admin: need_check = True
        elif mode == "subs" and not is_admin: need_check = True
        if need_check:
            try:
                member = await bot.get_chat_member(ch_name, m.from_user.id)
                if member.status in ["left", "kicked"]:
                    await m.answer(f"❌ Avval obuna bo'l!\n\nKanal: {ch_name}\n\nObuna bo'lib, /start ni qayta bos!")
                    return
            except: pass
    if get_my_channels(m.from_user.id):
        await m.answer("👋 Qaytib kelding, Admin!", reply_markup=admin_kb())
        return
    await m.answer(
        "✨ Xush kelibsan! ✨\n\n🎮 Bu - CHIKER BOT!\n\nBu yerda sen o'z kanalingda qiziqarli O'YINLAR tashkil qila olasan!\n\n🎰 Slot • 🎲 Kubik • 🎯 Darts\n🎳 Bowling • 🥅 Futbol • 🏀 Basketbol\n\n🏆 G'oliblar - Stars Gift yutadi!\n📌 Odamlar kanalingga obuna bo'ladi!\n\nCheksiz kanal qo'sha olasan!",
        reply_markup=start_kb()
    )

@dp.message(F.text == "📖 Qanday O'ynash?")
async def how(m: types.Message):
    await m.answer(
        "📖 QANDAY O'YNASH?\n\n"
        "🎰 Slot - 777 tushsa G'olib!\n"
        "🎲 Kubik - Admin tanlagan son tushsa G'olib!\n"
        "🎯 Darts - 6 = Markazga urgan G'olib!\n"
        "🎳 Bowling - 6 = Hamma kegani yiqitgan G'olib!\n"
        "🥅 Futbol - 3,4,5 = Gol urgan G'olib!\n"
        "🏀 Basketbol - 4,5 = Savatga tushgan G'olib!"
    )

# --- KANAL QO'SHISH ---
@dp.message(F.text.in_(["➕ Kanalga Qo'shish", "➕ Yangi Kanal Qo'shish"]))
async def add_channel(m: types.Message):
    await m.answer(
        "1. Botni kanalingga qo'sh\n2. Admin qil\n3. Keyin Kanal username ni yoz: @uning_kanali",
        reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="✅ Qo'shdim")]], resize_keyboard=True)
    )

@dp.message(F.text == "✅ Qo'shdim")
async def added(m: types.Message, state: FSMContext):
    await m.answer("Kanal username ni yoz: @...")
    await state.set_state(States.wait_channel)

@dp.message(States.wait_channel)
async def save_channel(m: types.Message, state: FSMContext):
    ch = m.text.strip()
    uid = str(m.from_user.id)
    if not ch.startswith("@"):
        await m.answer("❌ @ bilan yoz! Masalan: @mening_kanalim")
        return
    for c in db["channels"]:
        if c["channel"].lower() == ch.lower() and str(c.get("owner")) == uid:
            await m.answer(f"Bu kanal allaqachon bor: {ch}", reply_markup=admin_kb())
            await state.clear()
            return
    new_ch = {"owner": uid, "channel": ch, "mandatory": [], "game": None, "win": None, "gift": None, "winners": []}
    db["channels"].append(new_ch)
    my = get_my_channels(uid)
    set_active(uid, len(my) - 1)
    save(db)
    await m.answer(f"✅ Kanal saqlandi!\nKanaling: {ch}\n\nJami kanaling: {len(my)} ta\nYana qo'sha olasan!", reply_markup=admin_kb())
    await state.clear()

@dp.message(F.text == "📋 Mening Kanallarim")
async def my_channels(m: types.Message):
    my = get_my_channels(m.from_user.id)
    if not my:
        await m.answer("Hali kanaling yo'q!", reply_markup=admin_kb())
        return
    await m.answer(f"📋 SENING KANALLARING: {len(my)} ta\nTanla - qaysi kanal bilan ishlaysan?", reply_markup=my_channels_kb(m.from_user.id))

@dp.message(F.text.startswith("📺 "))
async def select_channel(m: types.Message):
    target = m.text.replace("✅ ", "").replace("📺 ", "").strip()
    my = get_my_channels(m.from_user.id)
    for i, c in enumerate(my):
        if c["channel"] == target:
            set_active(m.from_user.id, i)
            await m.answer(f"✅ Tanlandi: {target}\nEndi shu kanal bilan ishlaysan!", reply_markup=admin_kb())
            return

@dp.message(F.text == "▶️ O'yinni Boshlash")
async def start_game(m: types.Message):
    if not get_active(m.from_user.id):
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb())
        return
    await m.answer(f"Aktiv kanal: {get_active(m.from_user.id)['channel']}\nQaysi o'yin?", reply_markup=games_kb())

@dp.message(F.text.in_(["🎰 Slot", "🎲 Kubik", "🎯 Darts", "🎳 Bowling", "🥅 Futbol", "🏀 Basketbol"]))
async def choose_game(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch:
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb())
        return
    game_map = {"🎰 Slot": "slot", "🎲 Kubik": "dice", "🎯 Darts": "darts", "🎳 Bowling": "bowling", "🥅 Futbol": "football", "🏀 Basketbol": "basketball"}
    game = game_map[m.text]
    ch["game"] = game
    save(db)
    if game == "slot":
        await m.answer("Nima tushsa G'olib?", reply_markup=slot_kb())
    elif game == "dice":
        await m.answer("Qaysi son G'olib bo'lsin?", reply_markup=dice_kb())
    elif game == "darts":
        ch["win"] = "6"; save(db)
        await m.answer("🎯 Darts tanlandi!\nG'olib: Faqat 6 - Markazga urgan!\n\nGift tanla:", reply_markup=gift_kb())
    elif game == "bowling":
        ch["win"] = "6"; save(db)
        await m.answer("🎳 Bowling tanlandi!\nG'olib: Faqat 6 - Hamma kegani yiqitgan!\n\nGift tanla:", reply_markup=gift_kb())
    elif game == "football":
        ch["win"] = "3,4,5"; save(db)
        await m.answer("🥅 Futbol tanlandi!\nG'olib: 3,4,5 - Gol urgan!\n\nGift tanla:", reply_markup=gift_kb())
    elif game == "basketball":
        ch["win"] = "4,5"; save(db)
        await m.answer("🏀 Basketbol tanlandi!\nG'olib: 4,5 - Savatga tushgan!\n\nGift tanla:", reply_markup=gift_kb())

@dp.message(F.text.in_(["🎰 777", "🍇 Uzum", "🍋 Limon", "BAR BAR"]))
async def set_slot_win(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch or ch.get("game") != "slot": return
    win_map = {"🎰 777": "777", "🍇 Uzum": "grape", "🍋 Limon": "lemon", "BAR BAR": "bar"}
    ch["win"] = win_map[m.text]
    save(db)
    await m.answer("Gift necha Stars bo'lsin?", reply_markup=gift_kb())

@dp.message(F.text.in_(["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]))
async def set_dice_win(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch or ch.get("game") != "dice": return
    ch["win"] = m.text[0]
    save(db)
    await m.answer("Gift necha Stars bo'lsin?", reply_markup=gift_kb())

@dp.message(F.text.in_(["15 ⭐", "25 ⭐", "50 ⭐", "100 ⭐"]))
async def set_gift(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch:
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb())
        return
    ch["gift"] = m.text.split()[0]
    save(db)
    emoji_map = {"slot":"🎰","dice":"🎲","darts":"🎯","bowling":"🎳","football":"🥅","basketball":"🏀"}
    em = emoji_map.get(ch["game"], "🎮")
    text = f"✅ O'YIN BOSHLANDI!\nKanal: {ch['channel']}\nO'yin: {em} {ch['game']}\nYutuq: {ch['win']} tushsa G'OLIB!\nSovrin: {ch['gift']} ⭐\nHamma {em} tashlasin!"
    await m.answer(text, reply_markup=admin_kb())
    try:
        await bot.send_message(ch["channel"], text)
    except Exception as e:
        await m.answer(f"Kanalga yuborilmadi: {e}\nBotni kanalga Admin qilganingni tekshir!")

@dp.message(F.text == "✏️ Boshqa Stars...")
async def custom_gift_ask(m: types.Message, state: FSMContext):
    ch = get_active(m.from_user.id)
    if not ch:
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb())
        return
    await m.answer("✏️ Necha Stars bo'lsin?\n\nFaqat son yoz! Masalan:\n1 - 1 ⭐\n2 - 2 ⭐\n7 - 7 ⭐\n1000 gacha yozsa bo'ladi!")
    await state.set_state(States.wait_custom_gift)

@dp.message(States.wait_custom_gift)
async def custom_gift_save(m: types.Message, state: FSMContext):
    ch = get_active(m.from_user.id)
    if not ch:
        await state.clear()
        return
    if not m.text.strip().isdigit():
        await m.answer("❌ Faqat son yoz! Masalan: 1")
        return
    gift = int(m.text.strip())
    if gift < 1 or gift > 1000:
        await m.answer("❌ 1 dan 1000 gacha yoz!")
        return
    ch["gift"] = str(gift)
    save(db)
    await state.clear()
    emoji_map = {"slot":"🎰","dice":"🎲","darts":"🎯","bowling":"🎳","football":"🥅","basketball":"🏀"}
    em = emoji_map.get(ch["game"], "🎮")
    text = f"✅ O'YIN BOSHLANDI!\nKanal: {ch['channel']}\nO'yin: {em} {ch['game']}\nYutuq: {ch['win']} tushsa G'OLIB!\nSovrin: {gift} ⭐\nHamma {em} tashlasin!"
    await m.answer(text, reply_markup=admin_kb())
    try:
        await bot.send_message(ch["channel"], text)
    except Exception as e:
        await m.answer(f"Kanalga yuborilmadi: {e}")

@dp.message(F.text == "⏹️ O'yinni Tugash")
async def stop_game(m: types.Message):
    ch = get_active(m.from_user.id)
    if ch:
        ch["game"] = None; save(db)
    await m.answer("🏁 O'yin tugadi!", reply_markup=admin_kb())

@dp.message(F.text == "📌 Majburiy Yoqish")
async def mand_on(m: types.Message, state: FSMContext):
    if not get_active(m.from_user.id):
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb()); return
    await m.answer(f"Aktiv kanal: {get_active(m.from_user.id)['channel']}\nMajburiy kanalni yoz: @...")
    await state.set_state(States.wait_mandatory)

@dp.message(States.wait_mandatory)
async def save_mand(m: types.Message, state: FSMContext):
    ch = get_active(m.from_user.id)
    if not ch:
        await state.clear(); return
    if m.text.strip() not in ch["mandatory"]:
        ch["mandatory"].append(m.text.strip())
    save(db)
    lst = "\n".join([f"{i+1}. {x}" for i,x in enumerate(ch["mandatory"])])
    await m.answer(f"✅ Qo'shildi!\nKanal: {ch['channel']}\nHozirgi majburiylar:\n{lst}", reply_markup=admin_kb())
    await state.clear()

@dp.message(F.text == "❌ Majburiy O'chirish")
async def mand_off(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch:
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb()); return
    mans = ch.get("mandatory", [])
    if not mans:
        await m.answer("Majburiy yo'q!", reply_markup=admin_kb()); return
    kb = [[KeyboardButton(text=f"❌ {x}")] for x in mans]
    kb.append([KeyboardButton(text="⬅️ Orqaga")])
    await m.answer("Qaysi birini o'chirasiz? Bos!", reply_markup=ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True))

@dp.message(F.text.startswith("❌ @"))
async def del_mand(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch: return
    target = m.text.replace("❌ ", "").strip()
    if target in ch["mandatory"]:
        ch["mandatory"].remove(target)
        save(db)
    await m.answer(f"❌ O'chirildi: {target}", reply_markup=admin_kb())

@dp.message(F.text == "🏆 G'oliblar")
async def winners(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch:
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb()); return
    w = ch.get("winners", [])
    if not w:
        await m.answer(f"Hali g'olib yo'q!\nKanal: {ch['channel']}"); return
    await m.answer(f"🏆 G'OLIBLAR - {ch['channel']}:\n" + "\n".join(w))

@dp.message(F.text == "📊 Holat")
async def status(m: types.Message):
    ch = get_active(m.from_user.id)
    if not ch:
        await m.answer("Avval kanal qo'sh!", reply_markup=admin_kb()); return
    mans = "\n".join([f"{i+1}. {x} ✅" for i,x in enumerate(ch.get("mandatory", []))]) or "Yo'q"
    my = get_my_channels(m.from_user.id)
    await m.answer(f"📊 HOLAT:\nAktiv Kanal: {ch.get('channel')}\nJami kanaling: {len(my)} ta\nO'yin: {ch.get('game')}\nYutuq: {ch.get('win')}\nSovrin: {ch.get('gift')} ⭐\nMajburiy:\n{mans}\nG'oliblar: {len(ch.get('winners', []))} ta")

@dp.message(F.text == "⬅️ Orqaga")
async def back(m: types.Message, state: FSMContext):
    await state.clear()
    if m.from_user.id == ADMIN_ID:
        await m.answer("Bosh menu", reply_markup=glavni_kb())
    else:
        await m.answer("Bosh menu", reply_markup=admin_kb())

# --- GLAVNI ADMIN ---
@dp.message(Command("admin"))
async def admin(m: types.Message):
    if m.from_user.id != ADMIN_ID:
        await m.answer("❌ Sen admin emassan!"); return
    await m.answer("👑 GLAVNI ADMIN", reply_markup=glavni_kb())

@dp.message(F.text == "📊 Statistika")
async def adm_stat(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    total_ch = len(db.get("channels", []))
    total_w = sum(len(c.get("winners", [])) for c in db.get("channels", []))
    total_owners = len(set(str(c.get("owner")) for c in db.get("channels", [])))
    gm = db.get("global_mandatory")
    gm_txt = "Yo'q"
    if gm:
        if isinstance(gm, dict): gm_txt = f"{gm.get('channel')} - {gm.get('mode')}"
        else: gm_txt = str(gm)
    await m.answer(f"📊 STATISTIKA:\n📋 Kanallar: {total_ch} ta\n👥 Adminlar: {total_owners} ta\n🏆 G'oliblar: {total_w} ta\n📌 Global Majburiy: {gm_txt}", reply_markup=glavni_kb())

@dp.message(F.text == "📋 Kanallar")
async def adm_channels(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    if not db["channels"]:
        await m.answer("Hali kanal yo'q!", reply_markup=glavni_kb()); return
    txt = "📋 BARCHA KANALLAR:\n\n"
    for i, c in enumerate(db["channels"], 1):
        mans = ", ".join(c.get("mandatory", [])) or "Yo'q"
        txt += f"{i}. {c['channel']}\n   👤 Admin: {c.get('owner')}\n   🎮 O'yin: {c.get('game') or 'Yo\'q'}\n   🏆 G'olib: {len(c.get('winners', []))}\n   📌 Majburiy: {mans}\n\n"
    await m.answer(txt, reply_markup=glavni_kb())

@dp.message(F.text.in_(["📌 Majburiy Hammaga", "📌 Majburiy Adminlarga", "📌 Majburiy Obunachilarga"]))
async def adm_mand_choose(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    mode_map = {"📌 Majburiy Hammaga": "all", "📌 Majburiy Adminlarga": "admins", "📌 Majburiy Obunachilarga": "subs"}
    await state.update_data(mode=mode_map[m.text])
    await m.answer("Majburiy kanalni yoz: @...")
    await state.set_state(States.wait_global_mandatory)

@dp.message(States.wait_global_mandatory)
async def save_gmand(m: types.Message, state: FSMContext):
    data = await state.get_data()
    mode = data.get("mode", "all")
    db["global_mandatory"] = {"channel": m.text.strip(), "mode": mode}
    save(db)
    names = {"all": "HAMMAGA", "admins": "FAQAT ADMINLARGA", "subs": "FAQAT OBUNACHILARGA"}
    await m.answer(f"✅ Qo'yildi!\nKanal: {m.text}\nTuri: {names[mode]}", reply_markup=glavni_kb())
    await state.clear()

@dp.message(F.text == "🗑️ Majburiylarni Ko'rish")
async def adm_all_mandatory(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    kb = []
    txt = "📌 HAMMA MAJBURIYLAR:\n\n"
    has = False
    for c in db.get("channels", []):
        for mand in c.get("mandatory", []):
            mand_name = mand if isinstance(mand, str) else mand.get("channel")
            txt += f"👤 Admin ID: {c.get('owner')}\n📺 Kanal: {c['channel']}\n📌 Majburiy: {mand_name}\n---\n"
            kb.append([KeyboardButton(text=f"🗑️ {c['channel']} | {mand_name}")])
            has = True
    gm = db.get("global_mandatory")
    if gm:
        gm_ch = gm["channel"] if isinstance(gm, dict) else gm
        gm_mode = gm.get("mode", "all") if isinstance(gm, dict) else "all"
        txt += f"\n🌍 GLOBAL:\nKanal: {gm_ch}\nTuri: {gm_mode}\n"
        kb.append([KeyboardButton(text=f"🗑️ GLOBAL | {gm_ch}")])
        has = True
    if not has:
        await m.answer("Hech kim majburiy qo'ymagan!", reply_markup=glavni_kb())
        return
    kb.append([KeyboardButton(text="⬅️ Orqaga")])
    await m.answer(txt, reply_markup=ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True))

@dp.message(F.text.startswith("🗑️ "))
async def adm_del_any(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    if "GLOBAL" in m.text:
        db["global_mandatory"] = None
        save(db)
        await m.answer("✅ Global majburiy o'chirildi!", reply_markup=glavni_kb())
        return
    try:
        parts = m.text.replace("🗑️ ", "").split(" | ")
        kanal = parts[0].strip()
        mand = parts[1].strip()
        for c in db.get("channels", []):
            if c["channel"] == kanal and mand in c.get("mandatory", []):
                c["mandatory"].remove(mand)
                save(db)
                await m.answer(f"✅ O'chirildi!\n📺 Kanal: {kanal}\n📌 Majburiy: {mand}\n👤 Admin: {c.get('owner')}", reply_markup=glavni_kb())
                return
    except:
        await m.answer("Xato!", reply_markup=glavni_kb())

@dp.message(F.text == "📢 Hammaga Xabar")
async def adm_broadcast_start(m: types.Message, state: FSMContext):
    if m.from_user.id != ADMIN_ID: return
    await m.answer("Hammaga yuboriladigan xabarni yoz:")
    await state.set_state(States.wait_broadcast)

@dp.message(States.wait_broadcast)
async def adm_broadcast_send(m: types.Message, state: FSMContext):
    owners = set(str(c.get("owner")) for c in db.get("channels", []))
    ok = 0
    for uid in owners:
        try:
            await bot.send_message(int(uid), f"📢 GLAVNI ADMIN DAN XABAR:\n\n{m.text}")
            ok += 1
        except: pass
    await m.answer(f"✅ {ok} ta admin ga yuborildi!", reply_markup=glavni_kb())
    await state.clear()

@dp.message(F.text == "🏆 Barcha G'oliblar")
async def adm_winners(m: types.Message):
    if m.from_user.id != ADMIN_ID: return
    txt = "🏆 BARCHA G'OLIBLAR:\n\n"
    has = False
    for c in db.get("channels", []):
        for w in c.get("winners", []):
            txt += f"{c['channel']} - {w}\n"
            has = True
    if not has: txt = "Hali g'olib yo'q!"
    await m.answer(txt, reply_markup=glavni_kb())

# --- O'YIN TEKSHIRISH ---
@dp.message(F.dice)
@dp.channel_post(F.dice)
async def check_dice(m: types.Message):
    if not m.from_user:
        return
    if m.from_user.username == "GroupAnonymousBot":
        await m.answer("❌ Anonim bilan o'ynab bo'lmaydi!")
        return
    for ch in db.get("channels", []):
        if not ch.get("game"): continue
        emoji = m.dice.emoji
        val = m.dice.value
        game = ch["game"]
        win = ch.get("win")
        is_win = False
        if game == "slot" and emoji == "🎰":
            if (win == "777" and val == 64) or (win == "bar" and val == 1) or (win == "grape" and val == 22) or (win == "lemon" and val == 11): is_win = True
        elif game == "dice" and emoji == "🎲":
            if str(val) == str(win): is_win = True
        elif game == "darts" and emoji == "🎯":
            if val == 6: is_win = True
        elif game == "bowling" and emoji == "🎳":
            if val == 6: is_win = True
        elif game == "football" and emoji == "🥅":
            if val in [3,4,5]: is_win = True
        elif game == "basketball" and emoji == "🏀":
            if val in [4,5]: is_win = True
        if is_win:
            username = f"@{m.from_user.username or m.from_user.id}"
            # 1 odam 1 marta yutadi!
            already = any(username in w for w in ch.get("winners", []))
            if already:
                await m.answer(f"❌ {username} sen allaqachon yutgansan!")
                return
            ch["winners"].append(f"{username} - {game} - {val} - {ch.get('gift')} ⭐")
            save(db)
            text = f"🏆 G'OLIB! {username}!\n\nKanal: {ch['channel']}\nO'yin: {game} - {val}\nSovrin: {ch.get('gift')} ⭐\n\nTabriklaymiz! 🎉"
            try:
                await bot.send_message(ch["channel"], text)
            except Exception as e:
                print(f"Kanalga yozilmadi: {e}")
            await m.answer(text)
            break

# --- POLLING + PORT ---
async def handle(request):
    return web.Response(text="Bot ishlayapti! ✅")

async def main():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", "10000"))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"Bot yoqildi! Port: {port}")
    await dp.start_polling(bot)
    
if __name__ == "__main__":
    asyncio.run(main())
