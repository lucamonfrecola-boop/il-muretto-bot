import os
import random
import logging
from datetime import datetime, timedelta, timezone
from math import radians, sin, cos, sqrt, atan2

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from telegram.ext import PicklePersistence


# =========================
# STATISTICHE
# =========================
async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id != ADMIN_ID:
        return

    users = 0
    try:
        users = len(await context.application.persistence.get_user_data())
    except Exception:
        pass

    geo_notes = len(context.application.bot_data.get("geo_notes", []))
    eternal = len(context.application.bot_data.get("eternal_phrases", []))

    text = (
        "📊 *Stato del Muretto*\n\n"
        f"👤 Utenti: {users}\n"
        f"📍 Tracce GEO: {geo_notes}\n"
        f"💬 Frasi eterne: {eternal}\n"
    )

    await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)


# =========================
# CONFIG
# =========================
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

GROUP_USERNAME = os.getenv("GROUP_USERNAME", "ilbardel_muretto").strip()
GROUP_INVITE_LINK = os.getenv("GROUP_INVITE_LINK", "").strip()  # opzionale
GROUP_CHAT_ID = int(os.getenv("GROUP_CHAT_ID", "0"))            # consigliato

ADMIN_ID = 37416539

DEFAULT_RADIUS_M = 3000
ROUND_EVENT_HOURS = 24
GEO_NOTE_HOURS = 48

# =========================
# LOGGING
# =========================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger("ilmuretto")


# =========================
# ANTI-DOPPIO MENU (FIX)
# =========================
def mark_handled(context: ContextTypes.DEFAULT_TYPE, message_id: int):
    context.user_data["_handled_msg_id"] = message_id

def already_handled(context: ContextTypes.DEFAULT_TYPE, message_id: int) -> bool:
    return context.user_data.get("_handled_msg_id") == message_id


# =========================
# PRIVACY / NO-SPAM IN GROUP
# =========================
def is_private_chat(update: Update) -> bool:
    chat = update.effective_chat
    return bool(chat and chat.type == "private")


# =========================
# TESTI
# =========================

BAR_COVER_TEXT = (
    "C’è un po’ di fumo all’ingresso.\n"
    "Il bancone è di legno vissuto.\n"
    "Il barista la sa lunga.\n\n"
    "Qui si entra per appoggiare i pensieri sul tavolo,\n"
    "insieme a un boccale di birra fredda,\n"
    "mentre qualcuno ha voglia di parlare.\n\n"
    "Se ti va di sederti,\n"
    "il bar è aperto.\n\n"
    "(La mancia al barista è gradita.)"
)

INFO_TEXT_HTML = (
    "<b>🍻 Entra nel Bar</b>\n"
    "Il cuore del Muretto.\n"
    "Nel gruppo si parla, si ascolta, si resta.\n\n"

    "<b>🎭 Scrivi anonimo</b>\n"
    "Scrivi quello che vuoi dire.\n"
    "Resta solo il messaggio.\n\n"

    "<b>📍 Vicino a me</b>\n"
    "Lascia un messaggio dove sei.\n"
    "Oppure leggi cosa hanno scritto gli altri a pochi metri da te.\n\n"

    "<b>🧠 Quiz da bar</b>\n"
    "Domande inutili, risposte importanti.\n"
    "Qui non si vince niente.\n"
    "Al massimo un giro in più.\n\n"

    "<b>🛎️ Ordina</b>\n"
    "Non si compra.\n"
    "Si ordina.\n"
    "Un gesto, una frase, un tavolo.\n"
    "Come al bar.\n\n"

    "<b>🗣️ Perle da Bar</b>\n"
    "Quando il barista è in vena, parla.\n"
    "Arrivano in privato.\n"
    "Non spesso. Ma quando servono.\n\n"

    "<b>ℹ️ Il Muretto</b>\n"
    "Un luogo di qualità, non di quantità.\n"
    "Qui si va piano: si scrive, si ride, si riflette.\n"
    "Niente rumore. Solo un barista che sa già cosa stai per ordinare."
)

