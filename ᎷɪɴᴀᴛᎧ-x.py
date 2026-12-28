import asyncio, base64, datetime, hashlib, html, logging, os, random, re, sqlite3, sys, time
from typing import Any, Dict, List, Optional

_VENV_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "venv", "bin", "python")
try:
    import aiohttp
    from aiogram import Bot, Dispatcher, F
except ImportError:
    if (
        os.environ.get("_OTPBOT_VENV_REEXEC") != "1"
        and os.path.exists(_VENV_PY)
    ):
        os.environ["_OTPBOT_VENV_REEXEC"] = "1"
        os.execv(_VENV_PY, [_VENV_PY] + sys.argv)
    raise

from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup,
    Message, ChatJoinRequest, BufferedInputFile, BotCommand,
    BotCommandScopeDefault, BotCommandScopeChat, CopyTextButton,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9103052787:AAF3zJTaZaeoZiGX2ABD3p3z9iRQQfk_3k8").strip()

_B = lambda s: base64.b64decode(s.encode()).decode()

OWNER_ID = 9019859699
ADMIN_IDS = [9019859699]

OWNER_USERNAME = "@X_NIGHT_PRIME"
ADMIN2_USERNAME = "@X_NIGHT_PRIME"

CONTACT_LIST = ["@X_NIGHT_PRIME"]

CREDITS = '<a href="https://t.me/X_NIGHT_PRIME">⏤͟͞꧊⃪🇽⃪⃪𝅯ᎷɪɴᴀᴛᎧ</a>'

WELCOME_IMAGE = _B("aHR0cHM6Ly9pYmIuY28vbk5zMmRKQnY=")

DB_PATH = _B("dG9qaV9ib3QuZGI=")

SESSION_SECONDS = 600
POLL_INTERVAL_SEC = 3
REFERRAL_HOURS = 1

DEFAULT_OTP_GROUP = "@BOTYSAKUNAGC1"

BOT_NAME = "ᎷɪɴᴀᴛᎧ 乂 Ꭷᴛᴘ"

BOT_URL = "https://t.me/MINATO_OTP_85BOT"
GET_OTP_URL = "https://t.me/MINAT_OTP_BOT?start=ref_9019859699"

DEFAULT_UPDATE_CHANNEL = _B("aHR0cHM6Ly90Lm1lL090cFBhbmVJ")
from aiogram.client.default import DefaultBotProperties
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode='HTML'))
dp = Dispatcher(storage=MemoryStorage())

# Ensure every outgoing bot text/caption is wrapped in <blockquote> (premium quote style)
_orig_send_message = bot.send_message
async def _quoted_send_message(*args, **kwargs):
    if "text" in kwargs and kwargs["text"]:
        kwargs["text"] = qt(kwargs["text"])
        kwargs.setdefault("parse_mode", "HTML")
    elif len(args) >= 2 and isinstance(args[1], str):
        args = list(args)
        args[1] = qt(args[1])
        args = tuple(args)
        kwargs.setdefault("parse_mode", "HTML")
    return await _orig_send_message(*args, **kwargs)
bot.send_message = _quoted_send_message

_orig_msg_answer = Message.answer
async def _quoted_msg_answer(self, text, *args, **kwargs):
    if text:
        text = qt(text)
    kwargs.setdefault("parse_mode", "HTML")
    return await _orig_msg_answer(self, text, *args, **kwargs)
Message.answer = _quoted_msg_answer


active_monitors: Dict[int, Dict[str, Any]] = {}
watchers: Dict[int, Dict[str, Any]] = {}
pending_captcha: Dict[int, int] = {}

NON_DEVICE_ROOT_KEYS = {"sms","messages","inbox","otps","logs","settings","config","admin","admins","users","notifications","commands","status","meta","numbers","sims"}
SKIP_FALLBACK_PHONE_KEYS = {"id","deviceid","device_id","uid","imei","imsi","androidid","android_id","timestamp","time","date","lastseen","last_seen","lastonline","last_online","pintime","pin_time","cmdid","cmd_id","_t","lastsent","last_sent","serial","serialnumber","created","createdat","created_at","updated","updatedat","updated_at","ts","battery","sdk","version","token","fcm"}
ONLINE_STATUS_KEYS = ("status","online","isOnline","is_online","connected","state","deviceStatus","device_status")

_SC = {'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ',
       'k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'ǫ','r':'ʀ','s':'ꜱ','t':'ᴛ',
       'u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ'}

_PROTECT_RE = re.compile(r"(<code>.*?</code>|<blockquote>.*?</blockquote>|<[^>]+>|&(?:amp|lt|gt|quot|#\d+|#x[0-9a-fA-F]+);|https?://\S+|t\.me/\S+|@[A-Za-z0-9_]+|\bKEY-[A-Z0-9]+\b|\b[A-Z0-9]{3}-[A-Z0-9]{3}-[A-Z0-9]{3}-[A-Z0-9]{3}\b|[\w.+-]+@[\w-]+\.[\w.-]+|\b\d{10,}\b)", re.DOTALL)

def _sc_plain(p: str) -> str:
    buf = []
    for ch in p:
        low = ch.lower()
        if ch == low and low in _SC: buf.append(_SC[low])
        else: buf.append(ch)
    return "".join(buf)

def sc(text: str) -> str:
    if not text: return text
    s = str(text)
    parts = _PROTECT_RE.split(s)
    out = []
    for p in parts:
        if not p: continue
        if p.startswith("<") and p.endswith(">"): out.append(p)
        elif _PROTECT_RE.fullmatch(p): out.append(p)
        else: out.append(_sc_plain(p))
    return "".join(out)


def qt(text: str) -> str:
    if not text:
        return text
    s = str(text)
    if s.lstrip().startswith("<blockquote>") and s.rstrip().endswith("</blockquote>"):
        return s
    return f"<blockquote>{s}</blockquote>"

def cbtn(text: str, style: Optional[str] = None, **kw: Any) -> InlineKeyboardButton:
    t = sc(text)
    if style:
        try: return InlineKeyboardButton(text=t, style=style, **kw)
        except Exception: pass
    return InlineKeyboardButton(text=t, **kw)

def copybtn(label: str, value: str, style: str = "success") -> InlineKeyboardButton:
    try: return InlineKeyboardButton(text=sc(label), copy_text=CopyTextButton(text=value), style=style)
    except Exception:
        try: return InlineKeyboardButton(text=sc(label), copy_text={"text": value})
        except Exception: return InlineKeyboardButton(text=sc(label), callback_data="noop")

def back_kb(target: str = "back_main") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[cbtn("back", style="danger", callback_data=target)]])

async def safe_edit(msg: Optional[Message], text: str, kb: Optional[InlineKeyboardMarkup] = None, parse_mode: Optional[str] = "HTML"):
    if msg is None: return
    qtext = qt(text)
    pm = parse_mode or "HTML"
    try: await msg.edit_text(qtext, reply_markup=kb, parse_mode=pm); return
    except Exception: pass
    try: await msg.delete()
    except Exception: pass
    try: await msg.answer(qtext, reply_markup=kb, parse_mode=pm)
    except Exception: pass

async def safe_markup(msg: Optional[Message], kb: Optional[InlineKeyboardMarkup], fallback: str = "menu"):
    if msg is None: return
    try: await msg.edit_reply_markup(reply_markup=kb); return
    except Exception: pass
    try: await msg.delete()
    except Exception: pass
    try: await msg.answer(sc(fallback), reply_markup=kb)
    except Exception: pass

async def safe_answer_cb(cb: CallbackQuery, text: Optional[str] = None, alert: bool = False):
    try: await cb.answer(text or "", show_alert=alert)
    except Exception: pass

class AdminStates(StatesGroup):
    waiting_fb_name = State()
    waiting_fb_url = State()
    waiting_fb_auth = State()
    waiting_fb_bulk = State()
    waiting_gift_target = State()
    waiting_gift_hours = State()
    waiting_broadcast = State()
    waiting_fsub_channel = State()
    waiting_add_admin = State()
    waiting_del_admin = State()
    waiting_refer_cfg = State()
    waiting_add_bal_time = State()
    waiting_search_user = State()
    waiting_ban_user = State()
    waiting_gift_code_create = State()
    waiting_access_key = State()
    waiting_key_code = State()
    waiting_key_uses = State()
    waiting_key_access = State()
    waiting_key_refs = State()
    waiting_key_delete = State()
    waiting_otp_group = State()

class UserStates(StatesGroup):
    waiting_captcha = State()
    waiting_search_number = State()
    waiting_redeem_code = State()
    waiting_claim_key = State()

def db_conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row; return c

def init_db() -> None:
    conn = db_conn(); cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT, access_until REAL DEFAULT 0, unlimited INTEGER DEFAULT 0, verified INTEGER DEFAULT 0, banned INTEGER DEFAULT 0, referred_by INTEGER DEFAULT 0, ref_count INTEGER DEFAULT 0, joined_at REAL DEFAULT 0)")
    cur.execute("CREATE TABLE IF NOT EXISTS admins (user_id INTEGER PRIMARY KEY, added_by INTEGER, added_at REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS firebases (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL, db_url TEXT NOT NULL, auth_token TEXT DEFAULT '', created_at REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS fsub_channels (id INTEGER PRIMARY KEY AUTOINCREMENT, channel_ref TEXT UNIQUE NOT NULL, kind TEXT DEFAULT 'channel')")
    cur.execute("CREATE TABLE IF NOT EXISTS gift_claims (code TEXT NOT NULL, user_id INTEGER NOT NULL, claimed_at REAL, PRIMARY KEY (code, user_id))")
    cur.execute("CREATE TABLE IF NOT EXISTS key_claims (key TEXT NOT NULL, user_id INTEGER NOT NULL, claimed_at REAL, PRIMARY KEY (key, user_id))")
    cur.execute("CREATE TABLE IF NOT EXISTS gift_codes (code TEXT PRIMARY KEY, hours REAL DEFAULT 0, uses_left INTEGER DEFAULT 1, total_uses INTEGER DEFAULT 1, active INTEGER DEFAULT 1, created_at REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS access_keys (key TEXT PRIMARY KEY, hours REAL DEFAULT 1, uses_left INTEGER DEFAULT 1, total_uses INTEGER DEFAULT 1, min_refs INTEGER DEFAULT 0, active INTEGER DEFAULT 1, created_at REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, phone TEXT, device_id TEXT, panel_name TEXT, otp_text TEXT, created_at REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS usage_log (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, panel_name TEXT, device_id TEXT, phone TEXT, used_at REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS panel_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, actor_id INTEGER, action TEXT, created_at REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
    for sql in ["ALTER TABLE users ADD COLUMN referred_by INTEGER DEFAULT 0",
                "ALTER TABLE fsub_channels ADD COLUMN kind TEXT DEFAULT 'channel'",
                "ALTER TABLE access_keys ADD COLUMN min_refs INTEGER DEFAULT 0"]:
        try: cur.execute(sql)
        except Exception: pass
    defaults = [("bot_on","1"),("captcha_on","0"),("ref_on","1"),
                ("new_user_notify","1"),("admin_can_gift","1"),
                ("update_channel", DEFAULT_UPDATE_CHANNEL),
                ("otp_group", DEFAULT_OTP_GROUP),("otp_group_on","1")]
    for k, v in defaults:
        cur.execute("INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)", (k, v))
    for aid in ADMIN_IDS:
        cur.execute("INSERT OR IGNORE INTO admins(user_id, added_by, added_at) VALUES (?, ?, ?)",
                    (aid, OWNER_ID, time.time()))
    conn.commit(); conn.close()

def get_setting(key: str, default: str = "0") -> str:
    conn = db_conn()
    r = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    conn.close(); return r["value"] if r else default

def set_setting(key: str, value: str) -> None:
    conn = db_conn()
    conn.execute("INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value))
    conn.commit(); conn.close()

def add_log(actor_id: int, action: str) -> None:
    conn = db_conn()
    conn.execute("INSERT INTO panel_logs(actor_id, action, created_at) VALUES(?, ?, ?)", (actor_id, action, time.time()))
    conn.commit(); conn.close()

def log_usage(uid: int, panel_name: str, device_id: str, phone: str) -> None:
    conn = db_conn()
    conn.execute("INSERT INTO usage_log(user_id, panel_name, device_id, phone, used_at) VALUES(?,?,?,?,?)",
                 (uid, panel_name, device_id, phone, time.time()))
    conn.commit(); conn.close()

def is_owner(uid: int) -> bool: return uid == OWNER_ID

def is_admin(uid: int) -> bool:
    if uid in ADMIN_IDS: return True
    conn = db_conn()
    r = conn.execute("SELECT 1 FROM admins WHERE user_id = ?", (uid,)).fetchone()
    conn.close(); return r is not None

def upsert_user(uid: int, username: str, full_name: str, referred_by: int = 0) -> bool:
    conn = db_conn()
    ex = conn.execute("SELECT user_id FROM users WHERE user_id = ?", (uid,)).fetchone()
    is_new = ex is None
    now = time.time()
    unlimited = 1 if is_admin(uid) else 0
    if is_new:
        rv = referred_by if referred_by and referred_by != uid else 0
        conn.execute("INSERT INTO users(user_id, username, full_name, access_until, unlimited, verified, banned, referred_by, ref_count, joined_at) VALUES(?,?,?,0,?,?,0,?,0,?)",
                     (uid, username or "", full_name or "", unlimited, 1 if is_admin(uid) else 0, rv, now))
    else:
        conn.execute("UPDATE users SET username=?, full_name=? WHERE user_id=?", (username or "", full_name or "", uid))
    conn.commit(); conn.close(); return is_new

def get_user(uid: int) -> Optional[sqlite3.Row]:
    conn = db_conn()
    r = conn.execute("SELECT * FROM users WHERE user_id = ?", (uid,)).fetchone()
    conn.close(); return r

def is_banned(uid: int) -> bool:
    if is_admin(uid): return False
    r = get_user(uid); return bool(r and r["banned"] == 1)

def has_time_access(uid: int) -> bool:
    if is_admin(uid): return True
    r = get_user(uid)
    if not r: return False
    if r["unlimited"] == 1: return True
    return float(r["access_until"]) > time.time()

def can_get_number(uid: int) -> bool: return has_time_access(uid)

def no_access_text() -> str:
    contacts = " or ".join(CONTACT_LIST) if CONTACT_LIST else "admin"
    return sc(f"no active access. contact {contacts} to buy access.")

def _normalize_tg_url(ref: str) -> Optional[str]:
    r = (ref or "").strip()
    if not r: return None
    if r.startswith(("http://", "https://")): return r
    if r.startswith("t.me/"): return f"https://{r}"
    if r.startswith("@"): return f"https://t.me/{r.lstrip('@')}"
    return None

def format_access(uid: int) -> str:
    if is_admin(uid): return "unlimited"
    r = get_user(uid)
    if not r: return "0m"
    if r["unlimited"] == 1: return "unlimited"
    rem = int(float(r["access_until"]) - time.time())
    if rem <= 0: return "expired"
    hrs, rem = divmod(rem, 3600); mins = rem // 60
    return f"{hrs}h {mins}m" if hrs > 0 else f"{max(1, mins)}m"

def format_hours_label(hours: float) -> str:
    total_mins = int(round(float(hours) * 60))
    if total_mins < 60:
        return f"{max(1, total_mins)} min"
    hrs, mins = divmod(total_mins, 60)
    return f"{hrs}h {mins}m" if mins else f"{hrs} hour{'s' if hrs != 1 else ''}"

def gift_user_access(uid: int, hours: float) -> str:
    conn = db_conn()
    r = conn.execute("SELECT access_until, unlimited FROM users WHERE user_id = ?", (uid,)).fetchone()
    now = time.time()
    if not r:
        conn.execute("INSERT INTO users(user_id, username, full_name, access_until, unlimited, verified, banned, joined_at) VALUES(?,?,?,?,0,1,0,?)",
                     (uid, "", "", now + hours * 3600, now))
    elif r["unlimited"] != 1:
        base = max(now, float(r["access_until"]))
        conn.execute("UPDATE users SET access_until = ? WHERE user_id = ?", (base + hours * 3600, uid))
    conn.commit(); conn.close(); return format_access(uid)

def format_user_tag(uid: int, username: str = "") -> str:
    un = (username or "").strip().lstrip("@")
    if un: return f"@{un}"
    r = get_user(uid)
    if r and r["username"]:
        u2 = str(r["username"]).strip().lstrip("@")
        if u2: return f"@{u2}"
    return f'<a href="tg://user?id={uid}">user {uid}</a>'

async def send_group_message(text: str) -> None:
    if get_setting("otp_group_on", "1") != "1": return
    grp_ref = (get_setting("otp_group", DEFAULT_OTP_GROUP) or "").strip()
    if not grp_ref: return
    try: chat_id: Any = int(grp_ref) if grp_ref.lstrip("-").isdigit() else grp_ref
    except Exception: chat_id = grp_ref
    try: await bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")
    except Exception: pass

def build_fb_url(db_url: str, path: str, auth: str = "") -> str:
    base = db_url.rstrip("/"); cp = path.strip("/")
    url = f"{base}/{cp}.json" if cp else f"{base}/.json"
    if auth:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}auth={auth}"
    return url

_http_session: Optional[aiohttp.ClientSession] = None
_devices_cache: Dict[str, Any] = {}
_sms_cache: Dict[str, Any] = {}
FAST_CACHE_SEC = 1.2

async def get_http_session(reset: bool = False) -> aiohttp.ClientSession:
    global _http_session
    if reset and _http_session is not None and not _http_session.closed:
        try: await _http_session.close()
        except Exception: pass
        _http_session = None
    if _http_session is None or _http_session.closed:
        conn = aiohttp.TCPConnector(limit=80, ttl_dns_cache=300, force_close=True)
        to = aiohttp.ClientTimeout(total=45, connect=8, sock_read=35)
        _http_session = aiohttp.ClientSession(connector=conn, timeout=to)
    return _http_session

async def fb_get_json(db_url: str, path: str, auth: str = "") -> Any:
    url = build_fb_url(db_url, path, auth)
    for attempt in range(2):
        s = await get_http_session(reset=(attempt > 0))
        try:
            async with s.get(url) as resp:
                if resp.status != 200: raise RuntimeError(f"firebase http {resp.status}")
                return await resp.json(content_type=None)
        except Exception:
            if attempt == 1: raise

def _iter_kv(obj: Any, depth: int = 0, max_depth: int = 5):
    if depth > max_depth: return
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k), v
            if isinstance(v, (dict, list)): yield from _iter_kv(v, depth+1, max_depth)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield str(i), v
            if isinstance(v, (dict, list)): yield from _iter_kv(v, depth+1, max_depth)

