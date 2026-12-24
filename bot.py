import asyncio, hashlib, hmac, json, os, secrets, sqlite3, time
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo

TOKEN = os.environ["BOT_TOKEN"]
URL = os.environ["WEBAPP_URL"]  # публичный https-адрес
# id: (значок, название, цена в игровых монетах)
ITEMS = {1: ("🪨", "Камень", 100), 2: ("🗝️", "Ключ", 200), 3: ("🔮", "Сфера", 400),
         4: ("🗡️", "Клинок", 800), 5: ("👑", "Корона", 1600), 6: ("🐉", "Дракон", 6400)}

db = sqlite3.connect("game.db")
db.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, data TEXT)")

def load(uid):
    row = db.execute("SELECT data FROM users WHERE id=?", (uid,)).fetchone()
    return json.loads(row[0]) if row else {"coins": 500, "inv": [], "day": ""}

def save(uid, u):
    with db:
        db.execute("REPLACE INTO users VALUES(?,?)", (uid, json.dumps(u)))

def auth(init_data):
    """Проверка подписи Telegram, чтобы нельзя было играть за чужой аккаунт."""
    d = dict(parse_qsl(init_data))
    sign = d.pop("hash", "")
    check = "\n".join(f"{k}={v}" for k, v in sorted(d.items()))
    key = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    good = hmac.new(key, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sign, good) or time.time() - int(d["auth_date"]) > 86400:
        raise web.HTTPUnauthorized()
    return json.loads(d["user"])["id"]

async def api(request):
    body = await request.json()
    uid = auth(body.get("initData", ""))
    u, act, won = load(uid), body.get("action"), None
    if act == "daily":
        today = time.strftime("%Y-%m-%d")
        if u["day"] != today:
            u["day"] = today
            u["coins"] += 200
    elif act == "buy":
        item = body.get("item")
        if item in ITEMS and u["coins"] >= ITEMS[item][2]:
            u["coins"] -= ITEMS[item][2]
            u["inv"].append(item)
    elif act == "forge":
        src, dst = body.get("src"), body.get("dst")
        if src in u["inv"] and dst in ITEMS and ITEMS[dst][2] > ITEMS[src][2]:
            u["inv"].remove(src)
            chance = ITEMS[src][2] / ITEMS[dst][2] * 0.95
            won = secrets.randbelow(1_000_000) < chance * 1_000_000
            if won:
                u["inv"].append(dst)
    save(uid, u)  # между load и save нет await, гонок нет
    return web.json_response({**u, "items": ITEMS, "won": won})

async def index(_):
    return web.FileResponse(Path(__file__).parent / "web" / "index.html")

dp = Dispatcher()

@dp.message(CommandStart())
async def start(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Открыть кузницу", web_app=WebAppInfo(url=URL))]])
    await m.answer("Перековывай предметы в более редкие. Монеты игровые, "
                   "купить или вывести их нельзя.", reply_markup=kb)

async def main():
    app = web.Application()
    app.add_routes([web.get("/", index), web.post("/api", api)])
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", 8080))).start()
    await dp.start_polling(Bot(TOKEN))

if __name__ == "__main__":
    asyncio.run(main())