PERLE_ON_TEXT = (
    "Quando il barista è in vena,\n"
    "tra un bicchiere e l’altro,\n"
    "si lascia scappare qualche perla.\n"
    "Arrivano in privato. Solo quando è ispirato."
)

PERLE_LIST = [
    "Se stasera ti senti fuori posto, forse è perché stai crescendo.",
    "Non è che manca tempo. È che lo regali a cose che non ti interessano.",
    "Ogni tanto sparisci: non per fare il misterioso, per respirare.",
    "La gente parla troppo. Tu ascolta: è lì che si capisce tutto.",
    "Quando non sai che fare, fai una cosa piccola ma vera.",
    "Le scuse sono comode. La verità è utile.",
    "Se ti pesa, non è sempre colpa tua. Ma è sempre affar tuo.",
    "Il silenzio non è vuoto: è pieno di cose, devi solo ascoltarle.",
    "Non cercare conferme. Cerca pace.",
    "Le notti migliori non finiscono bene: finiscono e basta.",
]

QUIZ_QUESTIONS = [
    {
        "q": "Al bar, la domanda più pericolosa è:",
        "a": ["“Che prendi?”", "“Ti devo parlare.”", "“È l’ultimo giro?”"],
        "c": 1
    },
    {
        "q": "Il vero superpotere da bar è:",
        "a": ["Bere senza pagare", "Ascoltare senza giudicare", "Avere sempre ragione"],
        "c": 1
    },
    {
        "q": "Al bar, la frase che cambia la serata è:",
        "a": ["Solo una", "Restiamo ancora cinque minuti", "Offro io"],
        "c": 2
    },
    {
        "q": "Se una tipa ti fissa quando il bar sta chiudendo:",
        "a": ["E' ubriaca", "Sta aspettando che ritiri la giacca per chiudere il guardaroba", "Ehi, hai pur sempre il tuo fascino"],
        "c": 1
    },
    {
        "q": "Una tizia che non vedi da anni, si avvicina a te con un bimbo che tiene per mano:",
        "a": ["Non desideravi altro, ora puoi giocare finalmente alla Play in compagnia", "Fuggi via dal retro fingendo di andar in bagno", "Inizi a tremare"],
        "c": 0
    },
]

QUIZ_RIGHT = ["Esatto. Ora offri un giro a tutti."]
QUIZ_WRONG = ["Sbagliato, ma dopo aver bevuto capita spesso."]

TABLE_SOLO = [
    "Un bicchiere. Pochi pensieri persi nel fumo.",
    "Angolo tranquillo. E nessuno che ti chiede “tutto bene?” ogni 12 secondi.",
]
TABLE_DUE = [
    "Tavolino in fondo. Luci soffuse. Il resto del locale può anche sparire.",
    "Due sedie. Un silenzio buono. E una frase detta al momento giusto.",
]
TABLE_COMP = [
    "Voci alte.\nTavolo che si allunga.",
    "Quello vicino al biliardo è vostro.\nL’ultimo giro lo offre il barista.",
    "Tavolo centrale. Stasera si fa tardi.",
]


# =========================
# UTIL
# =========================
def group_link() -> str:
    if GROUP_INVITE_LINK:
        return GROUP_INVITE_LINK
    return f"https://t.me/{GROUP_USERNAME}"

def now_utc():
    return datetime.now(timezone.utc)