_PHONE_RE = re.compile(r"(?<!\d)(?:\+?91[\s\-]?)?0?([6-9]\d{9})(?!\d)")

def _clean_phone(val: Any, strict: bool = False) -> Optional[str]:
    if val is None or isinstance(val, (bool, dict, list)): return None
    txt = str(val).strip()
    if not txt or "@" in txt or "http" in txt.lower(): return None
    for m in _PHONE_RE.finditer(txt):
        return m.group(1)
    if strict: return None
    d = re.sub(r"\D", "", txt)
    if len(d) == 12 and d.startswith("91") and d[2] in "6789": return d[2:]
    if len(d) == 11 and d.startswith("0") and d[1] in "6789": return d[1:]
    if len(d) == 10 and d[0] in "6789": return d
    return None

def _phone_from_sms(sms_list: List[Dict[str, str]]) -> Optional[str]:
    for s in sms_list:
        for f in (s.get("body", ""), s.get("sender", "")):
            if not f: continue
            for m in _PHONE_RE.finditer(f):
                return m.group(1)
    return None

def extract_phone(info: Dict[str, Any], dev_id: str = "", extra_map: Optional[Dict[str, str]] = None,
                  sms_list: Optional[List[Dict[str, str]]] = None) -> str:
    if extra_map and dev_id in extra_map: return extra_map[dev_id]
    toks = ("phone","number","num","mob","sim","msisdn","line1","contact","tel","pno")
    for k, v in _iter_kv(info, max_depth=5):
        kl = k.lower().replace("-", "_")
        if kl in SKIP_FALLBACK_PHONE_KEYS: continue
        if any(t in kl for t in toks):
            c = _clean_phone(v)
            if c: return c
    for k, v in _iter_kv(info, max_depth=4):
        kl = k.lower().replace("-", "_")
        if kl in SKIP_FALLBACK_PHONE_KEYS or kl in ("sms","messages","inbox","otps","body","message"): continue
        if isinstance(v, (str, int)):
            c = _clean_phone(v, strict=True)
            if c: return c
    if sms_list:
        p = _phone_from_sms(sms_list)
        if p: return p
    return "—"

def _first_match(info, keys, max_depth=4):
    for k, v in _iter_kv(info, max_depth=max_depth):
        if v is None or isinstance(v, (dict, list, bool)): continue
        kl = k.lower().replace("-", "_")
        if any(t in kl for t in keys):
            s = str(v).strip()
            if s and s.lower() not in ("none","null","unknown","n/a"): return s
    return "—"

def extract_android(info):
    v = _first_match(info, ("android","os_ver","osver","sdk","release","firmware","version"))
    if v == "—": return "—"
    s = v.strip()
    if s.lower().startswith("v") and s[1:].replace(".","",1).isdigit(): return s
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    return f"v{m.group(1)}" if m else s

def extract_network(info):
    v = _first_match(info, ("network","carrier","operator","sim_operator","simoperator","data_type","datatype","net_type","connection"))
    return v.upper() if v != "—" else "—"

def extract_ip(info):
    for k, v in _iter_kv(info, max_depth=4):
        if v is None or isinstance(v, (dict, list, bool)): continue
        if "ip" in k.lower() or "addr" in k.lower() or "host" in k.lower():
            m = re.search(r"\b(\d{1,3}(?:\.\d{1,3}){3})\b", str(v))
            if m: return m.group(1)
    return "—"

def _fmt_time(raw_ts):
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    if raw_ts is None or str(raw_ts).strip() in ("","0","None"):
        return datetime.datetime.now(ist).strftime("%d-%m-%Y | %I:%M %p")
    txt = str(raw_ts).strip()
    if txt.isdigit():
        num = float(txt)
        if num > 1e11: num /= 1000
        try: return datetime.datetime.fromtimestamp(num, tz=ist).strftime("%d-%m-%Y | %I:%M %p")
        except Exception: pass
    return txt

def extract_last_seen(info):
    for k, v in _iter_kv(info, max_depth=3):
        if v is None or isinstance(v, (dict, list, bool)): continue
        if k.lower().replace("-","_") in ("lastseen","last_seen","updated","updatedat","updated_at","timestamp","time","ts","lastactive"):
            f = _fmt_time(v)
            if f: return f
    return _fmt_time(None)

def extract_battery(info):
    for k, v in _iter_kv(info, max_depth=3):
        if k.lower() in ("battery","batterylevel","battery_level","batterypercentage","battery_percentage","batt"):
            if isinstance(v, (int, float)): return f"{max(0,min(100,int(v)))}%"
            if isinstance(v, str):
                m = re.search(r"(\d{1,3})", v)
                if m: return f"{max(0,min(100,int(m.group(1))))}%"
    return "—"

def extract_online(info):
    if not isinstance(info, dict): return False
    for k in ONLINE_STATUS_KEYS:
        if k in info:
            v = info[k]
            if isinstance(v, bool): return v
            if isinstance(v, (int, float)): return v == 1
            return str(v).strip().lower() in ("online","1","true","active","connected")
    return False

def _extra_phone_map(raw):
    out = {}
    if not isinstance(raw, dict): return out
    for nk in ("numbers","sims","sim"):
        sub = raw.get(nk)
        if not isinstance(sub, dict): continue
        for did, val in sub.items():
            if isinstance(val, (str, int)):
                c = _clean_phone(val)
                if c: out[str(did)] = c
            elif isinstance(val, dict):
                c = extract_phone(val)
                if c != "—": out[str(did)] = c
    return out

def _pick_source(raw):
    if not isinstance(raw, dict): return {}
    candidates = []
    for ck in ("clients","devices","phones","nodes","data"):
        sub = raw.get(ck)
        if isinstance(sub, dict) and sub:
            status_hits = sum(1 for v in sub.values() if isinstance(v, dict) and any(k in v for k in ONLINE_STATUS_KEYS))
            candidates.append((status_hits, ck, sub))
    if candidates:
        best = max(candidates, key=lambda x: x[0])
        if best[0] > 0:
            return best[2]
        for ck in ("devices","clients","phones","nodes","data"):
            sub = raw.get(ck)
            if isinstance(sub, dict) and sub: return sub
    return {k: v for k, v in raw.items() if str(k).lower() not in NON_DEVICE_ROOT_KEYS and isinstance(v, dict)}

def normalize_devices(raw) -> List[Dict[str, Any]]:
    source = _pick_source(raw)
    extra = _extra_phone_map(raw)
    msg_roots = [raw.get(k) for k in ("messages","sms","inbox","otps") if isinstance(raw, dict) and isinstance(raw.get(k), dict)]
    out = []
    for did, info in source.items():
        if not isinstance(info, dict): continue
        if not extract_online(info): continue
        sms_here = extract_sms_list(info)
        if not sms_here:
            for mr in msg_roots:
                dev_msgs = mr.get(str(did))
                if isinstance(dev_msgs, dict) and dev_msgs:
                    sms_here = extract_sms_list({"sms": dev_msgs})
                    if sms_here: break
        out.append({"id": str(did), "phone": extract_phone(info, str(did), extra, sms_here),
                    "online": True, "battery": extract_battery(info), "android": extract_android(info),
                    "network": extract_network(info), "ip": extract_ip(info),
                    "last_seen": extract_last_seen(info), "raw": info})
    return out

def extract_otp_code(body: str) -> str:
    m = re.search(r"\b(\d{4,8})\b", body or "")
    return m.group(1) if m else "—"

def mask_phone(phone: str) -> str:
    d = re.sub(r"\D", "", phone or "")
    if len(d) >= 7: return f"{d[:4]}***{d[-3:]}"
    return phone or "—"

def extract_sms_list(device_raw: Dict[str, Any]) -> List[Dict[str, str]]:
    container = None
    for k in ("sms","messages","inbox","otps","smsList","sms_list"):
        if k in device_raw and device_raw[k]: container = device_raw[k]; break
    items = []
    if isinstance(container, dict):
        for key, val in container.items():
            if isinstance(val, dict): items.append({"_k": str(key), **val})
            elif isinstance(val, str): items.append({"_k": str(key), "sender": "SMS", "body": val, "ts": 0})
    elif isinstance(container, list):
        for i, val in enumerate(container):
            if isinstance(val, dict): items.append({"_k": str(i), **val})
            elif isinstance(val, str): items.append({"_k": str(i), "sender": "SMS", "body": val, "ts": 0})
    out = []
    for it in items:
        sender = str(it.get("sender") or it.get("from") or it.get("address") or "SMS")
        body = str(it.get("body") or it.get("message") or it.get("msg") or it.get("text") or "")
        ts = it.get("timestamp") or it.get("time") or it.get("date") or it.get("ts") or 0
        key = f"{it.get('_k')}|{sender}|{body[:40]}"
        if body:
            out.append({"key": key, "sender": sender, "body": body,
                        "ts_sort": str(ts), "time_fmt": _fmt_time(ts)})
    out.sort(key=lambda x: x["ts_sort"])
    return out

