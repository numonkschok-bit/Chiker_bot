import os, asyncio, json
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiohttp import web

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
PORT = int(os.getenv("PORT", "10000"))

bot = Bot(TOKEN)
dp = Dispatcher()

DB_FILE = "db.json"
def load():
    try:
        with open(DB_FILE) as f: return json.load(f)
    except: return {"channels": {}, "global_mandatory": None, "global_type": None}
def save(d):
    with open(DB_FILE, "w") as f: json.dump(d, f)
db = load()

class States(StatesGroup):
    wait_channel = State()
    wait_mandatory = State()

# --- KEYBOARD KNOPKALAR ---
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
    ], resize_keyboard=True)

def games_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🎰 Slot"), KeyboardButton(text="🎲 Kubik")],
        [KeyboardButton(text="🎯 Darts"), KeyboardButton(text="🎳 Bowling")],
        [KeyboardButton(text="🥅 Futbol")],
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
        [KeyboardButton(text="15 ⭐"), KeyboardButton(text="25 ⭐")],
        [KeyboardButton(text="50 ⭐"), KeyboardButton(text="100 ⭐")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ], resize_keyboard=True)

def glavni_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="📋 Kanallar")],
        [KeyboardButton(text="📌 Majburiy (Global)"), KeyboardButton(text="📢 Hammaga Xabar")],
        [KeyboardButton(text="🏆 Barcha G'oliblar")],
    ], resize_keyboard=True)

@dp.message(Command("start"))
async def start(m: types.Message):
    await m.answer(
        "✨ Xush kelibsan! ✨\n\n"
        "🎮 Bu - CHIKER BOT!\n\n"
        "Bu yerda sen o'z kanalingda\nqiziqarli O'YINLAR tashkil qila olasan!\n\n"
        "🎰 Slot • 🎲 Kubik • 🎯 Darts\n🎳 Bowling • 🥅 Futbol\n\n"
        "🏆 G'oliblar - Stars Gift yutadi!\n📌 Odamlar kanalingga obuna bo'ladi!",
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
        "🥅 Futbol - 3,4,5 = Gol urgan G'olib!"
    )

@dp.message(F.text == "➕ Kanalga Qo'shish")
async def add_channel(m: types.Message, state: FSMContext):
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
    db["channels"][uid] = {"channel": ch, "mandatory": [], "game": None, "win": None, "gift": None, "winners": []}
    save(db)
    await m.answer(f"👋 Xush kelibsan, Admin!\nKanaling: {ch}", reply_markup=admin_kb())
    await state.clear()

@dp.message(F.text == "▶️ O'yinni Boshlash")
async def start_game(m: types.Message):
    await m.answer("Qaysi o'yin?", reply_markup=games_kb())

@dp.message(F.text.in_(["🎰 Slot", "🎲 Kubik", "🎯 Darts", "🎳 Bowling", "🥅 Futbol"]))
async def choose_game(m: types.Message):
    uid = str(m.from_user.id)
    db["channels"].setdefault(uid, {"channel": "", "mandatory": [], "game": None, "win": None, "gift": None, "winners": []})
    game_map = {"🎰 Slot": "slot", "🎲 Kubik": "dice", "🎯 Darts": "darts", "🎳 Bowling": "bowling", "🥅 Futbol": "football"}
    game = game_map[m.text]
    db["channels"][uid]["game"] = game
    save(db)
    if game == "slot":
        await m.answer("Nima tushsa G'olib?", reply_markup=slot_kb())
    elif game == "dice":
        await m.answer("Qaysi son G'olib bo'lsin?", reply_markup=dice_kb())
    elif game == "darts":
        db["channels"][uid]["win"] = "6"; save(db)
        await m.answer("🎯 Darts tanlandi!\nG'olib: Faqat 6 - Markazga urgan!\n\nGift tanla:", reply_markup=gift_kb())
    elif game == "bowling":
        db["channels"][uid]["win"] = "6"; save(db)
        await m.answer("🎳 Bowling tanlandi!\nG'olib: Faqat 6 - Hamma kegani yiqitgan!\n\nGift tanla:", reply_markup=gift_kb())
    elif game == "football":
        db["channels"][uid]["win"] = "3,4,5"; save(db)
        await m.answer("🥅 Futbol tanlandi!\nG'olib: 3,4,5 - Gol urgan!\n\nGift tanla:", reply_markup=gift_kb())

@dp.message(F.text.in_(["🎰 777", "🍇 Uzum", "🍋 Limon", "BAR BAR"]))
async def set_slot_win(m: types.Message):
    uid = str(m.from_user.id)
    win_map = {"🎰 777": "777", "🍇 Uzum": "grape", "🍋 Limon": "lemon", "BAR BAR": "bar"}
    db["channels"][uid]["win"] = win_map[m.text]
    save(db)
    await m.answer("Gift necha Stars bo'lsin?", reply_markup=gift_kb())

@dp.message(F.text.in_(["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣"]))
async def set_dice_win(m: types.Message):
    uid = str(m.from_user.id)
    # Faqat kubik o'yinida bo'lsa
    if db["channels"].get(uid, {}).get("game") != "dice": return
    num = m.text[0]
    db["channels"][uid]["win"] = num
    save(db)
    await m.answer("Gift necha Stars bo'lsin?", reply_markup=gift_kb())