def main_menu(is_perle_on: bool) -> InlineKeyboardMarkup:
    perle_label = "🗣️ Perle da Bar: ON" if is_perle_on else "🗣️ Perle da Bar: OFF"
    keyboard = [
        [
            InlineKeyboardButton("🍻 Entra nel Bar", callback_data="BAR_ENTER"),
            InlineKeyboardButton("🎭 Scrivi anonimo", callback_data="ANON_WRITE"),
        ],
        [
            InlineKeyboardButton("📍 Vicino a me", callback_data="NEAR_ME"),
            InlineKeyboardButton("🧠 Quiz da bar", callback_data="QUIZ_START"),
        ],
        [
            InlineKeyboardButton("🛎️ Ordina", callback_data="SHOP_MENU"),
            InlineKeyboardButton(perle_label, callback_data="PERLE_TOGGLE"),
        ],
        [InlineKeyboardButton("ℹ️ Info", callback_data="INFO")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str = "Prego. C’è posto.") -> None:
    # Privacy: il menu SOLO in privato
    if not is_private_chat(update):
        return

    is_on = context.user_data.get("perle_on", True)
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(
            text=text,
            reply_markup=main_menu(is_on),
        )
    else:
        await update.message.reply_text(
            text=text,
            reply_markup=main_menu(is_on),
        )

async def is_user_member_of_group(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> bool:
    if GROUP_CHAT_ID == 0:
        return False
    try:
        member = await context.bot.get_chat_member(chat_id=GROUP_CHAT_ID, user_id=user_id)
        return member.status in ("creator", "administrator", "member")
    except Exception as e:
        logger.warning(f"Membership check failed: {e}")
        return False

def haversine_m(lat1, lon1, lat2, lon2) -> float:
    R = 6371000.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c

def today_key() -> str:
    return now_utc().strftime("%Y-%m-%d")

def back_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Ritorna al Muretto", callback_data="BACK_MENU")]])


# =========================
# HANDLERS
# =========================
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # In gruppo: silenzio (no spam)
    if not is_private_chat(update):
        return
    await show_menu(update, context, text="Prego. C’è posto.")

async def fallback_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # In gruppo: silenzio
    if not is_private_chat(update):
        return

    if update.message and already_handled(context, update.message.message_id):
        return

    if context.user_data.get("awaiting_anon_text"):
        return
    if context.user_data.get("awaiting_geo_note_text"):
        return
    if context.user_data.get("awaiting_eternal_text"):
        return

    await show_menu(update, context, text="Prego. C’è posto.")

async def info_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # In gruppo: silenzio
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()
    is_on = context.user_data.get("perle_on", True)
    await q.edit_message_text(
        text=INFO_TEXT_HTML,
        reply_markup=main_menu(is_on),
        parse_mode=ParseMode.HTML
    )

# ---- BAR ENTER ----
async def bar_enter_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    user_id = q.from_user.id
    member = await is_user_member_of_group(context, user_id)

    if member:
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🍻 Vai al Bar", url=group_link())],
            [InlineKeyboardButton("⬅️ Ritorna al Muretto", callback_data="BACK_MENU")]
        ])
        await q.edit_message_text(text="Prego. C’è posto.", reply_markup=kb)
    else:
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🍺 Entra nel Bar", url=group_link())],
            [InlineKeyboardButton("🚪 Meglio di no, cambio bar", callback_data="BACK_MENU")]
        ])
        await q.edit_message_text(text=BAR_COVER_TEXT, reply_markup=kb)

async def back_menu_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    await show_menu(update, context, text="Prego. C’è posto.")


# ---- ANON WRITE ----
async def anon_write_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    context.user_data["awaiting_anon_text"] = True
    await q.edit_message_text(
        text="🎭 Ok. Scrivi qui sotto il tuo messaggio.\n(Esce anonimo nel Bar.)",
        reply_markup=back_menu_kb()
    )