async def fetch_panel_devices(panel_row, force_refresh=False) -> List[Dict[str, Any]]:
    ck = f"{panel_row['db_url']}|{panel_row['auth_token']}"
    now = time.monotonic()
    hit = _devices_cache.get(ck)
    if not force_refresh and hit and (now - hit[0]) < FAST_CACHE_SEC: return hit[1]
    raw = await fb_get_json(panel_row["db_url"], "", panel_row["auth_token"])
    devs = normalize_devices(raw)
    _devices_cache[ck] = (now, devs)
    return devs

async def _fetch_sms_path(db_url, path, auth):
    try: raw = await fb_get_json(db_url, path, auth)
    except Exception: return []
    if not isinstance(raw, dict): return []
    if path.startswith(("sms/","messages/")): return extract_sms_list({"sms": raw})
    return extract_sms_list(raw)

async def fetch_device_sms(panel_row, device_id, force_refresh=False):
    ck = f"{panel_row['db_url']}|{panel_row['auth_token']}|{device_id}"
    now = time.monotonic()
    hit = _sms_cache.get(ck)
    if not force_refresh and hit and (now - hit[0]) < FAST_CACHE_SEC: return hit[1]
    paths = (f"devices/{device_id}", f"clients/{device_id}", device_id, f"sms/{device_id}", f"messages/{device_id}")
    res = await asyncio.gather(*(_fetch_sms_path(panel_row["db_url"], p, panel_row["auth_token"]) for p in paths))
    best = max(res, key=len) if res else []
    _sms_cache[ck] = (now, best)
    return best

async def check_force_join(uid: int) -> List[Dict[str, str]]:
    if is_admin(uid): return []
    conn = db_conn()
    rows = conn.execute("SELECT channel_ref, kind FROM fsub_channels").fetchall()
    conn.close()
    missing = []
    for r in rows:
        ref = r["channel_ref"].strip()
        try:
            m = await bot.get_chat_member(chat_id=ref, user_id=uid)
            if m.status in ("left", "kicked"): missing.append({"ref": ref, "kind": r["kind"]})
        except Exception:
            missing.append({"ref": ref, "kind": r["kind"]})
    return missing

async def force_join_gate(msg: Message, uid: int) -> bool:
    missing = await check_force_join(uid)
    if not missing: return True
    btns = []
    for m in missing:
        ref = m["ref"]
        url = _normalize_tg_url(ref)
        if url: btns.append([cbtn(f"join {m['kind']} {ref}", style="primary", url=url)])
    btns.append([cbtn("i joined", style="success", callback_data="fj:check")])
    await msg.answer(sc("you must join all required groups and channels to use this bot.\njoin then press i joined."),
                     reply_markup=InlineKeyboardMarkup(inline_keyboard=btns))
    return False

@dp.chat_join_request()
async def on_join_request(req: ChatJoinRequest) -> None:
    try:
        await bot.send_message(chat_id=req.from_user.id,
            text=sc("thank you for joining you can use our bot now."),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[cbtn("open bot", style="success", url=BOT_URL)]]))
    except Exception: pass

def main_menu_kb(uid: int) -> InlineKeyboardMarkup:
    rows = [
        [cbtn("get number", style="success", callback_data="gen_random"),
         cbtn("search number", style="primary", callback_data="search_number", icon_custom_emoji_id="6070912259733855758")],
        [cbtn("gift code", style="primary", callback_data="gift_code", icon_custom_emoji_id="5985472565508838112"),
         cbtn("refer", style="success", callback_data="refer_menu", icon_custom_emoji_id="5260450573768990626")],
        [cbtn("history", style="primary", callback_data="all_history", icon_custom_emoji_id="5325547803936572038"),
         cbtn("my usage", style="primary", callback_data="my_usage", icon_custom_emoji_id="6066695486612448911")],
        [cbtn("claim key", style="success", callback_data="claim_key", icon_custom_emoji_id="5296369303661067030"),
         cbtn("device list", style="primary", callback_data="device_panels", icon_custom_emoji_id="6190221490529509891")],
        [cbtn("update", style="primary", callback_data="updates_info")],
    ]
    if is_admin(uid):
        rows.append([cbtn("admin console", style="danger", callback_data="admin_panel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

def admin_panel_kb() -> InlineKeyboardMarkup:
    maint = get_setting("bot_on","1") == "1"
    grp = get_setting("otp_group_on","1") == "1"
    return InlineKeyboardMarkup(inline_keyboard=[
        [cbtn("add firebase","success",callback_data="adm_add_fb"),
         cbtn("bulk firebase","success",callback_data="adm_bulk_fb"),
         cbtn("manage firebases","primary",callback_data="adm_manage_fb")],
        [cbtn("bot statistics","primary",callback_data="adm_stats"),
         cbtn("refer settings","primary",callback_data="adm_refer_set")],
        [cbtn("gift access","success",callback_data="adm_gift"),
         cbtn("access keys","success",callback_data="adm_access_keys")],
        [cbtn("gift codes","success",callback_data="adm_gift_codes"),
         cbtn("broadcast","primary",callback_data="adm_broadcast")],
        [cbtn("otp group","primary",callback_data="adm_set_otp_group"),
         cbtn("add force join","success",callback_data="adm_add_fsub")],
        [cbtn("force join list","primary",callback_data="adm_list_fsub"),
         cbtn("manage admins","primary",callback_data="adm_manage_admins")],
        [cbtn("add balance time","success",callback_data="adm_add_bal_time"),
         cbtn("user manage","primary",callback_data="adm_user_manage")],
        [cbtn("search user","primary",callback_data="adm_search_user"),
         cbtn("ban user","danger",callback_data="adm_ban_user")],
        [cbtn("access control","primary",callback_data="adm_access_ctrl"),
         cbtn("admin logs","primary",callback_data="adm_logs")],
        [cbtn("new user notify","primary",callback_data="adm_new_user_notify"),
         cbtn("system settings","primary",callback_data="adm_sys_settings")],
        [cbtn("group logs: on" if grp else "group logs: off","success" if grp else "danger",callback_data="adm_toggle_otp_group"),
         cbtn("restart","danger",callback_data="adm_restart")],
        [cbtn("maintenance mode: off" if maint else "maintenance mode: on","danger" if not maint else "success",callback_data="adm_toggle_bot"),
         cbtn("back to home","danger",callback_data="back_main")],
    ])

def access_keys_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [cbtn("create key", style="success", callback_data="adm_key_create")],
        [cbtn("show all key", style="primary", callback_data="adm_key_show_all")],
        [cbtn("deleted key", style="danger", callback_data="adm_key_delete_menu")],
        [cbtn("back", style="danger", callback_data="admin_panel")],
    ])

def build_number_card_text(uid, panel_name, chosen):
    phone_val = chosen.get("phone") or "—"
    phone_disp = f"+91 {phone_val}" if phone_val.isdigit() and len(phone_val)==10 else phone_val
    body = (
        "number\n\n"
        f"<code>{html.escape(str(phone_disp))}</code>\n\n"
        "device id\n\n"
        f"<code>{html.escape(str(chosen['id']))}</code>"
    )
    return sc(body)

def number_card_kb(panel_id, device_id, phone):
    return InlineKeyboardMarkup(inline_keyboard=[
        [copybtn("copy number", phone, "success"),
         copybtn("copy device id", device_id, "success")],
        [cbtn("sms history", style="primary", callback_data=f"sms_hist:{panel_id}:{device_id}"),
         cbtn("live messages", style="success", callback_data=f"live_sms:{panel_id}:{device_id}")],
        [cbtn("next number", style="success", callback_data=f"gen_again:{panel_id}"),
         cbtn("report number", style="danger", callback_data=f"rep_num:{panel_id}:{device_id}")],
        [cbtn("back", style="danger", callback_data=f"panel_devs:{panel_id}:0"),
         cbtn("main menu", style="danger", callback_data="back_main")],
    ])

def is_platform_otp(body, sender=""):
    if not body: return False
    b = " ".join(body.lower().split()); sn = (sender or "").lower()
    noise = ("% off","off on","discount","cashback","loan","emi","cibil","shipment","shipped","dispatched","delivery","track","meeting","pre-approved","upgrade now","avl bal","free panel","giveaway")
    if any(w in b for w in noise): return False
    terms = ("otp","one time password","one-time password","verification code","login code","security code","auth code","passcode","telegram")
    if any(w in b for w in terms): return True
    if re.search(r"\b\d{4,8}\b", b) and any(k in (b+" "+sn) for k in ("telegram","whatsapp","google","facebook","instagram","flipkart","amazon","blinkit","otp","verify","auth","login")):
        return True
    return False

async def send_otp_to_group(uid, panel_name, phone, sms):
    if get_setting("otp_group_on","1") != "1": return
    grp = (get_setting("otp_group", DEFAULT_OTP_GROUP) or "").strip()
    if not grp: return
    try: chat: Any = int(grp) if grp.lstrip("-").isdigit() else grp
    except Exception: chat = grp
    u = get_user(uid); utag = format_user_tag(uid, u["username"] if u else "")
    otp_code = extract_otp_code(sms["body"]); masked = mask_phone(phone)
    text = (
        f"<blockquote>"
        f"{sc('new otp received')}\n"
        f"--------------------\n"
        f"{sc('user')}: {utag}\n"
        f"{sc('id')}: <code>{uid}</code>\n"
        f"{sc('server')}: <code>{html.escape(str(panel_name))}</code>\n"
        f"{sc('number')}: <code>{html.escape(str(masked))}</code>\n"
        f"{sc('sender')}: <code>{html.escape(str(sms['sender']))}</code>\n"
        f"{sc('time')}: <code>{html.escape(str(sms['time_fmt']))}</code>\n"
        f"{sc('otp')}: <code>{html.escape(str(otp_code))}</code>\n"
        f"--------------------\n"
        f"{html.escape(str(sms['body']))}"
        f"</blockquote>"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[[cbtn("get otp", style="primary", url=GET_OTP_URL)]])
    try: await bot.send_message(chat_id=chat, text=text, reply_markup=kb, parse_mode="HTML")
    except Exception: pass

async def stop_user_monitor(uid):
    e = active_monitors.pop(uid, None)
    if e:
        t = e.get("task")
        if t and not t.done(): t.cancel()
    w = watchers.pop(uid, None)
    if w:
        t = w.get("task")
        if t and not t.done(): t.cancel()

async def start_user_monitor(uid, panel_row, chosen, card_msg_id):
    await stop_user_monitor(uid)
    device_id = chosen["id"]; phone = chosen["phone"]; started = time.time()
    try: initial = await fetch_device_sms(panel_row, device_id, force_refresh=True)
    except Exception: initial = []
    seen_keys, seen_codes, seen_bodies = set(), set(), set()
    for s in initial:
        bn = " ".join(str(s.get("body","")).lower().split()); sn = str(s.get("sender","")).strip().lower()
        otp_v = extract_otp_code(s.get("body",""))
        bh = hashlib.sha1(f"{sn}|{bn}".encode()).hexdigest()
        seen_keys.add(s.get("key","")); seen_keys.add(bh); seen_bodies.add(bh)
        if otp_v and otp_v != "—": seen_codes.add(otp_v); seen_codes.add(f"{sn}:{otp_v}")
    entry = {"task": None, "panel_id": panel_row["id"], "device_id": device_id, "phone": phone,
             "seen_keys": seen_keys, "seen_codes": seen_codes, "seen_bodies": seen_bodies,
             "all_sms": initial}
    active_monitors[uid] = entry

    async def _send_new_sms(sms):
        otp_v = extract_otp_code(sms.get("body",""))
        msg_text = (
            f"<blockquote>"
            f"{sc('new message received')}\n"
            f"--------------------\n"
            f"{sc('number')}: <code>{html.escape(str(phone))}</code>\n"
            f"{sc('sender')}: <code>{html.escape(str(sms['sender']))}</code>\n"
            f"{sc('otp')}: <code>{html.escape(str(otp_v))}</code>\n"
            f"{sc('time')}: <code>{html.escape(str(sms['time_fmt']))}</code>\n"
            f"--------------------\n"
            f"{html.escape(str(sms['body']))}\n"
            f"--------------------\n"
            f"{sc('server')}: <code>{html.escape(str(panel_row['name']))}</code>"
            f"</blockquote>"
        )
        kb = InlineKeyboardMarkup(inline_keyboard=[[cbtn("get otp", style="primary", url=GET_OTP_URL)]])
        await bot.send_message(chat_id=uid, parse_mode="HTML", text=msg_text, reply_markup=kb)

    async def _loop():
        try:
            while time.time() - started < SESSION_SECONDS:
                await asyncio.sleep(POLL_INTERVAL_SEC)
                if active_monitors.get(uid) is not entry: return
                try: sms_list = await fetch_device_sms(panel_row, device_id, force_refresh=True)
                except Exception: continue
                entry["all_sms"] = sms_list
                for sms in sms_list:
                    bn = " ".join(str(sms.get("body","")).lower().split()); sn = str(sms.get("sender","")).strip().lower()
                    otp_v = extract_otp_code(sms.get("body",""))
                    bh = hashlib.sha1(f"{sn}|{bn}".encode()).hexdigest()
                    if (sms.get("key","") in entry["seen_keys"] or bh in entry["seen_bodies"] or
                        (otp_v and otp_v != "—" and (otp_v in entry["seen_codes"] or f"{sn}:{otp_v}" in entry["seen_codes"]))):
                        continue
                    ts_raw = str(sms.get("ts_sort","")).strip()
                    if ts_raw.replace(".","",1).isdigit():
                        ts_v = float(ts_raw)
                        if ts_v > 1e11: ts_v /= 1000
                        if ts_v > 1e9 and ts_v < (started - 1):
                            entry["seen_keys"].add(sms.get("key","")); entry["seen_bodies"].add(bh)
                            if otp_v and otp_v != "—": entry["seen_codes"].add(otp_v); entry["seen_codes"].add(f"{sn}:{otp_v}")
                            continue
                    entry["seen_keys"].add(sms.get("key","")); entry["seen_bodies"].add(bh)
                    if otp_v and otp_v != "—": entry["seen_codes"].add(otp_v); entry["seen_codes"].add(f"{sn}:{otp_v}")
                    conn = db_conn()
                    conn.execute("INSERT INTO history(user_id, phone, device_id, panel_name, otp_text, created_at) VALUES(?,?,?,?,?,?)",
                                 (uid, phone, device_id, panel_row["name"], sms["body"][:300], time.time()))
                    conn.commit(); conn.close()
                    await _send_new_sms(sms)
                    await send_otp_to_group(uid, panel_row["name"], phone, sms)
            await bot.send_message(chat_id=uid, text=sc(
                "session expired\n--------------------\ntime limit: 10:00 minutes\nany new message on this number will still be sent."))
        except asyncio.CancelledError: return
        finally:
            if active_monitors.get(uid) is entry: active_monitors.pop(uid, None)

    entry["task"] = asyncio.create_task(_loop())

    watcher = {"task": None, "panel_row": panel_row, "device_id": device_id, "phone": phone,
               "seen_keys": set(seen_keys), "seen_bodies": set(seen_bodies), "seen_codes": set(seen_codes)}
    watchers[uid] = watcher

    async def _watch():
        try:
            while watchers.get(uid) is watcher:
                await asyncio.sleep(POLL_INTERVAL_SEC + 2)
                if watchers.get(uid) is not watcher: return
                try: sms_list = await fetch_device_sms(panel_row, device_id, force_refresh=True)
                except Exception: continue
                if watchers.get(uid) is not watcher: return
                if active_monitors.get(uid) is entry:
                    watcher["seen_keys"] = set(entry["seen_keys"])
                    watcher["seen_bodies"] = set(entry["seen_bodies"])
                    watcher["seen_codes"] = set(entry["seen_codes"])
                    continue
                for sms in sms_list:
                    bn = " ".join(str(sms.get("body","")).lower().split()); sn = str(sms.get("sender","")).strip().lower()
                    otp_v = extract_otp_code(sms.get("body",""))
                    bh = hashlib.sha1(f"{sn}|{bn}".encode()).hexdigest()
                    if (sms.get("key","") in watcher["seen_keys"] or bh in watcher["seen_bodies"] or
                        (otp_v and otp_v != "—" and (otp_v in watcher["seen_codes"] or f"{sn}:{otp_v}" in watcher["seen_codes"]))):
                        continue
                    watcher["seen_keys"].add(sms.get("key","")); watcher["seen_bodies"].add(bh)
                    if otp_v and otp_v != "—": watcher["seen_codes"].add(otp_v); watcher["seen_codes"].add(f"{sn}:{otp_v}")
                    conn = db_conn()
                    conn.execute("INSERT INTO history(user_id, phone, device_id, panel_name, otp_text, created_at) VALUES(?,?,?,?,?,?)",
                                 (uid, phone, device_id, panel_row["name"], sms["body"][:300], time.time()))
                    conn.commit(); conn.close()
                    await _send_new_sms(sms)
        except asyncio.CancelledError: return

    watcher["task"] = asyncio.create_task(_watch())

async def gatekeep(uid: int, msg: Optional[Message], state: FSMContext) -> bool:
    if msg is None: return False
    if is_banned(uid):
        await msg.answer(sc("you are banned from this bot.")); return False
    if not is_admin(uid) and get_setting("bot_on","1") != "1":
        await msg.answer(sc(f"maintenance mode\nbot: {BOT_NAME}\nstatus: under maintenance\nplease try again later."))
        return False
    if not await force_join_gate(msg, uid): return False
    row = get_user(uid)
    if not is_admin(uid) and get_setting("captcha_on","0") == "1" and (not row or row["verified"] == 0):
        a, b = random.randint(2,9), random.randint(2,9)
        pending_captcha[uid] = a+b
        await state.set_state(UserStates.waiting_captcha)
        await msg.answer(sc(f"captcha verify: {a} + {b} = ?"))
        return False
    return True

async def show_main_menu(uid: int, target: Optional[Message], edit: bool = False):
    if target is None: return
    row = get_user(uid)
    acc = format_access(uid)
    refs = int(row["ref_count"]) if row and row["ref_count"] is not None else 0
    name = (row["full_name"] if row and row["full_name"] else "") or str(uid)
    safe = name.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    text = sc(
        f"{BOT_NAME} | active\n\n"
        f"welcome, {safe}\n"
        f"access time: {acc}\n"
        f"referrals: {refs}\n\n"
        "choose an option below")
    if edit: await safe_edit(target, text, main_menu_kb(uid), parse_mode="HTML")
    else: await target.answer(text, reply_markup=main_menu_kb(uid), parse_mode="HTML")

def build_admin_dashboard_text() -> str:
    conn = db_conn()
    fb = len(conn.execute("SELECT id FROM firebases").fetchall())
    adm = len(conn.execute("SELECT user_id FROM admins").fetchall())
    usr = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    banned = conn.execute("SELECT COUNT(*) AS c FROM users WHERE banned = 1").fetchone()["c"]
    with_acc = conn.execute("SELECT COUNT(*) AS c FROM users WHERE access_until > ? OR unlimited = 1", (time.time(),)).fetchone()["c"]
    sent = conn.execute("SELECT COUNT(*) AS c FROM history").fetchone()["c"]
    fsub = conn.execute("SELECT COUNT(*) AS c FROM fsub_channels").fetchone()["c"]
    gc = conn.execute("SELECT COUNT(*) AS c FROM gift_codes").fetchone()["c"]
    keys = conn.execute("SELECT COUNT(*) AS c FROM access_keys WHERE active = 1").fetchone()["c"]
    conn.close()
    bot_on = get_setting("bot_on","1") == "1"
    grp = get_setting("otp_group_on","1") == "1"
    ref = get_setting("ref_on","1") == "1"
    cap = get_setting("captcha_on","0") == "1"
    return sc(
        "admin panel\n\n"
        f"bot: {BOT_NAME}\n"
        f"admins: {', '.join(str(x) for x in ADMIN_IDS)}\n"
        "--------------------\n"
        f"total users: {usr}\n"
        f"active users: {with_acc}\n"
        f"banned users: {banned}\n"
        f"firebases: {fb}\n"
        f"admin count: {adm}\n"
        f"total otps: {sent}\n"
        f"force join: {fsub}\n"
        f"gift codes: {gc}\n"
        f"access keys: {keys}\n"
        f"active monitors: {len(active_monitors)}\n"
        f"active watchers: {len(watchers)}\n"
        "--------------------\n"
        f"bot status: {'online' if bot_on else 'maintenance'}\n"
        f"group logs: {'on' if grp else 'off'}\n"
        f"refer: {'on' if ref else 'off'}\n"
        f"captcha: {'on' if cap else 'off'}\n")

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    u = message.from_user
    if not u: return
    payload = ""
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) > 1: payload = parts[1].strip()
    ref_id = 0
    if payload.startswith("ref_") and payload[4:].isdigit(): ref_id = int(payload[4:])
    is_new = upsert_user(u.id, u.username or "", u.full_name or "", referred_by=ref_id)
    if is_new and get_setting("new_user_notify","1") == "1" and u.id != OWNER_ID:
        try: await bot.send_message(chat_id=OWNER_ID, text=sc(f"new user: {u.id} | {u.full_name}"))
        except Exception: pass
    if is_new and ref_id and get_setting("ref_on","1") == "1":
        conn = db_conn()
        rr = conn.execute("SELECT user_id FROM users WHERE user_id = ?", (ref_id,)).fetchone()
        conn.close()
        if rr:
            conn = db_conn()
            conn.execute("UPDATE users SET ref_count = COALESCE(ref_count,0) + 1 WHERE user_id = ?", (ref_id,))
            conn.commit(); conn.close()
            new_acc = gift_user_access(ref_id, REFERRAL_HOURS)
            try: await bot.send_message(chat_id=ref_id, text=sc(f"referral reward: +{REFERRAL_HOURS} hour access\nnew access: {new_acc}"))
            except Exception: pass
    if not await gatekeep(u.id, message, state): return
    caption = qt(sc(
        f"welcome {html.escape(u.first_name or 'user')}!\n\n"
        "this bot gives you access to device numbers and ids.\n"
        "use the menu below to continue.\n\n"
        f"credits: {CREDITS}"))
    try: await message.reply_photo(photo=WELCOME_IMAGE, caption=caption, reply_markup=main_menu_kb(u.id), parse_mode="HTML")
    except Exception: await message.answer(caption, reply_markup=main_menu_kb(u.id), parse_mode="HTML")