@dp.message(F.text.in_(["15 ⭐", "25 ⭐", "50 ⭐", "100 ⭐"]))
async def set_gift(m: types.Message):
    uid = str(m.from_user.id)
    gift = m.text.split()[0]
    db["channels"][uid]["gift"] = gift
    save(db)
    ch = db["channels"][uid]
    emoji_map = {"slot":"🎰","dice":"🎲","darts":"🎯","bowling":"🎳","football":"🥅"}
    em = emoji_map.get(ch["game"], "🎮")
    text = f"✅ O'YIN BOSHLANDI!\nO'yin: {em} {ch['game']}\nYutuq: {ch['win']} tushsa G'OLIB!\nSovrin: {gift} ⭐\nHamma {em} tashlasin!"
    await m.answer(text, reply_markup=admin_kb())
    try:
        await bot.send_message(ch["channel"], text)
    except Exception as e:
        await m.answer(f"Kanalga yuborilmadi: {e}")

@dp.message(F.text == "⏹️ O'yinni Tugash")
async def stop_game(m: types.Message):
    uid = str(m.from_user.id)
    if uid in db["channels"]:
        db["channels"][uid]["game"] = None; save(db)
    await m.answer("🏁 O'yin tugadi!", reply_markup=admin_kb())

@dp.message(F.text == "📌 Majburiy Yoqish")
async def mand_on(m: types.Message, state: FSMContext):
    await m.answer("Majburiy kanalni yoz: @...")
    await state.set_state(States.wait_mandatory)

@dp.message(States.wait_mandatory)
async def save_mand(m: types.Message, state: FSMContext):
    uid = str(m.from_user.id)
    db["channels"].setdefault(uid, {"channel": "", "mandatory": [], "game": None, "win": None, "gift": None, "winners": []})
    db["channels"][uid]["mandatory"].append(m.text.strip())
    save(db)
    lst = "\n".join([f"{i+1}. {x}" for i,x in enumerate(db["channels"][uid]["mandatory"])])
    await m.answer(f"✅ Qo'shildi!\nHozirgi majburiylar:\n{lst}", reply_markup=admin_kb())
    await state.clear()

@dp.message(F.text == "❌ Majburiy O'chirish")
async def mand_off(m: types.Message):
    uid = str(m.from_user.id)
    mans = db.get("channels", {}).get(uid, {}).get("mandatory", [])
    if not mans:
        await m.answer("Majburiy yo'q!", reply_markup=admin_kb()); return
    kb = [[KeyboardButton(text=f"❌ {x}")] for x in mans]
    kb.append([KeyboardButton(text="⬅️ Orqaga")])
    await m.answer("Qaysi birini o'chirasiz? Bos!", reply_markup=ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True))

@dp.message(F.text.startswith("❌ @"))
async def del_mand(m: types.Message):
    uid = str(m.from_user.id)
    target = m.text.replace("❌ ", "").strip()
    if target in db["channels"][uid]["mandatory"]:
        db["channels"][uid]["mandatory"].remove(target)
        save(db)
    await m.answer(f"❌ O'chirildi: {target}", reply_markup=admin_kb())

@dp.message(F.text == "🏆 G'oliblar")
async def winners(m: types.Message):
    uid = str(m.from_user.id)
    w = db.get("channels", {}).get(uid, {}).get("winners", [])
    if not w: await m.answer("Hali g'olib yo'q!"); return
    await m.answer("🏆 SENING G'OLIBLARING:\n" + "\n".join(w))

@dp.message(F.text == "📊 Holat")
async def status(m: types.Message):
    uid = str(m.from_user.id)
    ch = db.get("channels", {}).get(uid, {})
    mans = "\n".join([f"{i+1}. {x} ✅" for i,x in enumerate(ch.get("mandatory", []))]) or "Yo'q"
    await m.answer(f"📊 HOLAT:\nKanal: {ch.get('channel')}\nO'yin: {ch.get('game')}\nYutuq: {ch.get('win')}\nSovrin: {ch.get('gift')} ⭐\nMajburiy:\n{mans}\nG'oliblar: {len(ch.get('winners', []))} ta")

@dp.message(F.text == "⬅️ Orqaga")
async def back(m: types.Message):
    await m.answer("Bosh menu", reply_markup=admin_kb())

@dp.message(Command("admin"))
async def admin(m: types.Message):
    if m.from_user.id != ADMIN_ID:
        await m.answer("❌ Sen admin emassan!"); return
    await m.answer("👑 GLAVNI ADMIN", reply_markup=glavni_kb())

@dp.message(F.dice)
async def check_dice(m: types.Message):
    for uid, ch in db.get("channels", {}).items():
        if not ch.get("game"): continue
        emoji = m.dice.emoji
        val = m.dice.value
        game = ch["game"]
        win = ch.get("win")
        is_win = False
        if game == "slot" and emoji == "🎰":
            if (win == "777" and val == 64) or (win == "bar" and val == 1): is_win = True
        elif game == "dice" and emoji == "🎲":
            if str(val) == str(win): is_win = True
        elif game == "darts" and emoji == "🎯":
            if val == 6: is_win = True
        elif game == "bowling" and emoji == "🎳":
            if val == 6: is_win = True
        elif game == "football" and emoji == "🥅":
            if val in [3,4,5]: is_win = True
        if is_win:
            ch["winners"].append(f"@{m.from_user.username or m.from_user.id} - {game} - {val} - {ch.get('gift')} ⭐")
            save(db)
            await m.answer(f"🏆 G'OLIB! @{m.from_user.username or m.from_user.id}!\nSovrin: {ch.get('gift')} ⭐")

async def handle(request):
    return web.Response(text="Bot ishlayapti! ✅")

async def main():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