async def anon_text_msg(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    if not context.user_data.get("awaiting_anon_text"):
        return

    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Vuoto no. Dai, almeno un pensiero.")
        return

    context.user_data["awaiting_anon_text"] = False
    payload = f"🎭 <b>Messaggio anonimo</b>\n\n“{text}”"

    sent = False
    last_err = None

    if GROUP_CHAT_ID != 0:
        try:
            await context.bot.send_message(chat_id=GROUP_CHAT_ID, text=payload, parse_mode=ParseMode.HTML)
            sent = True
        except Exception as e:
            last_err = e
            logger.error(f"Anon post via GROUP_CHAT_ID failed: {e}")

    if not sent:
        try:
            await context.bot.send_message(chat_id=f"@{GROUP_USERNAME}", text=payload, parse_mode=ParseMode.HTML)
            sent = True
        except Exception as e:
            last_err = e
            logger.error(f"Anon post via @username failed: {e}")

    mark_handled(context, update.message.message_id)

    if sent:
        await update.message.reply_text("Fatto. Messaggio appoggiato al bancone.", reply_markup=ReplyKeyboardRemove())
    else:
        await update.message.reply_text(
            "Non riesco a pubblicare nel gruppo.\n"
            "Di solito: manca GROUP_CHAT_ID nei Secrets o il bot non è admin nel gruppo.",
            reply_markup=ReplyKeyboardRemove()
        )
        if last_err:
            logger.error(f"Final anon error: {last_err}")

    await show_menu(update, context, text="Prego. C’è posto.")


# ---- QUIZ ----
async def quiz_start_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    quiz = random.choice(QUIZ_QUESTIONS)
    context.user_data["quiz_current"] = quiz

    buttons = []
    for i, option in enumerate(quiz["a"]):
        buttons.append([InlineKeyboardButton(option, callback_data=f"QUIZ_ANSWER:{i}")])

    buttons.append([InlineKeyboardButton("⬅️ Ritorna al Muretto", callback_data="BACK_MENU")])
    kb = InlineKeyboardMarkup(buttons)

    await q.edit_message_text(
        text=f"🧠 <b>Quiz da bar</b>\n\n{quiz['q']}",
        reply_markup=kb,
        parse_mode=ParseMode.HTML
    )

async def quiz_answer_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    idx = int(q.data.split(":")[1])
    quiz = context.user_data.get("quiz_current")
    if not quiz:
        return await show_menu(update, context)

    correct = (idx == quiz["c"])
    reply = random.choice(QUIZ_RIGHT if correct else QUIZ_WRONG)

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔁 Altro quiz", callback_data="QUIZ_START")],
        [InlineKeyboardButton("⬅️ Ritorna al Muretto", callback_data="BACK_MENU")]
    ])

    await q.edit_message_text(text=reply, reply_markup=kb)


# ---- PERLE (toggle) ----
async def perle_toggle_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    current = context.user_data.get("perle_on", True)
    new_state = not current
    context.user_data["perle_on"] = new_state

    if new_state:
        text = f"🗣️ Perle da Bar ATTIVATE\n\n{PERLE_ON_TEXT}"
    else:
        text = "🗣️ Perle da Bar DISATTIVATE"

    await q.edit_message_text(text=text, reply_markup=main_menu(new_state))

async def perle_daily_tick(context: ContextTypes.DEFAULT_TYPE):
    app = context.application
    if not hasattr(app, "persistence") or app.persistence is None:
        return
    try:
        user_data_all = await app.persistence.get_user_data()
    except Exception:
        return

    for uid, udata in (user_data_all or {}).items():
        try:
            if not udata.get("perle_on", True):
                continue

            last_day = udata.get("perle_last_day", "")
            if last_day == today_key():
                continue

            if random.random() < 0.02:
                continue

            msg = random.choice(PERLE_LIST)
            await context.bot.send_message(chat_id=uid, text=f"🗣️ *Perla da Bar*\n\n{msg}", parse_mode=ParseMode.MARKDOWN)
            udata["perle_last_day"] = today_key()
        except Exception as e:
            logger.warning(f"Perle tick failed for {uid}: {e}")


# ---- NEAR ME (GEO) ----
async def near_me_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("✍️ Lascia un messaggio", callback_data="NEAR_LEAVE")],
        [InlineKeyboardButton("👀 Guarda nei dintorni", callback_data="NEAR_VIEW")],
        [InlineKeyboardButton("⬅️ Ritorna al Muretto", callback_data="BACK_MENU")],
    ])
    await q.edit_message_text(text="📍 Vicino a me: scegli.", reply_markup=kb)