@dp.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    await state.clear()
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(sc("unknown command")); return
    await message.answer(build_admin_dashboard_text(), reply_markup=admin_panel_kb())

@dp.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    await state.clear()
    if not message.from_user: return
    upsert_user(message.from_user.id, message.from_user.username or "", message.from_user.full_name or "")
    if not await gatekeep(message.from_user.id, message, state): return
    await show_main_menu(message.from_user.id, message)

@dp.message(Command("claim"))
async def cmd_claim(message: Message, state: FSMContext):
    await state.clear()
    if not message.from_user: return
    upsert_user(message.from_user.id, message.from_user.username or "", message.from_user.full_name or "")
    if not await gatekeep(message.from_user.id, message, state): return
    await state.set_state(UserStates.waiting_claim_key)
    await message.answer(sc("send your access key to claim it."), reply_markup=back_kb())

@dp.message(UserStates.waiting_captcha)
async def handle_captcha(message: Message, state: FSMContext):
    if not message.from_user: return
    uid = message.from_user.id
    exp = pending_captcha.get(uid)
    try: ans = int((message.text or "").strip())
    except ValueError:
        await message.answer(sc("send a number")); return
    if exp is not None and ans == exp:
        pending_captcha.pop(uid, None)
        conn = db_conn(); conn.execute("UPDATE users SET verified = 1 WHERE user_id = ?", (uid,))
        conn.commit(); conn.close(); await state.clear()
        await message.answer(sc("captcha verified"))
        await show_main_menu(uid, message)
    else:
        await message.answer(sc("wrong answer, try again"))

@dp.callback_query(F.data == "back_main")
async def cb_back_main(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    u = cb.from_user
    upsert_user(u.id, u.username or "", u.full_name or "")
    msg = cb.message if isinstance(cb.message, Message) else None
    if not await gatekeep(u.id, msg, state): await safe_answer_cb(cb); return
    await show_main_menu(u.id, msg, edit=True)
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "fj:check")
async def cb_fj_check(cb: CallbackQuery, state: FSMContext):
    uid = cb.from_user.id
    missing = await check_force_join(uid)
    if not missing:
        msg = cb.message if isinstance(cb.message, Message) else None
        await safe_edit(msg, sc("thank you for joining you can use our bot now."), main_menu_kb(uid))
        await safe_answer_cb(cb)
    else:
        await safe_answer_cb(cb, sc("still missing some channels"), alert=True)

@dp.callback_query(F.data == "refer_menu")
async def cb_refer_menu(cb: CallbackQuery):
    uid = cb.from_user.id
    me = await bot.get_me(); bot_un = me.username or "bot"
    row = get_user(uid); ref_cnt = int(row["ref_count"]) if row and row["ref_count"] is not None else 0
    link = f"https://t.me/{bot_un}?start=ref_{uid}"
    text = sc(
        "refer and earn\n\n"
        f"each referral gives {REFERRAL_HOURS} hour access.\n"
        f"your referrals: {ref_cnt}\n\n"
        f"your link:\n{link}")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [cbtn("share link", style="success", url=f"https://t.me/share/url?url={link}")],
        [cbtn("back", style="danger", callback_data="back_main")]])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, text, kb); await safe_answer_cb(cb)

@dp.callback_query(F.data == "claim_key")
async def cb_claim_key(cb: CallbackQuery, state: FSMContext):
    await state.set_state(UserStates.waiting_claim_key)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(
            sc("claim access key\n\nenter your 12-character access key\nexample: WBH-UGH-YBV-THF"),
            reply_markup=back_kb())
    await safe_answer_cb(cb)

