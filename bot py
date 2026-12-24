import asyncio, hashlib, hmac, json, os, secrets, sqlite3, time
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo

TOKEN = os.environ["BOT_TOKEN"]
URL = os.environ["WEBAPP_URL"]
# id: (значок, название, ценность в игровых монетах)
ITEMS = {1: ("🍊", "Мандарин", 100), 2: ("🍬", "Леденец", 200), 3: ("🔔", "Колокольчик", 400),
         4: ("⛄", "Снеговик", 800), 5: ("🎄", "Ёлка", 1600), 6: ("🌟", "Звезда", 6400)}
# id сундука: (значок, название, цена, {предмет: шанс в процентах})
CHESTS = {1: ("🧦", "Носок", 150, {1: 65, 2: 25, 3: 8, 4: 2}),
          2: ("🎁", "Мешок подарков", 600, {2: 45, 3: 35, 4: 15, 5: 5})}

db = sqlite3.connect("newyear.db")
db.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, data TEXT)")

def auth(init_data):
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
    row = db.execute("SELECT data FROM users WHERE id=?", (uid,)).fetchone()
    u = json.loads(row[0]) if row else {"coins": 500, "inv": []}
    act, result = body.get("action"), {}
    if act == "open" and body.get("chest") in CHESTS:
        _, _, price, odds = CHESTS[body["chest"]]
        # совсем пусто: «Носок» бесплатно, чтобы игра не застряла
        free = body["chest"] == 1 and not u["inv"] and u["coins"] < price
        if free or u["coins"] >= price:
            u["coins"] -= 0 if free else price
            pick = secrets.randbelow(100)
            for item, weight in odds.items():
                pick -= weight
                if pick < 0:
                    break
            u["inv"].append(item)
            result["got"] = item
    elif act == "spin":
        src, dst = body.get("src"), body.get("dst")
        if src in u["inv"] and dst in ITEMS and ITEMS[dst][2] > ITEMS[src][2]:
            chance = ITEMS[src][2] / ITEMS[dst][2] * 0.95
            roll = secrets.randbelow(1_000_000) / 1_000_000
            u["inv"].remove(src)
            if roll < chance:
                u["inv"].append(dst)
            result = {"roll": roll, "won": roll < chance}
    with db:
        db.execute("REPLACE INTO users VALUES(?,?)", (uid, json.dumps(u)))
    return web.json_response({**u, **result, "items": ITEMS, "chests": CHESTS})

async def index(_):
    return web.FileResponse(Path(__file__).parent / "web" / "index.html")

dp = Dispatcher()

@dp.message(CommandStart())
async def start(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🎄 Играть", web_app=WebAppInfo(url=URL))]])
    await m.answer("С наступающим! Открывай сундуки и крути колесо. "
                   "Монеты игровые, купить или вывести их нельзя.", reply_markup=kb)

async def main():
    app = web.Application()
    app.add_routes([web.get("/", index), web.post("/api", api)])
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", 8080))).start()
    await dp.start_polling(Bot(TOKEN))

if __name__ == "__main__":
    asyncio.run(main())