def location_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[KeyboardButton("📍 Invia la mia posizione", request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

async def near_leave_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    context.user_data["geo_mode"] = "leave"
    await q.edit_message_text(
        text="📍 Ok, clicca sul bottone <b>Invia la mia posizione</b> che trovi nella parte inferiore.\n"
             "Promesso: non vengo a controllare se sei davvero lì per farmi pagare il conto del bar.",
        parse_mode=ParseMode.HTML
    )
    await context.bot.send_message(
        chat_id=q.from_user.id,
        text="Invia la posizione qui 👇",
        reply_markup=location_keyboard()
    )

async def near_view_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    context.user_data["geo_mode"] = "view"
    await q.edit_message_text(
        text="📍 Ok, clicca sul bottone <b>Invia la mia posizione</b> che trovi nella parte inferiore.\n"
             "Promesso: non vengo a controllare se sei davvero lì per farmi pagare il conto del bar.",
        parse_mode=ParseMode.HTML
    )
    await context.bot.send_message(
        chat_id=q.from_user.id,
        text="Invia la posizione qui 👇",
        reply_markup=location_keyboard()
    )

async def handle_location(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    loc = update.message.location
    if not loc:
        return

    context.user_data["last_lat"] = loc.latitude
    context.user_data["last_lon"] = loc.longitude
    context.user_data["last_loc_ts"] = now_utc().isoformat()

    mode = context.user_data.get("geo_mode")
    if mode == "leave":
        context.user_data["awaiting_geo_note_text"] = True
        await update.message.reply_text(
            "🧱 Qui qualcuno si siederà dopo di te.\nScrivigli un messaggio, poi vai.",
            reply_markup=ReplyKeyboardRemove()
        )
        return

    if mode == "view":
        await update.message.reply_text("🧭 Sto guardando nei dintorni…", reply_markup=ReplyKeyboardRemove())
        await geo_show_nearby(update, context)
        return

    await update.message.reply_text("Ok.", reply_markup=ReplyKeyboardRemove())

async def geo_note_text_msg(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    if not context.user_data.get("awaiting_geo_note_text"):
        return

    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Se vuoi lasciare qualcosa… almeno una parola.")
        return

    context.user_data["awaiting_geo_note_text"] = False
    lat = context.user_data.get("last_lat")
    lon = context.user_data.get("last_lon")
    if lat is None or lon is None:
        await update.message.reply_text("Mi manca la posizione. Rifai Vicino a me.")
        return

    notes = context.application.bot_data.setdefault("geo_notes", [])
    notes.append({
        "lat": lat,
        "lon": lon,
        "text": text,
        "ts": now_utc().isoformat(),
        "type": "note",
        "user": update.effective_user.id
    })

    mark_handled(context, update.message.message_id)

    await update.message.reply_text("Fatto. Messaggio appoggiato qui.")
    await show_menu(update, context, text="Prego. C’è posto.")

async def geo_show_nearby(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    lat = context.user_data.get("last_lat")
    lon = context.user_data.get("last_lon")
    if lat is None or lon is None:
        await update.message.reply_text("Mi manca la posizione. Rifai Vicino a me.")
        return

    radius = context.user_data.get("radius_m", DEFAULT_RADIUS_M)
    nowt = now_utc()

    notes = context.application.bot_data.setdefault("geo_notes", [])

    cleaned = []
    for n in notes:
        try:
            ts = datetime.fromisoformat(n["ts"])
        except Exception:
            ts = nowt

        if n.get("type") == "round":
            if nowt - ts > timedelta(hours=ROUND_EVENT_HOURS):
                continue

        if n.get("type") == "note":
            if nowt - ts > timedelta(hours=GEO_NOTE_HOURS):
                continue

        cleaned.append(n)

    notes[:] = cleaned

    nearby = []
    for n in notes:
        d = haversine_m(lat, lon, n["lat"], n["lon"])
        if d <= radius:
            nearby.append((d, n))

    if not nearby:
        await update.message.reply_text("Zero tracce nei dintorni.\n(Il bello inizia quando non te lo aspetti.)")
        await show_menu(update, context, text="Prego. C’è posto.")
        return

    nearby.sort(key=lambda x: x[0])

    lines = []
    for d, n in nearby[:10]:
        badge = "🍺" if n.get("type") == "round" else "📍"
        lines.append(f"{badge} <b>{int(d)}m</b>\n“{n['text']}”")

    await update.message.reply_text("\n\n".join(lines), parse_mode=ParseMode.HTML)
    await show_menu(update, context, text="Prego. C’è posto.")


# ---- SHOP (ORDINA) ----
async def shop_menu_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 Frase eterna", callback_data="SHOP_ETERNAL")],
        [InlineKeyboardButton("🍺 Offri un giro", callback_data="SHOP_ROUND")],
        [InlineKeyboardButton("🪑 Riserva un tavolo", callback_data="SHOP_TABLE")],
        [InlineKeyboardButton("⬅️ Ritorna al Muretto", callback_data="BACK_MENU")],
    ])
    await q.edit_message_text("🛎️ Ordina: dimmi cosa ti va.", reply_markup=kb)

def shop_rate_limited(context: ContextTypes.DEFAULT_TYPE) -> bool:
    return context.user_data.get("shop_last_day", "") == today_key()

def shop_mark_used(context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["shop_last_day"] = today_key()

async def shop_limited_reply(q, text: str):
    await q.edit_message_text(text=text, reply_markup=back_menu_kb())

async def shop_eternal_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    if shop_rate_limited(context):
        return await shop_limited_reply(q, "Oggi hai già ordinato.\nDomani il barista ti guarda meglio.")

    context.user_data["awaiting_eternal_text"] = True
    await q.edit_message_text(
        "💬 Frase eterna.\nScrivila qui sotto.\n"
        "Lasciati andare.",
        reply_markup=back_menu_kb()
    )

async def eternal_text_msg(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    if not context.user_data.get("awaiting_eternal_text"):
        return

    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Se è eterna… almeno deve esistere.")
        return

    context.user_data["awaiting_eternal_text"] = False
    shop_mark_used(context)

    lst = context.application.bot_data.setdefault("eternal_phrases", [])
    lst.append({
        "user": update.effective_user.id,
        "text": text,
        "ts": now_utc().isoformat(),
    })

    mark_handled(context, update.message.message_id)

    await update.message.reply_text("✅ Presa. Il Barista la legge piano. Alza lo sguardo, prende un Whisky e te lo porge senza fare domande. Questa resta tra voi.")
    await show_menu(update, context, text="Prego. C’è posto.")

async def shop_round_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    if shop_rate_limited(context):
        return await shop_limited_reply(q, "Oggi hai già ordinato.\nNon fare il furbo: non è un all-you-can-click.")

    context.user_data["shop_pending_round"] = True
    await q.edit_message_text(
        "🍺 Offri un giro al Muretto.\n"
        "Prima però dimmi dove sei:\n"
        "clicca <b>Invia la mia posizione</b> in basso.",
        parse_mode=ParseMode.HTML,
        reply_markup=back_menu_kb()
    )
    await context.bot.send_message(
        chat_id=q.from_user.id,
        text="Invia la posizione qui 👇",
        reply_markup=location_keyboard()
    )

async def shop_table_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    if shop_rate_limited(context):
        return await shop_limited_reply(q, "Oggi hai già ordinato.\nIl tavolo te lo tengo… domani.")

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🥃 Solo", callback_data="TABLE:SOLO")],
        [InlineKeyboardButton("🕯️ In due", callback_data="TABLE:DUE")],
        [InlineKeyboardButton("🎉 In compagnia", callback_data="TABLE:COMP")],
        [InlineKeyboardButton("⬅️ Ritorna al Muretto", callback_data="BACK_MENU")],
    ])
    await q.edit_message_text("🪑 Riserva un tavolo.\nPer quante persone oggi?", reply_markup=kb)

async def table_choice_cb(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    q = update.callback_query
    await q.answer()

    if shop_rate_limited(context):
        return await shop_limited_reply(q, "Oggi hai già ordinato.\nIl barista non fa straordinari emotivi.")

    choice = q.data.split(":")[1]
    if choice == "SOLO":
        msg = random.choice(TABLE_SOLO)
    elif choice == "DUE":
        msg = random.choice(TABLE_DUE)
    else:
        msg = random.choice(TABLE_COMP)

    shop_mark_used(context)
    await q.edit_message_text(msg, reply_markup=back_menu_kb())

async def finalize_round_if_needed(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_private_chat(update):
        return
    if not context.user_data.get("shop_pending_round"):
        return

    context.user_data["shop_pending_round"] = False
    shop_mark_used(context)

    lat = context.user_data.get("last_lat")
    lon = context.user_data.get("last_lon")
    if lat is None or lon is None:
        await update.message.reply_text("Mi manca la posizione. Rifai Ordina → Offri un giro.")
        return

    notes = context.application.bot_data.setdefault("geo_notes", [])
    notes.append({
        "lat": lat,
        "lon": lon,
        "text": "Un giro offerto. Se lo trovi, è tuo.",
        "ts": now_utc().isoformat(),
        "type": "round",
        "user": update.effective_user.id
    })

    await update.message.reply_text("🍺 Fatto. Per 24 ore, qui c’è un giro offerto.")
    await show_menu(update, context, text="Prego. C’è posto.")


# =========================
# MAIN
# =========================
def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN mancante. Mettilo nei Secrets di Replit.")

    persistence = PicklePersistence(filepath="ilmuretto_state.pkl")
    app = Application.builder().token(BOT_TOKEN).persistence(persistence).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))

    app.add_handler(CallbackQueryHandler(back_menu_cb, pattern="^BACK_MENU$"))
    app.add_handler(CallbackQueryHandler(info_cb, pattern="^INFO$"))
    app.add_handler(CallbackQueryHandler(bar_enter_cb, pattern="^BAR_ENTER$"))
    app.add_handler(CallbackQueryHandler(anon_write_cb, pattern="^ANON_WRITE$"))

    app.add_handler(CallbackQueryHandler(near_me_cb, pattern="^NEAR_ME$"))
    app.add_handler(CallbackQueryHandler(near_leave_cb, pattern="^NEAR_LEAVE$"))
    app.add_handler(CallbackQueryHandler(near_view_cb, pattern="^NEAR_VIEW$"))

    app.add_handler(CallbackQueryHandler(quiz_start_cb, pattern="^QUIZ_START$"))
    app.add_handler(CallbackQueryHandler(quiz_answer_cb, pattern="^QUIZ_ANSWER:"))

    app.add_handler(CallbackQueryHandler(shop_menu_cb, pattern="^SHOP_MENU$"))
    app.add_handler(CallbackQueryHandler(shop_eternal_cb, pattern="^SHOP_ETERNAL$"))
    app.add_handler(CallbackQueryHandler(shop_round_cb, pattern="^SHOP_ROUND$"))
    app.add_handler(CallbackQueryHandler(shop_table_cb, pattern="^SHOP_TABLE$"))
    app.add_handler(CallbackQueryHandler(table_choice_cb, pattern="^TABLE:"))

    app.add_handler(CallbackQueryHandler(perle_toggle_cb, pattern="^PERLE_TOGGLE$"))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, anon_text_msg), group=0)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, geo_note_text_msg), group=1)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, eternal_text_msg), group=2)

    async def location_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await handle_location(update, context)
        await finalize_round_if_needed(update, context)

    app.add_handler(MessageHandler(filters.LOCATION, location_router), group=0)

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback_text), group=99)

    app.job_queue.run_repeating(perle_daily_tick, interval=90000, first=300)

    logger.info("🧱 Il Muretto avviato.")
    app.run_polling()


if __name__ == "__main__":
    main()