@dp.message(UserStates.waiting_claim_key)
async def st_claim_key(message: Message, state: FSMContext):
    if not message.from_user: return
    uid = message.from_user.id
    key = (message.text or "").strip().upper()
    await state.clear()
    conn = db_conn()
    r = conn.execute("SELECT * FROM access_keys WHERE key = ?", (key,)).fetchone()
    if not r or int(r["uses_left"] or 0) <= 0 or int(r["active"] or 0) == 0:
        conn.close(); await message.answer(sc("invalid or expired access key"), reply_markup=back_kb()); return
    already = conn.execute("SELECT 1 FROM key_claims WHERE key = ? AND user_id = ?", (key, uid)).fetchone()
    if already:
        conn.close(); await message.answer(sc("you already claimed this key"), reply_markup=back_kb()); return
    min_refs = int(r["min_refs"] or 0) if "min_refs" in r.keys() else 0
    if min_refs > 0 and not is_admin(uid):
        u_row = conn.execute("SELECT ref_count FROM users WHERE user_id = ?", (uid,)).fetchone()
        u_refs = int(u_row["ref_count"] or 0) if u_row else 0
        if u_refs < min_refs:
            conn.close()
            await message.answer(
                sc(f"you need {min_refs} referrals to claim this key.\nyour referrals: {u_refs}"),
                reply_markup=back_kb())
            return
    rem = int(r["uses_left"]) - 1
    conn.execute("UPDATE access_keys SET uses_left = ? WHERE key = ?", (rem, key))
    conn.execute("INSERT INTO key_claims(key, user_id, claimed_at) VALUES(?,?,?)", (key, uid, time.time()))
    conn.commit(); conn.close()
    hrs = float(r["hours"] or 1)
    new_acc = gift_user_access(uid, hrs)
    await message.answer(
        sc(f"access key claimed\nkey: {key}\naccess added: {format_hours_label(hrs)}\nnew access: {new_acc}"),
        reply_markup=back_kb())
    try: await bot.send_message(chat_id=OWNER_ID, text=sc(f"access key claimed: {key} by {uid}"))
    except Exception: pass

@dp.callback_query(F.data == "search_number")
async def cb_search_number(cb: CallbackQuery, state: FSMContext):
    if not can_get_number(cb.from_user.id):
        await safe_answer_cb(cb, no_access_text(), alert=True); return
    await state.set_state(UserStates.waiting_search_number)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("send number or last 4-6 digits"), reply_markup=back_kb())
    await safe_answer_cb(cb)

@dp.message(UserStates.waiting_search_number)
async def st_search_number(message: Message, state: FSMContext):
    if not message.from_user: return
    uid = message.from_user.id
    mode_used = can_get_number(uid)
    await state.clear()
    if not mode_used:
        await message.answer(no_access_text(), reply_markup=back_kb()); return
    q = re.sub(r"\D", "", (message.text or "").strip())
    if len(q) < 3:
        await message.answer(sc("send at least 3 digits"), reply_markup=back_kb()); return
    conn = db_conn()
    panels = conn.execute("SELECT * FROM firebases ORDER BY id ASC").fetchall()
    conn.close()
    for p in panels:
        try: devices = await fetch_panel_devices(p)
        except Exception: continue
        match = next((d for d in devices if q in d["phone"] or q in d["id"]), None)
        if match:
            await show_number_card(uid, p, match, edit_msg=None); return
    await message.answer(sc("no number found for this query"), reply_markup=back_kb())

@dp.callback_query(F.data == "gift_code")
async def cb_gift_code(cb: CallbackQuery, state: FSMContext):
    await state.set_state(UserStates.waiting_redeem_code)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(
            sc("gift code redeem\n\nenter your promo or gift code below:\n(if you have an access key, use claim key button)"),
            reply_markup=back_kb())
    await safe_answer_cb(cb)

@dp.message(UserStates.waiting_redeem_code)
async def st_redeem_code(message: Message, state: FSMContext):
    if not message.from_user: return
    code = (message.text or "").strip().upper()
    await state.clear()
    uid = message.from_user.id
    conn = db_conn()
    r = conn.execute("SELECT * FROM gift_codes WHERE code = ?", (code,)).fetchone()
    if not r or int(r["uses_left"] or 0) <= 0 or int(r["active"] or 0) == 0:
        conn.close(); await message.answer(sc("invalid gift code"), reply_markup=back_kb()); return
    already = conn.execute("SELECT 1 FROM gift_claims WHERE code = ? AND user_id = ?", (code, uid)).fetchone()
    if already:
        conn.close(); await message.answer(sc("you already used this code"), reply_markup=back_kb()); return
    rem = max(0, int(r["uses_left"]) - 1)
    conn.execute("UPDATE gift_codes SET uses_left = ? WHERE code = ?", (rem, code))
    conn.execute("INSERT INTO gift_claims(code, user_id, claimed_at) VALUES(?,?,?)", (code, uid, time.time()))
    conn.commit(); conn.close()
    g_hrs = float(r["hours"] or 0)
    if g_hrs > 0: gift_user_access(uid, g_hrs)
    await message.answer(sc(f"gift code claimed\ncode: {code}\nhours added: +{g_hrs}\naccess time: {format_access(uid)}"), reply_markup=back_kb())

@dp.callback_query(F.data == "all_history")
async def cb_all_history(cb: CallbackQuery):
    uid = cb.from_user.id
    conn = db_conn()
    rows = conn.execute("SELECT phone, panel_name, otp_text FROM history WHERE user_id = ? ORDER BY id DESC LIMIT 10", (uid,)).fetchall()
    conn.close()
    if not rows: await safe_answer_cb(cb, sc("no otp history yet"), alert=True); return
    lines = [sc("all history (last 10)")]
    for i, r in enumerate(rows, 1):
        lines.append(
            f"<blockquote>"
            f"{sc(str(i) + '. ' + str(r['phone']) + ' (' + str(r['panel_name']) + ')')}\n"
            f"{html.escape(str(r['otp_text']))}"
            f"</blockquote>"
        )
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer("\n\n".join(lines), reply_markup=back_kb(), parse_mode="HTML")
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "my_usage")
async def cb_my_usage(cb: CallbackQuery):
    uid = cb.from_user.id
    conn = db_conn()
    rows = conn.execute("SELECT panel_name, device_id, phone FROM usage_log WHERE user_id = ? ORDER BY id DESC LIMIT 20", (uid,)).fetchall()
    conn.close()
    if not rows: await safe_answer_cb(cb, sc("no usage yet"), alert=True); return
    lines = [sc("my usage (last 20)")]
    for i, r in enumerate(rows, 1):
        lines.append(sc(f"{i}. db: {r['panel_name']}\ndevice: {r['device_id']}\nnumber: {r['phone']}"))
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer("\n\n".join(lines), reply_markup=back_kb())
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "updates_info")
async def cb_updates_info(cb: CallbackQuery):
    ch = (get_setting("update_channel", DEFAULT_UPDATE_CHANNEL) or "").strip()
    ch_url = _normalize_tg_url(ch) or DEFAULT_UPDATE_CHANNEL
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [cbtn("open update channel", style="success", url=ch_url)],
        [cbtn("back", style="danger", callback_data="back_main")]])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc("click below to join the update channel"), kb)
    await safe_answer_cb(cb)

def pick_best_device(devices, exclude_id=""):
    pool = [d for d in devices if d["id"] != exclude_id] or devices
    wpo = [d for d in pool if d["phone"] != "—" and d["online"]]
    if wpo: return random.choice(wpo)
    wp = [d for d in pool if d["phone"] != "—"]
    if wp: return random.choice(wp)
    return random.choice([d for d in pool if d["online"]] or pool)

async def show_number_card(uid, panel_row, chosen, edit_msg=None):
    if chosen.get("phone") == "—":
        try:
            probe = await fetch_device_sms(panel_row, chosen["id"], force_refresh=False)
            p = _phone_from_sms(probe)
            if p: chosen = {**chosen, "phone": p}
        except Exception: pass
    log_usage(uid, panel_row["name"], chosen["id"], chosen.get("phone","—"))
    text = build_number_card_text(uid, panel_row["name"], chosen)
    kb = number_card_kb(panel_row["id"], chosen["id"], chosen.get("phone","—"))
    if edit_msg is not None:
        await safe_edit(edit_msg, text, kb, parse_mode="HTML")
        try: mid = edit_msg.message_id
        except Exception: mid = 0
    else:
        sent = await bot.send_message(chat_id=uid, text=text, reply_markup=kb, parse_mode="HTML")
        mid = sent.message_id
    await start_user_monitor(uid, panel_row, chosen, mid)

@dp.callback_query(F.data == "device_panels")
async def cb_device_panels(cb: CallbackQuery):
    uid = cb.from_user.id
    if not can_get_number(uid):
        await safe_answer_cb(cb, no_access_text(), alert=True); return
    conn = db_conn()
    panels = conn.execute("SELECT id, name FROM firebases ORDER BY id ASC").fetchall()
    conn.close()
    if not panels: await safe_answer_cb(cb, sc("no firebase panel added yet"), alert=True); return
    kb = [[cbtn(p["name"], style="primary", callback_data=f"panel_devs:{p['id']}:0")] for p in panels]
    kb.append([cbtn("back", style="danger", callback_data="back_main")])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc("firebase panels\nselect a panel:"), InlineKeyboardMarkup(inline_keyboard=kb))
    await safe_answer_cb(cb)

@dp.callback_query(F.data.startswith("panel_devs:"))
async def cb_panel_devices(cb: CallbackQuery):
    uid = cb.from_user.id
    if not can_get_number(uid):
        await safe_answer_cb(cb, no_access_text(), alert=True); return
    _, pid_s, page_s = cb.data.split(":"); pid, page = int(pid_s), int(page_s)
    conn = db_conn()
    panel = conn.execute("SELECT * FROM firebases WHERE id = ?", (pid,)).fetchone()
    conn.close()
    if not panel: await safe_answer_cb(cb, sc("panel not found"), alert=True); return
    try: devices = await fetch_panel_devices(panel)
    except Exception as e:
        await safe_answer_cb(cb, sc(f"firebase error: {type(e).__name__}"), alert=True); return
    if not devices:
        await safe_answer_cb(cb, sc("no devices found in this firebase"), alert=True); return
    devices.sort(key=lambda d: (d["phone"]=="—", not d["online"]))
    per, start = 8, page*8
    chunk = devices[start:start+per]
    kb = []
    for d in chunk:
        dot = "online" if d["online"] else "offline"
        disp = d["phone"] if d["phone"] != "—" else f"id:{d['id'][:12]}"
        kb.append([cbtn(f"{disp} [{dot}]", style="primary", callback_data=f"pick_dev:{pid}:{d['id']}")])
    nav = []
    if page > 0: nav.append(cbtn("prev", style="primary", callback_data=f"panel_devs:{pid}:{page-1}"))
    if start+per < len(devices): nav.append(cbtn("next", style="primary", callback_data=f"panel_devs:{pid}:{page+1}"))
    if nav: kb.append(nav)
    kb.append([cbtn("next number", style="success", callback_data=f"gen_again:{pid}")])
    kb.append([cbtn("back", style="danger", callback_data="device_panels")])
    wnum = sum(1 for d in devices if d["phone"] != "—")
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc(f"{panel['name']} — devices ({len(devices)} | numbers: {wnum})"),
                    InlineKeyboardMarkup(inline_keyboard=kb))
    await safe_answer_cb(cb)

@dp.callback_query(F.data.startswith("pick_dev:"))
async def cb_pick_device(cb: CallbackQuery):
    uid = cb.from_user.id
    if not can_get_number(uid):
        await safe_answer_cb(cb, no_access_text(), alert=True); return
    _, pid_s, dev_id = cb.data.split(":", 2)
    conn = db_conn()
    panel = conn.execute("SELECT * FROM firebases WHERE id = ?", (int(pid_s),)).fetchone()
    conn.close()
    if not panel: await safe_answer_cb(cb, sc("panel not found"), alert=True); return
    try: devices = await fetch_panel_devices(panel)
    except Exception as e:
        await safe_answer_cb(cb, sc(f"firebase error: {type(e).__name__}"), alert=True); return
    chosen = next((d for d in devices if d["id"] == dev_id), None)
    if not chosen: await safe_answer_cb(cb, sc("device not found"), alert=True); return
    await safe_answer_cb(cb)
    msg = cb.message if isinstance(cb.message, Message) else None
    await show_number_card(uid, panel, chosen, edit_msg=msg)

@dp.callback_query(F.data == "gen_random")
async def cb_gen_random(cb: CallbackQuery):
    uid = cb.from_user.id
    if not can_get_number(uid):
        await safe_answer_cb(cb, no_access_text(), alert=True); return
    conn = db_conn()
    panels = conn.execute("SELECT * FROM firebases ORDER BY id ASC").fetchall()
    conn.close()
    if not panels: await safe_answer_cb(cb, sc("no firebase added yet"), alert=True); return
    panel = random.choice(panels)
    try: devices = await fetch_panel_devices(panel)
    except Exception as e:
        await safe_answer_cb(cb, sc(f"firebase error: {type(e).__name__}"), alert=True); return
    if not devices: await safe_answer_cb(cb, sc("no device found"), alert=True); return
    chosen = pick_best_device(devices)
    await safe_answer_cb(cb)
    msg = cb.message if isinstance(cb.message, Message) else None
    await show_number_card(uid, panel, chosen, edit_msg=msg)

@dp.callback_query(F.data.startswith("gen_again:"))
async def cb_gen_again(cb: CallbackQuery):
    uid = cb.from_user.id
    if not can_get_number(uid):
        await safe_answer_cb(cb, no_access_text(), alert=True); return
    pid = int(cb.data.split(":")[1])
    conn = db_conn()
    panel = conn.execute("SELECT * FROM firebases WHERE id = ?", (pid,)).fetchone()
    conn.close()
    if not panel: await safe_answer_cb(cb, sc("panel not found"), alert=True); return
    try: devices = await fetch_panel_devices(panel)
    except Exception as e:
        await safe_answer_cb(cb, sc(f"firebase error: {type(e).__name__}"), alert=True); return
    if not devices: await safe_answer_cb(cb, sc("device not found"), alert=True); return
    prev = (active_monitors.get(uid) or {}).get("device_id","")
    chosen = pick_best_device(devices, exclude_id=prev)
    await safe_answer_cb(cb)
    msg = cb.message if isinstance(cb.message, Message) else None
    await show_number_card(uid, panel, chosen, edit_msg=msg)

@dp.callback_query(F.data.startswith("live_sms:"))
async def cb_live_sms(cb: CallbackQuery):
    _, pid_s, dev_id = cb.data.split(":", 2)
    conn = db_conn()
    panel = conn.execute("SELECT * FROM firebases WHERE id = ?", (int(pid_s),)).fetchone()
    conn.close()
    if not panel: await safe_answer_cb(cb, sc("panel not found"), alert=True); return
    entry = active_monitors.get(cb.from_user.id)
    if entry and entry.get("device_id") == dev_id and entry.get("all_sms"):
        sms_list = entry["all_sms"]
    else:
        try: sms_list = await fetch_device_sms(panel, dev_id, force_refresh=True)
        except Exception as e:
            await safe_answer_cb(cb, sc(f"firebase error: {type(e).__name__}"), alert=True); return
    recent = sms_list[-15:][::-1]
    if not recent:
        await safe_answer_cb(cb, sc("no live messages found"), alert=True); return
    header = f"<blockquote>{sc('live messages')}\n{sc(f'messages: {len(recent)}')}</blockquote>"
    blocks = [header]
    for i, s in enumerate(recent, 1):
        blocks.append(
            f"<blockquote>"
            f"{sc(f'msg #{i}')} — <code>{html.escape(str(s['time_fmt']))}</code>\n"
            f"{sc('from')}: <code>{html.escape(str(s['sender']))}</code>\n"
            f"{html.escape(str(s['body']))}"
            f"</blockquote>"
        )
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        full_text = "\n\n".join(blocks)
        if len(full_text) <= 3900:
            await msg.answer(full_text, reply_markup=back_kb(f"panel_devs:{pid_s}:0"), parse_mode="HTML")
        else:
            chunk = ""
            for b in blocks:
                if len(chunk) + len(b) + 2 > 3900:
                    await msg.answer(chunk, parse_mode="HTML")
                    chunk = b
                else:
                    chunk = f"{chunk}\n\n{b}" if chunk else b
            if chunk:
                await msg.answer(chunk, reply_markup=back_kb(f"panel_devs:{pid_s}:0"), parse_mode="HTML")
    await safe_answer_cb(cb)

@dp.callback_query(F.data.startswith("sms_hist:"))
async def cb_sms_history(cb: CallbackQuery):
    await safe_answer_cb(cb, sc("loading sms history..."))
    _, pid_s, dev_id = cb.data.split(":", 2)
    conn = db_conn()
    panel = conn.execute("SELECT * FROM firebases WHERE id = ?", (int(pid_s),)).fetchone()
    conn.close()
    if not panel:
        msg = cb.message if isinstance(cb.message, Message) else None
        if msg: await msg.answer(sc("panel not found"), reply_markup=back_kb(f"panel_devs:{pid_s}:0"))
        return
    try:
        devices, sms_list = await asyncio.gather(
            fetch_panel_devices(panel),
            fetch_device_sms(panel, dev_id, force_refresh=True)
        )
        di = next((d for d in devices if d["id"] == dev_id), None)
        phone_str = di["phone"] if di else dev_id
    except Exception as e:
        msg = cb.message if isinstance(cb.message, Message) else None
        if msg: await msg.answer(sc(f"firebase error: {type(e).__name__}"), reply_markup=back_kb(f"panel_devs:{pid_s}:0"))
        return
    recent = sms_list[-15:][::-1]
    if not recent:
        msg = cb.message if isinstance(cb.message, Message) else None
        if msg: await msg.answer(sc("no sms found on this device"), reply_markup=back_kb(f"panel_devs:{pid_s}:0"))
        return
    header = (
        f"<blockquote>"
        f"{sc('sms history')}\n"
        f"{sc('number')}: <code>{html.escape(str(phone_str))}</code> | {sc('messages')}: {len(recent)}"
        f"</blockquote>"
    )
    blocks = [header]
    for i, s in enumerate(recent, 1):
        blocks.append(
            f"<blockquote>"
            f"{sc(f'msg #{i}')} — <code>{html.escape(str(s['time_fmt']))}</code>\n"
            f"{sc('from')}: <code>{html.escape(str(s['sender']))}</code>\n"
            f"{html.escape(str(s['body']))}"
            f"</blockquote>"
        )
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        full_text = "\n\n".join(blocks)
        if len(full_text) <= 3900:
            await msg.answer(full_text, reply_markup=back_kb(f"panel_devs:{pid_s}:0"), parse_mode="HTML")
        else:
            chunk = ""
            for b in blocks:
                if len(chunk) + len(b) + 2 > 3900:
                    await msg.answer(chunk, parse_mode="HTML")
                    chunk = b
                else:
                    chunk = f"{chunk}\n\n{b}" if chunk else b
            if chunk:
                await msg.answer(chunk, reply_markup=back_kb(f"panel_devs:{pid_s}:0"), parse_mode="HTML")

@dp.callback_query(F.data.startswith("rep_num:"))
async def cb_report_number(cb: CallbackQuery):
    _, pid_s, dev_id = cb.data.split(":", 2)
    u = cb.from_user
    who = f"@{u.username}" if u.username else u.full_name or str(u.id)
    for aid in ADMIN_IDS:
        try: await bot.send_message(chat_id=aid, text=sc(f"number reported\nuser: {who} ({u.id})\ndevice id: {dev_id}\npanel id: {pid_s}"))
        except Exception: pass
    await safe_answer_cb(cb, sc("report sent"), alert=True)

@dp.callback_query(F.data == "admin_panel")
async def cb_admin_panel(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    if not is_admin(cb.from_user.id):
        await safe_answer_cb(cb, sc("unknown button"), alert=True); return
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, build_admin_dashboard_text(), admin_panel_kb())
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_add_fb")
async def cb_adm_add_fb(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_fb_name)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("send panel name (e.g. FB1)"), reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_fb_name)
async def st_fb_name(message: Message, state: FSMContext):
    name = (message.text or "").strip()
    if not name: await message.answer(sc("send a valid name")); return
    await state.update_data(fb_name=name)
    await state.set_state(AdminStates.waiting_fb_url)
    await message.answer(sc("send firebase realtime db url"))

@dp.message(AdminStates.waiting_fb_url)
async def st_fb_url(message: Message, state: FSMContext):
    url = (message.text or "").strip()
    if not url.startswith("http"): await message.answer(sc("send a valid https url")); return
    await state.update_data(fb_url=url)
    await state.set_state(AdminStates.waiting_fb_auth)
    await message.answer(sc("send firebase auth secret, or 'skip' if public"))

@dp.message(AdminStates.waiting_fb_auth)
async def st_fb_auth(message: Message, state: FSMContext):
    raw = (message.text or "").strip()
    auth = "" if raw.lower() == "skip" else raw
    data = await state.get_data()
    conn = db_conn()
    conn.execute("INSERT INTO firebases(name, db_url, auth_token, created_at) VALUES(?,?,?,?) ON CONFLICT(name) DO UPDATE SET db_url=excluded.db_url, auth_token=excluded.auth_token",
                 (data["fb_name"], data["fb_url"], auth, time.time()))
    conn.commit(); conn.close()
    await state.clear()
    await message.answer(sc(f"firebase panel {data['fb_name']} saved"), reply_markup=admin_panel_kb())
    await firebase_report_to_chat(message.chat.id, [data["fb_name"]])

@dp.callback_query(F.data == "adm_bulk_fb")
async def cb_adm_bulk_fb(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_fb_bulk)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(sc("send firebase urls, one per line.\nformat: name | url | auth (auth optional, use 'skip' or leave out)"),
                         reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_fb_bulk)
async def st_fb_bulk(message: Message, state: FSMContext):
    await state.clear()
    raw = (message.text or "").strip()
    if not raw:
        await message.answer(sc("no urls provided"), reply_markup=admin_panel_kb()); return
    added = []
    for i, line in enumerate(raw.splitlines(), 1):
        line = line.strip()
        if not line: continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 1: name, url, auth = f"FB{i}", parts[0], ""
        elif len(parts) == 2: name, url, auth = parts[0], parts[1], ""
        else: name, url, auth = parts[0], parts[1], ("" if parts[2].lower()=="skip" else parts[2])
        if not url.startswith("http"): continue
        conn = db_conn()
        conn.execute("INSERT INTO firebases(name, db_url, auth_token, created_at) VALUES(?,?,?,?) ON CONFLICT(name) DO UPDATE SET db_url=excluded.db_url, auth_token=excluded.auth_token",
                     (name, url, auth, time.time()))
        conn.commit(); conn.close()
        added.append(name)
    await message.answer(sc(f"bulk firebase added: {len(added)} sources"), reply_markup=admin_panel_kb())
    if added: await firebase_report_to_chat(message.chat.id, added)

async def firebase_report_to_chat(chat_id: int, names: List[str]):
    conn = db_conn()
    rows = conn.execute(f"SELECT id, name, db_url, auth_token FROM firebases WHERE name IN ({','.join(['?']*len(names))})", names).fetchall()
    conn.close()
    lines = [sc("firebase report")]
    total_nums = 0; total_online = 0
    for r in rows:
        try:
            devs = await fetch_panel_devices(r, force_refresh=True)
            with_num = sum(1 for d in devs if d["phone"] != "—")
            online = sum(1 for d in devs if d["online"])
            total_nums += with_num; total_online += online
            lines.append(sc(f"{r['name']}: {len(devs)} devices | {with_num} numbers | {online} online"))
        except Exception as e:
            lines.append(sc(f"{r['name']}: error ({type(e).__name__})"))
    lines.insert(1, sc(f"total numbers: {total_nums} | total online: {total_online}"))
    try: await bot.send_message(chat_id=chat_id, text="\n".join(lines), reply_markup=back_kb("admin_panel"))
    except Exception: pass

@dp.callback_query(F.data == "adm_manage_fb")
async def cb_adm_manage_fb(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT id, name, db_url FROM firebases ORDER BY id ASC").fetchall()
    conn.close()
    if not rows: await safe_answer_cb(cb, sc("no firebase saved yet"), alert=True); return
    kb = [[cbtn(r["name"], style="primary", callback_data=f"panel_devs:{r['id']}:0"),
           cbtn("delete", style="danger", callback_data=f"adm_del_fb:{r['id']}")] for r in rows]
    kb.append([cbtn("back", style="danger", callback_data="admin_panel")])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc("manage firebases"), InlineKeyboardMarkup(inline_keyboard=kb))
    await safe_answer_cb(cb)

@dp.callback_query(F.data.startswith("adm_del_fb:"))
async def cb_adm_del_fb(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    fid = int(cb.data.split(":")[1])
    conn = db_conn(); conn.execute("DELETE FROM firebases WHERE id = ?", (fid,)); conn.commit(); conn.close()
    await safe_answer_cb(cb, sc("firebase deleted"))
    await cb_adm_manage_fb(cb)

@dp.callback_query(F.data == "adm_broadcast")
async def cb_adm_broadcast(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_broadcast)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(sc("send broadcast: text, photo, video, audio, voice — anything.\nreply to an existing message with /broadcast to forward that message."),
                         reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

async def _do_broadcast(source: Message, actor_id: int):
    conn = db_conn()
    uids = [r["user_id"] for r in conn.execute("SELECT user_id FROM users").fetchall()]
    conn.close()
    sent_ids, failed_ids = [], []
    for uid in uids:
        try: await source.copy_to(chat_id=uid); sent_ids.append(uid)
        except Exception: failed_ids.append(uid)
    add_log(actor_id, f"BROADCAST ok={len(sent_ids)} fail={len(failed_ids)}")
    lines = [sc("broadcast report"), sc(f"total: {len(uids)} | sent: {len(sent_ids)} | failed: {len(failed_ids)}")]
    if sent_ids: lines.append(sc("sent: " + ", ".join(str(x) for x in sent_ids[:50])))
    if failed_ids: lines.append(sc("failed: " + ", ".join(str(x) for x in failed_ids[:50])))
    report = "\n".join(lines)
    if len(report) <= 3500:
        await bot.send_message(chat_id=actor_id, text=report, reply_markup=back_kb("admin_panel"))
    else:
        full = [sc("broadcast report (full)"), sc(f"total: {len(uids)} | sent: {len(sent_ids)} | failed: {len(failed_ids)}")]
        full.append("\nsent ids:\n" + "\n".join(str(x) for x in sent_ids))
        full.append("\nfailed ids:\n" + "\n".join(str(x) for x in failed_ids))
        content = "\n".join(full).encode("utf-8")
        await bot.send_document(chat_id=actor_id, document=BufferedInputFile(content, filename="broadcast_report.txt"),
                                caption=sc(f"broadcast report: sent {len(sent_ids)}, failed {len(failed_ids)}"),
                                reply_markup=back_kb("admin_panel"))

@dp.message(AdminStates.waiting_broadcast)
async def st_broadcast(message: Message, state: FSMContext):
    await state.clear()
    if not message.from_user or not is_admin(message.from_user.id): return
    await _do_broadcast(message, message.from_user.id)

@dp.message(Command("broadcast"))
async def cmd_broadcast(message: Message, state: FSMContext):
    if not message.from_user or not is_admin(message.from_user.id):
        await message.answer(sc("unknown command")); return
    if not message.reply_to_message:
        await message.answer(sc("reply to a message with /broadcast to forward it to all users")); return
    await _do_broadcast(message.reply_to_message, message.from_user.id)

@dp.callback_query(F.data == "adm_stats")
async def cb_adm_stats(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    total = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    banned = conn.execute("SELECT COUNT(*) AS c FROM users WHERE banned = 1").fetchone()["c"]
    with_acc = conn.execute("SELECT COUNT(*) AS c FROM users WHERE access_until > ? OR unlimited = 1", (time.time(),)).fetchone()["c"]
    fb = conn.execute("SELECT COUNT(*) AS c FROM firebases").fetchone()["c"]
    adm = conn.execute("SELECT COUNT(*) AS c FROM admins").fetchone()["c"]
    fsub = conn.execute("SELECT COUNT(*) AS c FROM fsub_channels").fetchone()["c"]
    conn.close()
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc(
        "bot statistics\n\n"
        f"total users: {total}\n"
        f"active users: {with_acc}\n"
        f"banned users: {banned}\n"
        f"firebases: {fb}\n"
        f"admins: {adm}\n"
        f"force join: {fsub}\n"
        f"active monitors: {len(active_monitors)}\n"
        f"active watchers: {len(watchers)}"), admin_panel_kb())
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_gift")
async def cb_adm_gift(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_gift_target)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("send user id or 'all'"), reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_gift_target)
async def st_gift_target(message: Message, state: FSMContext):
    t = (message.text or "").strip()
    if t.upper() != "ALL" and not t.isdigit():
        await message.answer(sc("send valid numeric user id or 'all'")); return
    await state.update_data(gift_target=t.upper())
    await state.set_state(AdminStates.waiting_gift_hours)
    await message.answer(sc("how many hours to gift? (e.g. 0.10 or 24)"))

@dp.message(AdminStates.waiting_gift_hours)
async def st_gift_hours(message: Message, state: FSMContext):
    try:
        hrs = float((message.text or "").strip())
        if hrs <= 0: raise ValueError
    except ValueError:
        await message.answer(sc("send a positive number")); return
    data = await state.get_data()
    target = data["gift_target"]
    await state.clear()
    actor = message.from_user.id if message.from_user else OWNER_ID
    if target == "ALL":
        conn = db_conn()
        uids = [r["user_id"] for r in conn.execute("SELECT user_id FROM users").fetchall()]
        conn.close()
        for u in uids: gift_user_access(u, hrs)
        add_log(actor, f"GIFT_ALL_TIME {hrs}h")
        await message.answer(sc(f"gifted {hrs}h to {len(uids)} users"), reply_markup=admin_panel_kb())
    else:
        uid = int(target)
        acc = gift_user_access(uid, hrs)
        add_log(actor, f"GIFT_TIME {uid} {hrs}h")
        await message.answer(sc(f"user {uid} access: {acc}"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_add_bal_time")
async def cb_adm_add_bal_time(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_add_bal_time)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("format: user_id hours"), reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_add_bal_time)
async def st_add_bal_time(message: Message, state: FSMContext):
    parts = (message.text or "").strip().split()
    if len(parts) != 2 or not parts[0].isdigit():
        await message.answer(sc("format: user_id hours")); return
    try: hrs = float(parts[1])
    except ValueError:
        await message.answer(sc("hours must be a number")); return
    uid = int(parts[0])
    acc = gift_user_access(uid, hrs)
    await state.clear()
    if message.from_user: add_log(message.from_user.id, f"TIME {uid} {hrs}h")
    await message.answer(sc(f"user {uid} access: {acc}"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_refer_set")
async def cb_adm_refer_set(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_refer_cfg)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(sc("format: 0 or 1 (0 disable, 1 enable)\nreferral gives 1 hour access always."),
                         reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_refer_cfg)
async def st_refer_cfg(message: Message, state: FSMContext):
    raw = (message.text or "").strip()
    if raw not in ("0","1"):
        await message.answer(sc("send 0 or 1")); return
    set_setting("ref_on", raw)
    await state.clear()
    await message.answer(sc(f"refer {'on' if raw=='1' else 'off'}"), reply_markup=admin_panel_kb())

# --- STEP-BY-STEP ACCESS KEYS MANAGER ---
def _generate_12_key() -> str:
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "-".join("".join(random.choice(chars) for _ in range(3)) for _ in range(4))

@dp.callback_query(F.data == "adm_access_keys")
async def cb_adm_access_keys(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc("access keys manager\n\nselect an option below:"), access_keys_menu_kb())
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_key_create")
async def cb_adm_key_create(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_key_code)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [cbtn("auto generate key", style="primary", callback_data="adm_key_auto")],
        [cbtn("back", style="danger", callback_data="adm_access_keys")],
    ])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(
        msg,
        sc("step 1 / 4 — create key\n\nenter 12-character key\nexample: WBH-UGH-YBV-THF\nor tap auto generate key:"),
        kb)
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_key_auto")
async def cb_adm_key_auto(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    gen_key = _generate_12_key()
    await state.update_data(new_key=gen_key)
    await state.set_state(AdminStates.waiting_key_uses)
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(
        msg,
        sc(f"step 2 / 4 — claim user limit\n\nkey: {gen_key}\nhow many users can claim this key? (enter number, e.g. 5)"),
        back_kb("adm_access_keys"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_key_code)
async def st_key_code(message: Message, state: FSMContext):
    if not message.from_user or not is_admin(message.from_user.id): await state.clear(); return
    key = (message.text or "").strip().upper()
    if len(key.replace("-", "")) < 4:
        await message.answer(sc("enter a valid key (example: WBH-UGH-YBV-THF)")); return
    await state.update_data(new_key=key)
    await state.set_state(AdminStates.waiting_key_uses)
    await message.answer(
        sc(f"step 2 / 4 — claim user limit\n\nkey: {key}\nhow many users can claim this key? (enter number, e.g. 5)"),
        reply_markup=back_kb("adm_access_keys"))

@dp.message(AdminStates.waiting_key_uses)
async def st_key_uses(message: Message, state: FSMContext):
    if not message.from_user or not is_admin(message.from_user.id): await state.clear(); return
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer(sc("enter a valid positive number of users (e.g. 1, 5, 10)")); return
    await state.update_data(key_uses=int(raw))
    await state.set_state(AdminStates.waiting_key_access)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [cbtn("5 minute", style="primary", callback_data="adm_key_acc:5m"),
         cbtn("1 hour", style="success", callback_data="adm_key_acc:1h")],
        [cbtn("back", style="danger", callback_data="adm_access_keys")],
    ])
    await message.answer(
        sc("step 3 / 4 — access duration\n\nselect 5 minute or 1 hour below,\nor type custom access hours (e.g. 2 or 0.5):"),
        reply_markup=kb)

@dp.callback_query(F.data.startswith("adm_key_acc:"))
async def cb_adm_key_acc(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    val = cb.data.split(":", 1)[1]
    hrs = (5.0 / 60.0) if val == "5m" else 1.0
    await state.update_data(key_hours=hrs)
    await state.set_state(AdminStates.waiting_key_refs)
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(
        msg,
        sc(f"step 4 / 4 — refer needed\n\naccess: {format_hours_label(hrs)}\nhow many referrals needed to claim this key? (enter 0 for no limit):"),
        back_kb("adm_access_keys"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_key_access)
async def st_key_access(message: Message, state: FSMContext):
    if not message.from_user or not is_admin(message.from_user.id): await state.clear(); return
    try:
        hrs = float((message.text or "").strip())
        if hrs <= 0: raise ValueError
    except ValueError:
        await message.answer(sc("send a valid positive number of hours (e.g. 1, 2, 0.5)")); return
    await state.update_data(key_hours=hrs)
    await state.set_state(AdminStates.waiting_key_refs)
    await message.answer(
        sc(f"step 4 / 4 — refer needed\n\naccess: {format_hours_label(hrs)}\nhow many referrals needed to claim this key? (enter 0 for no limit):"),
        reply_markup=back_kb("adm_access_keys"))

@dp.message(AdminStates.waiting_key_refs)
async def st_key_refs(message: Message, state: FSMContext):
    if not message.from_user or not is_admin(message.from_user.id): await state.clear(); return
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) < 0:
        await message.answer(sc("send a valid number (0 or more)")); return
    min_refs = int(raw)
    data = await state.get_data()
    key = data.get("new_key") or _generate_12_key()
    uses = int(data.get("key_uses") or 1)
    hrs = float(data.get("key_hours") or 1)
    await state.clear()
    conn = db_conn()
    conn.execute("INSERT OR REPLACE INTO access_keys(key, hours, uses_left, total_uses, min_refs, active, created_at) VALUES(?,?,?,?,?,1,?)",
                 (key, hrs, uses, uses, min_refs, time.time()))
    conn.commit(); conn.close()
    add_log(message.from_user.id, f"CREATE_KEY {key} {hrs}h uses={uses} refs={min_refs}")
    text = (
        f"<blockquote>"
        f"{sc('successfully created your key')}\n"
        f"--------------------\n"
        f"{sc('key')}: <code>{html.escape(key)}</code>\n"
        f"{sc('access')}: {format_hours_label(hrs)}\n"
        f"{sc('user limit')}: {uses}\n"
        f"{sc('refer need')}: {min_refs}"
        f"</blockquote>"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [copybtn("copy key", key, "success")],
        [cbtn("show all key", style="primary", callback_data="adm_key_show_all"),
         cbtn("create key", style="success", callback_data="adm_key_create")],
        [cbtn("back", style="danger", callback_data="adm_access_keys")],
    ])
    await message.answer(text, reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data == "adm_key_show_all")
async def cb_adm_key_show_all(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT key, hours, uses_left, total_uses, min_refs, active FROM access_keys ORDER BY created_at DESC LIMIT 20").fetchall()
    conn.close()
    if not rows:
        await safe_answer_cb(cb, sc("no access keys found"), alert=True); return
    blocks = [sc("all access keys")]
    for r in rows:
        st = "on" if int(r["active"] or 0) == 1 else "off"
        mr = int(r["min_refs"] or 0) if "min_refs" in r.keys() else 0
        blocks.append(
            f"<blockquote>"
            f"<code>{html.escape(r['key'])}</code> [{st}]\n"
            f"{sc('access')}: {format_hours_label(r['hours'])} | {sc('left')}: {r['uses_left']}/{r['total_uses']} | {sc('refs')}: {mr}"
            f"</blockquote>"
        )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [cbtn("create key", style="success", callback_data="adm_key_create"),
         cbtn("deleted key", style="danger", callback_data="adm_key_delete_menu")],
        [cbtn("back", style="danger", callback_data="adm_access_keys")],
    ])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, "\n\n".join(blocks), kb, parse_mode="HTML")
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_key_delete_menu")
async def cb_adm_key_delete_menu(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT key, uses_left FROM access_keys ORDER BY created_at DESC LIMIT 15").fetchall()
    conn.close()
    if not rows:
        await safe_answer_cb(cb, sc("no keys to delete"), alert=True); return
    kb = [[cbtn(f"delete {r['key']} ({r['uses_left']})", style="danger", callback_data=f"adm_key_del:{r['key']}")] for r in rows]
    kb.append([cbtn("back", style="danger", callback_data="adm_access_keys")])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc("select a key to delete:"), InlineKeyboardMarkup(inline_keyboard=kb))
    await safe_answer_cb(cb)

@dp.callback_query(F.data.startswith("adm_key_del:"))
async def cb_adm_key_del(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    key = cb.data.split(":", 1)[1]
    conn = db_conn()
    conn.execute("DELETE FROM access_keys WHERE key = ?", (key,))
    conn.commit(); conn.close()
    add_log(cb.from_user.id, f"DELETE_KEY {key}")
    await safe_answer_cb(cb, sc(f"deleted {key}"))
    await cb_adm_key_delete_menu(cb)

@dp.message(AdminStates.waiting_access_key)
async def st_access_key_create(message: Message, state: FSMContext):
    parts = (message.text or "").strip().split()
    await state.clear()
    if len(parts) not in (1, 2):
        await message.answer(sc("format: hours uses")); return
    try:
        hrs = float(parts[0]); uses = int(parts[1]) if len(parts)==2 else 1
        if hrs <= 0 or uses <= 0: raise ValueError
    except ValueError:
        await message.answer(sc("invalid values")); return
    key = _generate_12_key()
    conn = db_conn()
    conn.execute("INSERT INTO access_keys(key, hours, uses_left, total_uses, min_refs, active, created_at) VALUES(?,?,?,?,0,1,?)",
                 (key, hrs, uses, uses, time.time()))
    conn.commit(); conn.close()
    await message.answer(sc(f"access key created\nkey: {key}\nhours: {hrs}\nuses: {uses}\nshare this key with users"),
                         reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_gift_codes")
async def cb_adm_gift_codes(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT code, active FROM gift_codes ORDER BY created_at DESC LIMIT 15").fetchall()
    conn.close()
    kb = []
    for r in rows:
        act = int(r["active"] if r["active"] is not None else 1) == 1
        kb.append([cbtn(r["code"], style="primary", callback_data=f"adm_gc_info:{r['code']}"),
                   cbtn("delete", style="danger", callback_data=f"adm_gc_del:{r['code']}"),
                   cbtn("on" if act else "off", style="success" if act else "danger", callback_data=f"adm_gc_tog:{r['code']}")])
    kb.append([cbtn("create new", style="success", callback_data="adm_gc_create")])
    kb.append([cbtn("back", style="danger", callback_data="admin_panel")])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc("gift code manager"), InlineKeyboardMarkup(inline_keyboard=kb))
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_gc_create")
async def cb_adm_gc_create(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_gift_code_create)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(sc("format: code hours uses\nexample: TOJI10 24 5"), reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_gift_code_create)
async def st_gift_code_create(message: Message, state: FSMContext):
    parts = (message.text or "").strip().split()
    await state.clear()
    if len(parts) != 3:
        await message.answer(sc("format: code hours uses")); return
    try:
        code = parts[0].upper(); hrs = float(parts[1]); uses = int(parts[2])
    except ValueError:
        await message.answer(sc("invalid values")); return
    conn = db_conn()
    conn.execute("INSERT OR REPLACE INTO gift_codes(code, hours, uses_left, total_uses, active, created_at) VALUES(?,?,?,?,1,?)",
                 (code, hrs, uses, uses, time.time()))
    conn.commit(); conn.close()
    await message.answer(sc(f"gift code {code} ready"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data.startswith("adm_gc_info:"))
async def cb_adm_gc_info(cb: CallbackQuery):
    code = cb.data.split(":", 1)[1]
    conn = db_conn()
    r = conn.execute("SELECT * FROM gift_codes WHERE code = ?", (code,)).fetchone()
    conn.close()
    if not r: await safe_answer_cb(cb, sc("not found"), alert=True); return
    await safe_answer_cb(cb, sc(f"{r['code']} | +{r['hours']}h | left: {r['uses_left']}"), alert=True)

@dp.callback_query(F.data.startswith("adm_gc_del:"))
async def cb_adm_gc_del(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    code = cb.data.split(":", 1)[1]
    conn = db_conn(); conn.execute("DELETE FROM gift_codes WHERE code = ?", (code,)); conn.commit(); conn.close()
    await safe_answer_cb(cb, sc("deleted"))
    await cb_adm_gift_codes(cb)

@dp.callback_query(F.data.startswith("adm_gc_tog:"))
async def cb_adm_gc_tog(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    code = cb.data.split(":", 1)[1]
    conn = db_conn()
    r = conn.execute("SELECT active FROM gift_codes WHERE code = ?", (code,)).fetchone()
    if r:
        nxt = 0 if int(r["active"] if r["active"] is not None else 1) == 1 else 1
        conn.execute("UPDATE gift_codes SET active = ? WHERE code = ?", (nxt, code))
        conn.commit()
    conn.close()
    await safe_answer_cb(cb, sc("status updated"))
    await cb_adm_gift_codes(cb)

@dp.callback_query(F.data == "adm_add_fsub")
async def cb_add_fsub(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_fsub_channel)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(sc("add force join\nformat: channel | @username\nor: group | @username\nor numeric chat id: channel | -100xxxxxxxxxx"),
                         reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_fsub_channel)
async def st_add_fsub(message: Message, state: FSMContext):
    raw = (message.text or "").strip()
    kind = "channel"; ref = raw
    if "|" in raw:
        parts = [p.strip() for p in raw.split("|", 1)]
        if parts[0].lower() in ("channel","group"): kind = parts[0].lower(); ref = parts[1]
    if not ref:
        await message.answer(sc("send valid channel/group ref")); return
    conn = db_conn()
    conn.execute("INSERT OR IGNORE INTO fsub_channels(channel_ref, kind) VALUES(?,?)", (ref, kind))
    conn.commit(); conn.close()
    await state.clear()
    await message.answer(sc(f"force join added: {kind} {ref}"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_list_fsub")
async def cb_list_fsub(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT id, channel_ref, kind FROM fsub_channels ORDER BY id ASC").fetchall()
    conn.close()
    if not rows: await safe_answer_cb(cb, sc("no force join channel"), alert=True); return
    kb = [[cbtn(f"delete {r['kind']} {r['channel_ref']}", style="danger", callback_data=f"adm_del_fsub:{r['id']}")] for r in rows]
    kb.append([cbtn("add more", style="success", callback_data="adm_add_fsub")])
    kb.append([cbtn("back", style="danger", callback_data="admin_panel")])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, sc("force join channels"), InlineKeyboardMarkup(inline_keyboard=kb))
    await safe_answer_cb(cb)

@dp.callback_query(F.data.startswith("adm_del_fsub:"))
async def cb_del_fsub(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    fid = int(cb.data.split(":")[1])
    conn = db_conn(); conn.execute("DELETE FROM fsub_channels WHERE id = ?", (fid,)); conn.commit(); conn.close()
    await safe_answer_cb(cb, sc("removed"))
    await cb_list_fsub(cb)

@dp.callback_query(F.data == "adm_manage_admins")
async def cb_manage_admins(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT user_id FROM admins ORDER BY added_at ASC").fetchall()
    conn.close()
    lines = [sc("manage admins"), sc(f"hardcoded admins: {', '.join(str(x) for x in ADMIN_IDS)}")]
    for r in rows:
        if r["user_id"] not in ADMIN_IDS: lines.append(sc(f"admin: {r['user_id']}"))
    kb = []
    if is_owner(cb.from_user.id):
        kb.append([cbtn("add admin", style="success", callback_data="adm_add_admin")])
        kb.append([cbtn("remove admin", style="danger", callback_data="adm_del_admin")])
    kb.append([cbtn("back", style="danger", callback_data="admin_panel")])
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb))
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_add_admin")
async def cb_add_admin(cb: CallbackQuery, state: FSMContext):
    if not is_owner(cb.from_user.id): await safe_answer_cb(cb, sc("owner only"), alert=True); return
    await state.set_state(AdminStates.waiting_add_admin)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("send numeric telegram user id of new admin"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_add_admin)
async def st_add_admin(message: Message, state: FSMContext):
    if not message.from_user or not is_owner(message.from_user.id): await state.clear(); return
    raw = (message.text or "").strip()
    if not raw.isdigit(): await message.answer(sc("send valid numeric user id")); return
    uid = int(raw)
    conn = db_conn()
    conn.execute("INSERT OR IGNORE INTO admins(user_id, added_by, added_at) VALUES(?,?,?)", (uid, message.from_user.id, time.time()))
    conn.execute("UPDATE users SET unlimited = 1, verified = 1 WHERE user_id = ?", (uid,))
    conn.commit(); conn.close()
    await state.clear()
    await message.answer(sc(f"admin added: {uid}"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_del_admin")
async def cb_del_admin(cb: CallbackQuery, state: FSMContext):
    if not is_owner(cb.from_user.id): await safe_answer_cb(cb, sc("owner only"), alert=True); return
    await state.set_state(AdminStates.waiting_del_admin)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("send numeric user id of admin to remove"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_del_admin)
async def st_del_admin(message: Message, state: FSMContext):
    if not message.from_user or not is_owner(message.from_user.id): await state.clear(); return
    raw = (message.text or "").strip()
    if not raw.isdigit(): await message.answer(sc("send valid numeric user id")); return
    uid = int(raw)
    if uid in ADMIN_IDS: await message.answer(sc("cannot remove hardcoded admin")); return
    conn = db_conn()
    conn.execute("DELETE FROM admins WHERE user_id = ?", (uid,))
    conn.execute("UPDATE users SET unlimited = 0 WHERE user_id = ?", (uid,))
    conn.commit(); conn.close()
    await state.clear()
    await message.answer(sc(f"admin removed: {uid}"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_user_manage")
async def cb_adm_user_manage(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT user_id, banned FROM users ORDER BY joined_at DESC LIMIT 10").fetchall()
    conn.close()
    lines = [sc("recent users")]
    for r in rows:
        flag = "banned" if r["banned"] else "active"
        lines.append(sc(f"{r['user_id']} | {flag} | {format_access(r['user_id'])}"))
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, "\n".join(lines), admin_panel_kb())
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_search_user")
async def cb_adm_search_user(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_search_user)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("send user id"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_search_user)
async def st_search_user(message: Message, state: FSMContext):
    raw = (message.text or "").strip()
    await state.clear()
    if not raw.isdigit(): await message.answer(sc("send numeric user id")); return
    uid = int(raw)
    row = get_user(uid)
    if not row: await message.answer(sc("user not found")); return
    await message.answer(sc(f"user: {uid}\nname: {row['full_name']}\naccess: {format_access(uid)}\nbanned: {bool(row['banned'])}"),
                         reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_ban_user")
async def cb_adm_ban_user(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_ban_user)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg: await msg.answer(sc("send user id to toggle ban"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_ban_user)
async def st_ban_user(message: Message, state: FSMContext):
    raw = (message.text or "").strip()
    await state.clear()
    if not raw.isdigit(): await message.answer(sc("send numeric user id")); return
    uid = int(raw)
    if uid in ADMIN_IDS: await message.answer(sc("admin cannot be banned")); return
    row = get_user(uid)
    new_val = 0 if (row and row["banned"] == 1) else 1
    conn = db_conn(); conn.execute("UPDATE users SET banned = ? WHERE user_id = ?", (new_val, uid))
    conn.commit(); conn.close()
    if message.from_user: add_log(message.from_user.id, f"BAN_TOGGLE {uid}={new_val}")
    await message.answer(sc(f"user {uid} {'banned' if new_val else 'unbanned'}"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_access_ctrl")
async def cb_adm_access_ctrl(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    cur = get_setting("captcha_on","0")
    set_setting("captcha_on", "0" if cur == "1" else "1")
    await safe_answer_cb(cb, sc(f"captcha: {'off' if cur=='1' else 'on'}"), alert=True)

@dp.callback_query(F.data == "adm_new_user_notify")
async def cb_adm_new_user_notify(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    cur = get_setting("new_user_notify","1")
    set_setting("new_user_notify", "0" if cur == "1" else "1")
    await safe_answer_cb(cb, sc(f"new user notify: {'off' if cur=='1' else 'on'}"), alert=True)

@dp.callback_query(F.data == "adm_logs")
async def cb_adm_logs(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    conn = db_conn()
    rows = conn.execute("SELECT actor_id, action FROM panel_logs ORDER BY id DESC LIMIT 12").fetchall()
    conn.close()
    if not rows: await safe_answer_cb(cb, sc("no logs yet"), alert=True); return
    lines = [sc("admin logs")] + [sc(f"{r['actor_id']}: {r['action']}") for r in rows]
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_edit(msg, "\n".join(lines), admin_panel_kb())
    await safe_answer_cb(cb)

@dp.callback_query(F.data == "adm_sys_settings")
async def cb_adm_sys_settings(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await safe_answer_cb(cb, sc(f"session: 10m | otp group: {get_setting('otp_group', DEFAULT_OTP_GROUP)}"), alert=True)

@dp.callback_query(F.data == "adm_restart")
async def cb_adm_restart(cb: CallbackQuery):
    if not is_owner(cb.from_user.id): await safe_answer_cb(cb, sc("owner only"), alert=True); return
    add_log(cb.from_user.id, "BOT_RESTART")
    await safe_answer_cb(cb, sc("restarting..."), alert=True)
    os.execv(sys.executable, [sys.executable] + sys.argv)

@dp.callback_query(F.data == "adm_toggle_bot")
async def cb_toggle_bot(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    cur = get_setting("bot_on","1")
    set_setting("bot_on", "0" if cur == "1" else "1")
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_markup(msg, admin_panel_kb())
    await safe_answer_cb(cb, sc("maintenance mode updated"))

@dp.callback_query(F.data == "adm_set_otp_group")
async def cb_adm_set_otp_group(cb: CallbackQuery, state: FSMContext):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    await state.set_state(AdminStates.waiting_otp_group)
    cur_grp = get_setting("otp_group", DEFAULT_OTP_GROUP)
    msg = cb.message if isinstance(cb.message, Message) else None
    if msg:
        await msg.answer(sc(f"current otp group: {cur_grp}\nsend new group username (@group) or chat id:"),
                         reply_markup=back_kb("admin_panel"))
    await safe_answer_cb(cb)

@dp.message(AdminStates.waiting_otp_group)
async def st_otp_group(message: Message, state: FSMContext):
    grp = (message.text or "").strip()
    await state.clear()
    if not grp:
        await message.answer(sc("send a valid group")); return
    set_setting("otp_group", grp)
    set_setting("otp_group_on", "1")
    if message.from_user: add_log(message.from_user.id, f"SET_OTP_GROUP {grp}")
    await message.answer(sc(f"otp group set: {grp}"), reply_markup=admin_panel_kb())

@dp.callback_query(F.data == "adm_toggle_otp_group")
async def cb_toggle_otp_group(cb: CallbackQuery):
    if not is_admin(cb.from_user.id): await safe_answer_cb(cb, sc("access denied"), alert=True); return
    cur = get_setting("otp_group_on","1")
    set_setting("otp_group_on", "0" if cur == "1" else "1")
    msg = cb.message if isinstance(cb.message, Message) else None
    await safe_markup(msg, admin_panel_kb())
    await safe_answer_cb(cb, sc("otp group logs toggled"))

@dp.callback_query(F.data == "noop")
async def cb_noop(cb: CallbackQuery):
    await safe_answer_cb(cb)

async def set_commands():
    user_cmds = [
        BotCommand(command="start", description="start the bot"),
        BotCommand(command="menu", description="show main menu"),
        BotCommand(command="claim", description="claim access key"),
    ]
    try: await bot.set_my_commands(user_cmds, scope=BotCommandScopeDefault())
    except Exception: pass
    for aid in ADMIN_IDS:
        admin_cmds = user_cmds + [
            BotCommand(command="admin", description="open admin console"),
            BotCommand(command="broadcast", description="reply to broadcast"),
        ]
        try: await bot.set_my_commands(admin_cmds, scope=BotCommandScopeChat(chat_id=aid))
        except Exception: pass

async def _start_health_server():
    port_str = os.environ.get("PORT", "")
    if not port_str:
        return None
    try:
        from aiohttp import web
        app = web.Application()
        async def _health(_request):
            return web.Response(text="Bot is running")
        app.router.add_get("/", _health)
        app.router.add_get("/health", _health)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", int(port_str))
        await site.start()
        logging.info("Health server listening on port %s", port_str)
        return runner
    except Exception as e:
        logging.warning("Could not start health server: %s", e)
        return None

async def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    init_db()
    runner = await _start_health_server()
    try:
        await set_commands()
        me = await bot.get_me()
        logging.info("Bot started: @%s (id=%s)", me.username, me.id)
        await dp.start_polling(bot)
    finally:
        if runner is not None:
            await runner.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
