#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================
#  بوت الكورة مع كريم ⚽
#  بينشر أحداث الماتشات لحظة بلحظة في جروب التليجرام بتاعك:
#  أهداف، كروت، تبديلات، بداية واستراحة ونهاية، والتشكيلة الرسمية أول ما تنزل.
#
#  المصدر: ESPN (مجاني، من غير مفتاح ولا تسجيل).
#
#  التشغيل (التفاصيل في ملف الشرح):
#    1) اعمل بوت من @BotFather وحط التوكن تحت في BOT_TOKEN (سيب Privacy Mode زي ما هو)
#    2) شغل:  python3 koora_bot.py   — هيطبعلك كود ربط من 6 أرقام
#    3) افتح البوت برسالة خاصة وابعتله:  /start الكود   (ده بيعرّفه إنك صاحبه)
#    4) اعمل جروب تجربة صغير فيه إنت والبوت وابعت فيه  /test  (بيبعت رسالة تجربة)
#    5) في الجروب الحقيقي ابعت  /go  (من حسابك إنت بس) وخلاص
#    البوت مش بيختار جروب لوحده، ومش بيغيره بعد ما يتربط.
#
#  محتاج بايثون 3.8 أو أحدث بس — مفيش أي مكتبات خارجية.
# ============================================================

import gzip
import hashlib
import hmac
import json
import os
import secrets
import sys
import time
import re
import urllib.parse
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    CAIRO = ZoneInfo("Africa/Cairo")
except Exception:
    CAIRO = timezone(timedelta(hours=2))  # احتياطي: توقيت مصر الشتوي

# ======================= الإعدادات (عدّل هنا بس) =======================

BOT_TOKEN = ""   # ← حط توكن البوت هنا بين العلامتين " "
CHAT_ID = ""     # ← اختياري: رقم الجروب لو عارفه (زي -1001234567890). لو فاضي استخدم أوامر /test و /go
# --- نسخة السحابة (Render): التوكن ورقم الجروب بيتقروا من إعدادات الموقع، مش من الملف ---
BOT_TOKEN = os.environ.get("BOT_TOKEN") or BOT_TOKEN
CHAT_ID = os.environ.get("CHAT_ID") or CHAT_ID
CLOUD = bool(os.environ.get("PORT") or os.environ.get("RENDER"))
CLOUD_SYNC_MSGS = False   # في السحابة: بعد أي إعادة تشغيل متعيدش رسايل "النهارده في..." و"ماتش شغال" (الملف بيتمسح)

# الدوريات اللي البوت يتابعها — كريم طلب الدوري الإنجليزي بس.
# لو عايز تزود دوري تاني شيل علامة # من السطر بتاعه:
LEAGUES = {
    "eng.1": "الدوري الإنجليزي",
    # "esp.1": "الدوري الإسباني",
    # "ita.1": "الدوري الإيطالي",
    # "ger.1": "الدوري الألماني",
    # "fra.1": "الدوري الفرنسي",
    # "ksa.1": "الدوري السعودي",
    # "uefa.champions": "دوري أبطال أوروبا",
}

# اختياري: لو عايز تتابع فرق معينة بس، اكتبها هنا.
# لو القاموس فاضي {} البوت يتابع كل ماتشات الدوريات اللي فوق.
# المفتاح = اسم الفريق بالإنجليزي زي ما هو على ESPN، والقيمة = الاسم اللي يظهر في الجروب.
TEAMS = {
    # "Liverpool": "ليفربول",
    # "Al Ahly": "الأهلي",
}

# أسماء عربية للفرق حتى لو بتتابع كل الماتشات (اللي مش هنا هيظهر بالإنجليزي)
TEAM_NAMES_AR = {
    "Liverpool": "ليفربول", "Everton": "إيفرتون", "Arsenal": "أرسنال",
    "Manchester City": "مانشستر سيتي", "Manchester United": "مانشستر يونايتد",
    "Chelsea": "تشيلسي", "Tottenham": "توتنهام", "Newcastle": "نيوكاسل",
    "Aston Villa": "أستون فيلا", "Brighton": "برايتون", "West Ham": "وست هام",
    "Real Madrid": "ريال مدريد", "Barcelona": "برشلونة", "Atletico Madrid": "أتلتيكو مدريد",
    "Inter": "إنتر", "AC Milan": "ميلان", "Juventus": "يوفنتوس", "Napoli": "نابولي",
    "Roma": "روما", "Lazio": "لاتسيو",
    "Bayern Munich": "بايرن ميونخ", "Borussia Dortmund": "دورتموند", "Bayer Leverkusen": "ليفركوزن",
    "Paris Saint-Germain": "باريس سان جيرمان",
    "Man City": "مانشستر سيتي", "Man Utd": "مانشستر يونايتد", "Spurs": "توتنهام",
    "Nott'm Forest": "نوتينجهام فورست", "Nottingham Forest": "نوتينجهام فورست",
    "Wolves": "ولفرهامبتون", "Wolverhampton": "ولفرهامبتون",
    "Bournemouth": "بورنموث", "AFC Bournemouth": "بورنموث", "Brentford": "برينتفورد",
    "Crystal Palace": "كريستال بالاس", "Fulham": "فولهام", "Leeds": "ليدز", "Leeds United": "ليدز يونايتد",
    "Sunderland": "سندرلاند", "Burnley": "بيرنلي", "Coventry City": "كوفنتري سيتي",
    "Hull City": "هال سيتي", "Ipswich Town": "إيبسويتش تاون", "Leicester City": "ليستر سيتي",
    "Southampton": "ساوثهامبتون", "Sheffield Utd": "شيفيلد يونايتد",
    "Al Hilal": "الهلال", "Al Nassr": "النصر", "Al Ahli": "الأهلي السعودي", "Al Ittihad": "الاتحاد",
}

POLL_SECONDS = 60        # كل قد إيه يشيك على الماتشات الشغالة
DISCOVER_MINUTES = 10    # كل قد إيه يدور على ماتشات جديدة النهارده
LINEUP_ALERT = True      # يبعت تنبيه أول ما التشكيلة الرسمية تنزل
FPL_NEWS = True          # أخبار الفانتازي: إصابات قبل الجولة، فورمة اللاعيبة، وأحسن لاعيبة بعد كل جولة
NEWS_MINUTES = 15        # كل قد إيه يفحص أخبار FPL (الملف بيتحمل مضغوط ~180KB)
FORM_TOP = 15            # أد إيه لاعيب (الأكتر تملّكًا) يفحص فورمتهم قبل الجولة
FPL_DEADLINE = True      # تذكير قبل ديدلاين الجولة بـ 24 ساعة وبساعتين
FPL_PRICES = True        # أسعار: توقع قبل التغيير (تقدير) + اللي اتغير فعلًا
PRICE_PREDICT_HOUR = 22  # الساعة كام بتوقيت القاهرة ينزل توقع الأسعار (مرة في اليوم)
FPL_STATS = True         # إحصائيات لاعيبة وفرق من FPL في أي وقت (بالفاصل اللي تحته)
STATS_PER_DAY = 8        # حد أقصى إحصائيات في اليوم (اتقلل بطلب كريم)
QUIET_START, QUIET_END = 2, 9   # وقت الهدوء: الإحصائيات بس اللي بتقف 2-9 الصبح بتوقيت القاهرة
STATS_HOURS = (9.0, 23.5)  # وقت الهدوء 2-9: الإحصائيات بتبدأ من 9 الصبح لـ 11:30 بالليل بتوقيت القاهرة
STATS_EVERY_MIN = 90     # أقل فاصل بين إحصائية والتانية (دقيقة) (اتزود من 30 بطلب كريم)
STATS_GAP_MIN = 2       # أقل فاصل بعد أي بوست تاني بالجروب (دقيقة)
STATS_NO_REPEAT_DAYS = 7 # نفس صاحب المركز الأول مش بيتكرر قبل أسبوع
STATS_AVOID_MATCHES = False  # True = ماتنزلش إحصائيات وقت الماتشات
NEWS_FEED = True         # أخبار وإشاعات انتقالات ولاعيبة وفرق من RSS (سكاي سبورتس وBBC)
FEED_MINUTES = 10        # كل قد إيه يفحص الأخبار
FEED_GAP_MIN = 0        # أقل فاصل بين خبر والتاني (دقيقة)
FEED_MAX_AGE_H = 14       # مش بينشر خبر أقدم من كده (ساعة)
FEED_PER_DAY = 9999        # حد أقصى أخبار في اليوم
TRANSLATE = True         # ترجمة العناوين للعربي (آلية ومجانية). لو وقعت البوت ينزل الخبر بالإنجليزي بس
TRANSLATE_DAILY_CHARS = 60000  # حد يومي أمان (MyMemory المجاني ~5000 حرف في اليوم)
LEAKS = True             # فقرة التسريبات: أخبار تشكيلة وإصابات من الصحف وقناة فابريزيو، وملخص قبل الديدلاين بساعتين
FIRST_POLL_MAX_MIN = 45
LEAK_MINUTES = 3         # كل قد إيه يفحص التسريبات
LEAK_GAP_SEC = 20        # أقل فاصل بين تسريب والتاني (ثانية)
LEAK_MAX_AGE_H = 18      # مش بينشر تسريب أقدم من كده
CAPTAIN_POLL = True      # استفتاء الكابتن قبل الديدلاين بـ 24 ساعة، والنتيجة بعد الجولة
LEAGUE_ID = 1288465      # دوري "تالته ثانوي" على FPL: ترتيب بعد كل جولة (0 = اقفله)
FPL_DC_ALERT = True      # يبعت تنبيه لما لاعب يكمّل مساهماته الدفاعية في الفانتازي (+2 نقطة)

# حدود المساهمات الدفاعية في FPL (موسم 2026/27، من الموقع الرسمي):
# مدافع: 10 (تشتيت+بلوك+اعتراض+تدخلات) · وسط/هجوم: 12 (+استخلاصات) · الحارس: مفيش

# ====================== من هنا ورا متعدلش حاجة ======================

ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/{}"
TG = "https://api.telegram.org/bot{}/{}"
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "koora_bot_state.json")
STATE_FILE_PATH = STATE_FILE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      "Accept": "application/json,text/plain,*/*", "Accept-Encoding": "gzip"}


def log(msg):
    print("[%s] %s" % (datetime.now(CAIRO).strftime("%H:%M:%S"), msg), flush=True)


def http_get_json(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
                if raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                return json.loads(raw.decode("utf-8"))
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


# بعد تشغيل جديد من غير ملف حالة (Render المجاني بيمسحه): كل الفقرات غير الماتشات الحية بتسجّل اللي موجود بس وما بتنشرش
# حاجة قديمة. الكتم بيشتغل أول MUTE_MIN دقيقة بس، وبعدها كل حاجة بتنزل عادي.
FRESH_BOOT = not os.path.exists(STATE_FILE_PATH) if "STATE_FILE_PATH" in globals() else False
MUTE_MIN = 6
_mute = {"on": False, "until": 0.0}


def _muted_send(method):
    return _mute["on"] and method in ("sendMessage", "sendPhoto", "sendDocument", "sendPoll", "sendMediaGroup", "sendVideo", "sendAnimation")


def tg_call(method, payload=None):
    if _muted_send(method):
        log("🔇 كتم بعد التشغيل (%s): %s" % (method, str((payload or {}).get("text") or (payload or {}).get("caption") or (payload or {}).get("question") or "")[:60].replace("\n", " ")))
        return None if method == "sendPoll" else {"ok": True, "result": {"message_id": 0}}
    url = TG.format(BOT_TOKEN, method)
    data = json.dumps(payload or {}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        if e.code == 429:  # تليجرام بيطلب نبطّأ
            try:
                wait = json.loads(body)["parameters"]["retry_after"]
            except Exception:
                wait = 5
            time.sleep(wait + 1)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        log("Telegram error %s: %s" % (e.code, body[:200]))
        if e.code == 400 and payload and payload.get("chat_id") is not None and not payload.get("_retried"):
            try:
                new_id = json.loads(body)["parameters"]["migrate_to_chat_id"]
            except Exception:
                new_id = None
            if new_id:
                global CHAT_ID
                old_id = str(payload["chat_id"])
                if state.get("chat_id") and str(state["chat_id"]) == old_id or old_id == str(CHAT_ID):
                    state["migrated_from"] = old_id
                    state["chat_id"] = str(new_id)
                    state["bound"] = True
                    CHAT_ID = str(new_id)
                    save_state()
                log("🔁 الجروب اتحول لسوبر جروب. غيرت الرقم من %s لـ %s تلقائي." % (old_id, new_id))
                p2 = dict(payload)
                p2["chat_id"] = str(new_id)
                p2["_retried"] = True
                return tg_call(method, {k: v for k, v in p2.items() if k != "_retried"}) if False else _retry_call(method, p2)
        if e.code == 409:
            log("⚠️ فيه نسخة تانية من البوت شغالة بنفس التوكن (تيرمكس؟). اقفل واحدة منهم.")
            time.sleep(20)
        return None


def _retry_call(method, payload):
    payload = dict(payload)
    payload.pop("_retried", None)
    url = TG.format(BOT_TOKEN, method)
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        log("Telegram error %s (بعد التحويل): %s" % (e.code, e.read().decode("utf-8", "replace")[:200]))
        return None


def send(text, chat=None):
    """الإرسال للجروب المربوط بس. لو مفيش جروب مربوط مش بيبعت أي حاجة."""
    target = chat if chat is not None else bound_chat()
    if not target:
        log("مفيش جروب مربوط، مش هبعت: " + text.split("\n")[0][:40])
        return None
    res = tg_call("sendMessage", {"chat_id": target, "text": text,
                                  "disable_web_page_preview": True})
    if res and res.get("ok") and not _mute["on"]:
        log("📨 " + text.split("\n")[0][:80])
        if target == bound_chat():
            state["last_post"] = time.time()
    time.sleep(1.1)  # حد تليجرام: رسالة في الثانية للجروب
    return res


def bound_chat():
    """الجروب الحقيقي المربوط (أو None). مفيش حاجة تانية بتحدده."""
    if state.get("bound") and state.get("chat_id"):
        return str(state["chat_id"])
    return None


# ----------------------- الحالة المحفوظة -----------------------

def load_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            s = json.load(f)
            s.setdefault("matches", {})
            if s.get("chat_id") and not s.get("bound"):
                # نسخة قديمة اختارت الجروب من أول رسالة: مش موثوق، لازم ربط من جديد
                s["chat_id"] = ""
            return s
    except Exception:
        return {"matches": {}}


def save_state():
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False)
    except Exception as e:
        log("مش قادر أحفظ الحالة: %s" % e)


state = load_state()


# ----------------------- أدوات مساعدة -----------------------

def cairo_day(dt=None):
    return (dt or datetime.now(CAIRO)).strftime("%Y-%m-%d")


def team_disp(team):
    """اسم الفريق للعرض: عربي لو معروف، وإلا الاسم المختصر الإنجليزي."""
    names = [team.get("displayName", ""), team.get("shortDisplayName", ""), team.get("name", "")]
    for n in names:
        for key, ar in TEAM_NAMES_AR.items():
            if key.lower() in n.lower():
                return ar
    return team.get("shortDisplayName") or team.get("displayName") or "؟"


def team_match_filter(team):
    """لو TEAMS مملوء: هل الفريق ده من المطلوبين؟"""
    if not TEAMS:
        return True
    names = " ".join([team.get("displayName", ""), team.get("shortDisplayName", ""), team.get("name", "")]).lower()
    return any(k.lower() in names for k in TEAMS)


def comp_of(summary):
    return (summary.get("header", {}).get("competitions") or [{}])[0]


def sides_of(comp):
    comps = comp.get("competitors", [])
    home = next((c for c in comps if c.get("homeAway") == "home"), comps[0] if comps else {})
    away = next((c for c in comps if c.get("homeAway") == "away"), comps[1] if len(comps) > 1 else {})
    return home, away


def scoreline(comp):
    home, away = sides_of(comp)
    h = team_disp(home.get("team", {}))
    a = team_disp(away.get("team", {}))
    hs = home.get("score", "-")
    as_ = away.get("score", "-")
    return "%s %s - %s %s" % (h, hs, as_, a)


def phase_of(comp):
    ty = (comp.get("status") or {}).get("type") or {}
    st = ty.get("state")
    if st == "pre":
        return "pre"
    if st == "post":
        return "post"
    if ty.get("name") == "STATUS_HALFTIME":
        return "ht"
    period = (comp.get("status") or {}).get("period") or 1
    return "in2" if period >= 2 else "in1"


def kick_time_cairo(iso):
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(CAIRO)
        h = dt.hour
        suffix = "م" if h >= 12 else "ص"
        h12 = h % 12 or 12
        return "%d:%02d %s" % (h12, dt.minute, suffix)
    except Exception:
        return ""


def fmt_event(ev, comp):
    """يحوّل حدث ESPN لرسالة عربية. يرجع None لو الحدث مش للنشر."""
    t = ((ev.get("type") or {}).get("type") or "").lower()
    minute = ((ev.get("clock") or {}).get("displayValue") or "").strip()
    m = " (%s)" % minute if minute else ""
    ps = [((p.get("athlete") or {}).get("displayName") or "") for p in (ev.get("participants") or [])]
    ps = [p for p in ps if p]
    who = ps[0] if ps else ""

    if t == "own-goal":
        return "🥅 جون عكسي! %s%s\n%s" % (who, m, scoreline(comp))
    if t.startswith("penalty") and ("missed" in t or "saved" in t):
        return "❌ %s ضيّع ضربة جزاء%s\n%s" % (who, m, scoreline(comp))
    if t.startswith("goal") or t.startswith("penalty---scored") or t == "penalty---scored":
        extra = ""
        if "penalty" in t:
            extra = " (من ضربة جزاء)"
        elif "free-kick" in t:
            extra = " (من ضربة حرة)"
        assist = ("\n🅰️ صناعة: " + ps[1]) if len(ps) > 1 else ""
        return "⚽ جون! %s%s%s%s\n%s" % (who, m, extra, assist, scoreline(comp))
    if t == "yellow-card":
        return "🟨 إنذار: %s%s" % (who, m)
    if t == "second-yellow-card":
        return "🟥 إنذار تاني = طرد: %s%s" % (who, m)
    if t == "red-card":
        return "🟥 طرد: %s%s" % (who, m)
    if t == "substitution":
        off = ps[1] if len(ps) > 1 else ""
        return "🔄 تبديل: نزول %s%s" % (who, (" مكان " + off) if off else "") + m
    # kickoff / halftime / delays / end-of-match بتتغطى من رسائل الحالة
    return None


# ----------------------- اكتشاف ماتشات النهارده -----------------------

def discover():
    """يدور في الدوريات المختارة عن ماتشات النهارده (بتوقيت القاهرة)."""
    today = cairo_day()
    found = 0
    for slug in LEAGUES:
        try:
            d = http_get_json(ESPN.format(slug, "scoreboard?dates=" + today.replace("-", "")))
        except Exception as e:
            log("مشكلة في جلب %s: %s" % (slug, e))
            continue
        for e in d.get("events", []):
            try:
                dt = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(CAIRO)
            except Exception:
                continue
            if cairo_day(dt) != today:
                continue
            comp = (e.get("competitions") or [{}])[0]
            home, away = sides_of(comp)
            if not (team_match_filter(home.get("team", {})) or team_match_filter(away.get("team", {}))):
                continue
            eid = e.get("id")
            if eid and eid not in state["matches"]:
                state["matches"][eid] = {
                    "slug": slug, "date": today, "kick": dt.timestamp(),
                    "phase": None, "seen": [], "synced": False,
                    "lineup": False, "done": False,
                }
                found += 1
    # تنضيف الماتشات القديمة (أقدم من يومين)
    old = [k for k, v in state["matches"].items() if v.get("date", today) < cairo_day(datetime.now(CAIRO) - timedelta(days=2))]
    for k in old:
        del state["matches"][k]
    if found:
        log("لقيت %d ماتش جديد النهارده" % found)
    return found


# ----------------------- متابعة ماتش واحد -----------------------


# ----------------------- بوستر التشكيلة الرسمي من النادي (توتنهام بس، لأن مواقع باقي الأندية مقفولة أو مفيهاش) -----------------------
LINEUP_POSTER = True


def tottenham_poster(names):
    """بيدور في RSS موقع توتنهام الرسمي على خبر 'Confirmed line-ups' للماتش وبيرجّع (رابط صورة البوستر الأصلية، رابط الخبر)."""
    low = " ".join(names).lower()
    if "tottenham" not in low:
        return None
    req = urllib.request.Request("https://www.tottenhamhotspur.com/rss", headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        root = ET.fromstring(r.read())
    others = [n.lower() for n in names if "tottenham" not in n.lower()]
    for it in root.iter("item"):
        title = (it.findtext("title") or "")
        tl = title.lower()
        if "line-up" not in tl and "lineup" not in tl:
            continue
        if "confirmed" not in tl:
            continue
        if others and not any(o.split()[0] in tl or o in tl for o in others):
            continue
        link = (it.findtext("link") or "").strip()
        if not link:
            continue
        req = urllib.request.Request(link, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            html = r.read().decode("utf-8", "replace")
        m = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', html)
        if m and "line" not in title.lower() and False:
            return None
        if m and ("starting" in m.group(1).lower() or "xi" in m.group(1).lower() or "lineup" in m.group(1).lower() or "line-up" in m.group(1).lower()):
            return m.group(1), link
    return None


def poll_match(eid, info):
    try:
        s = http_get_json(ESPN.format(info["slug"], "summary?event=" + eid))
    except Exception as e:
        log("مشكلة في جلب الماتش %s: %s" % (eid, e))
        return
    comp = comp_of(s)
    home, away = sides_of(comp)
    title = "%s × %s" % (team_disp(home.get("team", {})), team_disp(away.get("team", {})))
    lg = LEAGUES.get(info["slug"], info["slug"])
    phase = phase_of(comp)
    events = s.get("keyEvents", []) or []
    events.sort(key=lambda e: ((e.get("clock") or {}).get("value") or 0))

    # أول مرة نشوف الماتش: منغرقش الجروب بالأحداث القديمة، بعت ملخص بس
    if not info["synced"]:
        info["seen"] = [e.get("id") for e in events if e.get("id")]
        info["phase"] = phase
        info["synced"] = True
        quiet = CLOUD and not CLOUD_SYNC_MSGS
        if quiet:
            pass
        elif phase == "pre":
            send("⏳ النهارده في %s:\n%s — الساعة %s" % (lg, title, kick_time_cairo(comp.get("date", ""))))
        elif phase in ("in1", "in2", "ht"):
            clk = ((comp.get("status") or {}).get("displayClock") or "").strip()
            send("🔴 ماتش شغال دلوقتي في %s:\n%s %s" % (lg, scoreline(comp), ("(دقيقة " + clk + ")") if clk else ""))
        if phase not in ("pre", "in1", "in2", "ht"):
            info["done"] = True  # خلصان قبل ما نشوفه، مفيش داعي لرسالة
        save_state()
        return

    # رسائل تغيّر حالة الماتش
    if phase != info["phase"]:
        prev = info["phase"]
        if phase == "in1" and prev == "pre":
            send("🟢 اتلعبت دلوقتي!\n%s — %s" % (title, lg))
        elif phase == "ht":
            send("⏸️ استراحة\n%s" % scoreline(comp))
        elif phase == "in2" and prev == "ht":
            send("▶️ الشوط التاني بدأ\n%s" % scoreline(comp))
        elif phase == "post":
            send("🏁 نهاية الماتش\n%s" % scoreline(comp))
            info["done"] = True
        info["phase"] = phase

    # تنبيه التشكيلة الرسمية
    if LINEUP_ALERT and not info["lineup"] and phase == "pre":
        ro = s.get("rosters") or []
        ok = [r for r in ro if len([p for p in (r.get("roster") or []) if p.get("starter")]) >= 7]
        if len(ok) >= 2:
            forms = " × ".join([r.get("formation") or "؟" for r in ok[:2]])
            send("📋 التشكيلة الرسمية نزلت!\n%s\nالفورميشن: %s" % (title, forms))
            info["lineup"] = True

    # بوستر التشكيلة الأصلي من النادي (لو لقيناه)؛ بنحاول لحد 40 مرة بعد ما التشكيلة تنزل
    if LINEUP_POSTER and info.get("lineup") and not info.get("poster") and info.get("ptry", 0) < 40 and phase in ("pre", "in1"):
        info["ptry"] = info.get("ptry", 0) + 1
        try:
            nm = [str((c.get("team") or {}).get("displayName") or "") for c in (home, away)]
            pr = tottenham_poster(nm)
            if pr:
                res = tg_call("sendPhoto", {"chat_id": bound_chat(), "photo": pr[0],
                                            "caption": "🖼️ بوستر التشكيلة الرسمي من موقع نادي توتنهام\n%s\n📡 المصدر: tottenhamhotspur.com" % title})
                info["poster"] = True
                if res and res.get("ok"):
                    state["last_post"] = time.time()
                    log("🖼️ بوستر تشكيلة: " + title)
                    time.sleep(1.1)
        except Exception as e:
            log("بوستر التشكيلة: %s" % e)

    # الأحداث الجديدة
    for ev in events:
        evid = ev.get("id")
        if not evid or evid in info["seen"]:
            continue
        msg = fmt_event(ev, comp)
        info["seen"].append(evid)
        if msg:
            send("%s\n— %s · %s" % (msg, title, lg))
    save_state()


# ----------------------- مساهمات FPL الدفاعية -----------------------

fpl_cache = {"bs": None, "bs_at": 0}


def fpl_bootstrap(max_age=6 * 3600):
    if fpl_cache["bs"] and time.time() - fpl_cache["bs_at"] < max_age:
        return fpl_cache["bs"]
    d = http_get_json("https://fantasy.premierleague.com/api/bootstrap-static/")
    if d and d.get("elements"):
        fpl_cache["bs"] = d
        fpl_cache["bs_at"] = time.time()
        return d
    return None


def poll_fpl_dc():
    """ينبّه لما لاعب يوصل لحد المساهمات الدفاعية. شغال بس أثناء ماتشات إنجليزي لايف."""
    any_live = any(v.get("slug") == "eng.1" and not v.get("done") and v.get("phase") in ("in1", "in2", "ht")
                   for v in state["matches"].values())
    if not any_live:
        return
    try:
        bs = fpl_bootstrap()
        if not bs:
            return
        gw = next((e["id"] for e in bs["events"] if e.get("is_current")), None)
        if not gw:
            return
        if state.get("dc_gw") != gw:
            state["dc_gw"] = gw
            state["dc_done"] = []
            state["dc_seeded"] = False
        live = http_get_json("https://fantasy.premierleague.com/api/event/%d/live/" % gw)
    except Exception as e:
        log("مشكلة في بيانات FPL: %s" % e)
        return
    elems = {e["id"]: e for e in bs["elements"]}
    teams = {t["id"]: t["name"] for t in bs["teams"]}
    pos_ar = {2: "مدافع", 3: "وسط", 4: "هجوم"}
    crossed = []
    for row in live.get("elements", []):
        el = elems.get(row["id"])
        if not el or el["element_type"] == 1:
            continue
        target = 10 if el["element_type"] == 2 else 12
        dc = (row.get("stats") or {}).get("defensive_contribution", 0)
        if dc >= target:
            crossed.append((row["id"], el, dc, target))
    # أول مرة في الجولة: متغرقش الجروب باللي عدّوا الحد قبل ما البوت يشتغل
    if not state.get("dc_seeded"):
        state["dc_done"] = [pid for pid, _, _, _ in crossed]
        state["dc_seeded"] = True
        save_state()
        return
    crossed.sort(key=lambda x: -x[2])
    for pid, el, dc, target in crossed[:5]:
        if pid in state["dc_done"]:
            continue
        state["dc_done"].append(pid)
        tname = team_disp({"displayName": teams.get(el["team"], ""), "shortDisplayName": teams.get(el["team"], "")})
        send("💪 %s (%s · %s) كمّل مساهماته الدفاعية ✅\n%d مساهمة (الهدف %d) → +2 نقطتين فانتازي · الجولة %d"
             % (el["web_name"], tname, pos_ar.get(el["element_type"], ""), dc, target, gw))
    save_state()


# ----------------------- أخبار الفانتازي (مصدرها FPL الرسمي بس) -----------------------
# مهم: ده مش مؤتمرات صحفية. FPL بيحدّث ملاحظات الإصابات بنفسه وساعات بيتأخر.
# البوت بينشر لما الملاحظة تتغير بس، ومبيألفش أي خبر.

FPL = "https://fantasy.premierleague.com/api/"
STATUS_AR = {"i": "مصاب", "d": "مشكوك في مشاركته", "s": "موقوف"}


def _fpl_events(bs):
    cur = next((e for e in bs["events"] if e.get("is_current")), None)
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    return cur, nxt


def _next_gw_teams(gw):
    """بيرجع {team_id: اسم الخصم} للجولة، أو {} لو مش متاح."""
    fx = http_get_json(FPL + "fixtures/?event=%d" % gw)
    out = {}
    for f in fx or []:
        out[f["team_h"]] = f["team_a"]
        out[f["team_a"]] = f["team_h"]
    return out


def _tn(bs, tid):
    n = next((t["name"] for t in bs["teams"] if t["id"] == tid), "")
    return team_disp({"displayName": n, "shortDisplayName": n})


def news_injuries(bs, gw, teams_playing):
    """بيرجع نص رسالة الإصابات الجديدة أو None. أول مرة بس بيسجّل من غير ما ينشر."""
    seen = state.setdefault("news_seen", {})
    first = not state.get("news_seeded")
    fresh = []
    for el in bs["elements"]:
        key = "%s|%s|%s" % (el.get("status"), el.get("news_added") or "", el.get("news") or "")
        pid = str(el["id"])
        old = seen.get(pid)
        seen[pid] = key
        if first or old == key:
            continue
        if el["team"] not in teams_playing:
            continue
        try:
            own = float(el.get("selected_by_percent") or 0)
        except ValueError:
            own = 0
        if own < 0.5:
            continue
        st = el.get("status")
        news = el.get("news") or ""
        low = news.lower()
        if "joined" in low or "departed" in low:
            continue
        if st in STATUS_AR or (news and (el.get("chance_of_playing_next_round") or 100) < 100):
            fresh.append((own, el, "bad"))
        elif old and old.split("|")[0] in STATUS_AR and st == "a":
            fresh.append((own, el, "back"))
    state["news_seeded"] = True
    if not fresh:
        return None
    fresh.sort(key=lambda x: -x[0])
    lines = ["🩺 أخبار الإصابات قبل الجولة %d (من FPL الرسمي)" % gw]
    for own, el, kind in fresh[:8]:
        t = _tn(bs, el["team"])
        if kind == "back":
            lines.append("✅ %s (%s) رجع متاح" % (el["web_name"], t))
        else:
            ch = el.get("chance_of_playing_next_round")
            extra = (" · احتمال يلعب %d%%" % ch) if ch is not None else ""
            lines.append("⚠️ %s (%s): %s%s\n    «%s»" % (el["web_name"], t, STATUS_AR.get(el["status"], "في شك"), extra, el.get("news")))
    if len(fresh) > 8:
        lines.append("… و%d لاعيبة تانيين." % (len(fresh) - 8))
    lines.append("ℹ️ دي ملاحظات FPL نفسها، مش مؤتمرات صحفية، وممكن تتأخر أو تتغير.")
    return "\n".join(lines)


def news_form(bs, gw, teams_playing):
    """فورمة آخر 7 ماتشات لأكتر اللاعيبة تملّكًا في الجولة الجاية."""
    cands = []
    for el in bs["elements"]:
        if el["team"] not in teams_playing or el.get("status") not in ("a", "d"):
            continue
        if (el.get("chance_of_playing_next_round") or 100) < 75:
            continue
        try:
            cands.append((float(el.get("selected_by_percent") or 0), el))
        except ValueError:
            pass
    cands.sort(key=lambda x: -x[0])
    rows = []
    for own, el in cands[:FORM_TOP]:
        try:
            d = http_get_json(FPL + "element-summary/%d/" % el["id"])
        except Exception as e:
            log("فورمة FPL: %s" % e)
            continue
        played = [h for h in d.get("history", []) if h.get("minutes", 0) > 0][-7:]
        if len(played) < 4:
            continue
        g = sum(h["goals_scored"] for h in played)
        a = sum(h["assists"] for h in played)
        if g >= 4 or a >= 4 or g + a >= 6:
            rows.append((g + a, el, g, a, len(played)))
    if not rows:
        return None
    rows.sort(key=lambda x: -x[0])
    lines = ["📈 فورمة نار قبل الجولة %d (آخر ماتشات لعبها اللاعيب، من FPL)" % gw]
    for _, el, g, a, n in rows[:6]:
        parts = []
        if g:
            parts.append("%d أهداف" % g if g > 2 else "هدفين" if g == 2 else "هدف")
        if a:
            parts.append("%d أسيست" % a)
        lines.append("🔥 %s (%s): %s في آخر %d ماتشات" % (el["web_name"], _tn(bs, el["team"]), " و".join(parts), n))
    return "\n".join(lines)


def news_after_gw(bs, ev):
    gw = ev["id"]
    elems = {e["id"]: e for e in bs["elements"]}

    def nm(pid):
        el = elems.get(pid)
        return "%s (%s)" % (el["web_name"], _tn(bs, el["team"])) if el else "?"
    lines = ["🏆 ملخص الفانتازي بعد الجولة %d" % gw]
    live = http_get_json(FPL + "event/%d/live/" % gw)
    top = sorted(live.get("elements", []), key=lambda r: -(r.get("stats") or {}).get("total_points", 0))[:5]
    if top:
        lines.append("⭐ أحسن اللاعيبة:")
        for r in top:
            lines.append("  • %s: %d نقطة" % (nm(r["id"]), r["stats"]["total_points"]))
    if ev.get("most_captained"):
        lines.append("©️ الأكتر كابتن: %s" % nm(ev["most_captained"]))
    if ev.get("most_selected"):
        lines.append("👥 الأكتر اختيارًا: %s" % nm(ev["most_selected"]))
    if ev.get("most_transferred_in"):
        lines.append("➕ الأكتر انتقالًا للفرق: %s" % nm(ev["most_transferred_in"]))
    if ev.get("average_entry_score"):
        lines.append("📊 متوسط النقط: %s · أعلى نتيجة: %s" % (ev["average_entry_score"], ev.get("highest_score")))
    return "\n".join(lines) if top else None


# ----------------------- ديدلاين وأسعار -----------------------

def poll_deadline():
    try:
        bs = fpl_bootstrap()
        if not bs:
            return
        _, nxt = _fpl_events(bs)
        if not nxt or not nxt.get("deadline_time"):
            return
        gw = nxt["id"]
        dl = datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00"))
        left = (dl - datetime.now(timezone.utc)).total_seconds()
        if left <= 0:
            return
        sent = state.setdefault("dl_sent", {})
        d_c = dl.astimezone(CAIRO)
        days = ["الإثنين", "التلات", "الأربع", "الخميس", "الجمعة", "السبت", "الحد"]
        when = "%s %s الساعة %s" % (days[d_c.weekday()], d_c.strftime("%d/%m"), d_c.strftime("%H:%M"))
        if left <= 2 * 3600 and not sent.get("%d-2" % gw):
            sent["%d-2" % gw] = sent["%d-24" % gw] = True
            send_with_card("⏰ باقي ساعتين على ديدلاين الجولة %d!\nآخر ميعاد لتظبيط الفريق: %s (توقيت القاهرة). ظبط تشكيلتك والكابتن دلوقتي." % (gw, when),
                           lambda: card_deadline(gw, "ساعتين", when, "ظبط تشكيلتك والكابتن دلوقتي"))
            save_state()
        elif left <= 24 * 3600 and not sent.get("%d-24" % gw):
            sent["%d-24" % gw] = True
            send_with_card("⏳ باقي أقل من 24 ساعة على ديدلاين الجولة %d.\nآخر ميعاد: %s (توقيت القاهرة). شوف الإصابات واعمل تغييراتك." % (gw, when),
                           lambda: card_deadline(gw, "أقل من 24 ساعة", when, "شوف الإصابات واعمل تغييراتك"))
            save_state()
    except Exception as e:
        log("مشكلة في ديدلاين FPL: %s" % e)


def price_changes(bs):
    """اللي سعره اتغير فعلًا (من فرق now_cost). أول مرة بس بيسجّل."""
    prices = state.setdefault("prices", {})
    first = not state.get("prices_seeded")
    up, down = [], []
    for el in bs["elements"]:
        pid = str(el["id"])
        old = prices.get(pid)
        prices[pid] = el["now_cost"]
        if first or old is None or old == el["now_cost"]:
            continue
        try:
            own = float(el.get("selected_by_percent") or 0)
        except ValueError:
            own = 0
        (up if el["now_cost"] > old else down).append((own, el, old))
    state["prices_seeded"] = True
    if not up and not down:
        return None
    up.sort(key=lambda x: -x[0])
    down.sort(key=lambda x: -x[0])

    def line(sign, own, el, old):
        return "%s %s (%s): %.1f ← %.1f" % (sign, el["web_name"], _tn(bs, el["team"]), el["now_cost"] / 10, old / 10)
    lines = ["💰 تغيير الأسعار (حصل فعلًا، من FPL الرسمي)"]
    if up:
        lines.append("📈 غِلي:")
        lines += [line("▲", *x) for x in up[:10]]
    if down:
        lines.append("📉 رِخِص:")
        lines += [line("▼", *x) for x in down[:10]]
    extra = max(0, len(up) - 10) + max(0, len(down) - 10)
    if extra:
        lines.append("… و%d تانيين." % extra)
    return "\n".join(lines)


def _pf(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def price_predict(bs):
    """توقع الأسعار من FPL الرسمي نفسه (صفحة Price Changes): الحقول price_change_percent و
    price_change_projections[0].projected_percent و likelihood. مفيش حساب من عندنا."""
    rise, fall = [], []
    for el in bs["elements"]:
        if el.get("price_change_locked_until"):
            continue
        proj = el.get("price_change_projections") or []
        p0 = proj[0] if proj else {}
        like = p0.get("likelihood")
        cur = _pf(el.get("price_change_percent"))
        pred = _pf(p0.get("projected_percent"))
        if like is None or cur is None:
            continue
        if like >= 4:
            rise.append((like, pred if pred is not None else cur, cur, el))
        elif like <= -4:
            fall.append((-like, -(pred if pred is not None else cur), cur, el))
    if not rise and not fall:
        return None
    rise.sort(key=lambda x: (-x[0], -x[1]))
    fall.sort(key=lambda x: (-x[0], -x[1]))
    nxt = ""
    try:
        now = datetime.now(timezone.utc)
        ds = [datetime.fromisoformat(d.replace("Z", "+00:00")) for d in
              (bs.get("game_config", {}).get("settings", {}).get("price_change_deadlines") or [])]
        ds = [d for d in ds if d > now]
        if ds:
            nxt = " · التغيير الجاي: %s بتوقيت القاهرة" % min(ds).astimezone(CAIRO).strftime("%H:%M %d/%m")
    except Exception:
        pass
    lines = ["🔮 توقع الأسعار (من صفحة Price Changes في FPL الرسمي)%s" % nxt]

    def fmt(sign, rows):
        out = []
        for like, pred, cur, el in rows[:8]:
            tag = "ترجيح قوي" if like >= 5 else "محتمل"
            out.append("%s %s (%s) %.1f · %s · تقدم %+.0f%% ← متوقع %+.0f%%" % (
                sign, el["web_name"], _tn(bs, el["team"]), el["now_cost"] / 10, tag,
                cur, pred if sign == "▲" else -pred))
        return out
    if rise:
        lines.append("📈 متوقع يغلوا:")
        lines += fmt("▲", rise)
    if fall:
        lines.append("📉 متوقع يرخصوا:")
        lines += fmt("▼", fall)
    def _pr(rows, sign):
        return [dict(name=el["web_name"], team=_tn(bs, el["team"]), price=el["now_cost"] / 10, cur=cur,
                     pred=sign * abs(pred), code=el["code"], sure=like >= 5) for like, pred, cur, el in rows[:5]]
    _pd = nxt.replace(" · التغيير الجاي: ", "التغيير الجاي ") if nxt else "من صفحة الأسعار في FPL"
    _card["fn"] = lambda: card_prices(_pr(rise, 1), _pr(fall, -1), _pd)
    lines.append("ℹ️ ده تقدير FPL نفسه، إرشاد مش ضمان وممكن ميحصلش. النسبة مؤشر تقدم نحو حد التغيير مش احتمال. بيتحدث كل 15 دقيقة تقريبًا.")
    return "\n".join(lines)


# ----------------------- إحصائية اليوم (من FPL بس) -----------------------

PLAYER_STATS = [
    ("goals_scored", "⚽ هدافين الدوري الموسم ده", "هدف", None),
    ("assists", "🎯 أكتر صنّاع أهداف (أسيست)", "أسيست", None),
    ("total_points", "⭐ أكتر اللاعيبة نقط في الفانتازي", "نقطة", None),
    ("bonus", "🎁 أكتر نقط بونص", "نقطة بونص", None),
    ("expected_goal_involvements", "📐 أعلى مساهمات أهداف متوقعة (xGI)", "xGI", None),
    ("defensive_contribution", "💪 أكتر المدافعين مساهمات دفاعية", "مساهمة", 2),
    ("saves", "🧤 أكتر الحراس تصديات", "تصدي", 1),
    ("clean_sheets", "🛡️ أكتر المدافعين والحراس كلين شيت", "كلين شيت", (1, 2)),
    ("yellow_cards", "🟨 أكتر لاعيبة كروت صفرا", "كارت", None),
    ("selected_by_percent", "👥 الأكتر تملّكًا في الفانتازي", "%", None),
    ("form", "🔥 أحسن فورمة فانتازي دلوقتي", "فورمة", None),
    ("ict_index", "🧠 أعلى ICT (تأثير وإبداع وتهديد)", "ICT", None),
    ("now_cost", "💷 أغلى اللاعيبة في الفانتازي", "مليون", None),
    ("transfers_in_event", "➕ الأكتر انتقالًا لفرق الفانتازي الجولة دي", "انتقال", None),
    ("expected_goals", "🎯 أعلى xG (أهداف متوقعة)", "xG", (3, 4)),
    ("transfers_out_event", "➖ الأكتر خروجًا من فرق الفانتازي الجولة دي", "خروج", None),
    ("points_per_game", "📈 أعلى متوسط نقط في الماتش (لاعيبة لعبوا 900 دقيقة+)", "نقطة/ماتش", "min900"),
    ("value_season", "💎 أحسن قيمة مقابل السعر (نقط ÷ سعر)", "قيمة", "min900"),
]
TEAM_STATS = [
    ("goals_scored", "⚽ أكتر الفرق تسجيلًا (أهداف لاعيبتها)", "هدف"),
    ("assists", "🎯 أكتر الفرق أسيست", "أسيست"),
    ("total_points", "⭐ أكتر الفرق نقط فانتازي", "نقطة"),
    ("yellow_cards", "🟨 أكتر الفرق كروت صفرا", "كارت"),
    ("bonus", "🎁 أكتر الفرق نقط بونص", "نقطة بونص"),
    ("expected_goals", "📐 أعلى الفرق xG (أهداف متوقعة)", "xG"),
    ("red_cards", "🟥 أكتر الفرق كروت حمرا", "كارت"),
]
FLOAT_FIELDS = ("points_per_game", "value_season", "expected_goal_involvements", "expected_goals", "form", "ict_index", "selected_by_percent")


def _fmt(f, v):
    if f == "now_cost":
        return "%.1f" % (v / 10.0)
    if f in FLOAT_FIELDS:
        return "%.1f" % v
    return "%d" % v


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def spotlights(bs):
    """بطاقة لاعيب (الأكتر تملّكًا) وبطاقة فريق، كلها أرقام FPL."""
    out = []
    els = bs["elements"]
    pos_ar = {1: "حارس", 2: "مدافع", 3: "وسط", 4: "مهاجم"}
    for e in sorted(els, key=lambda x: -_num(x.get("selected_by_percent")))[:20]:
        if e.get("minutes", 0) <= 0:
            continue
        lines = ["🔎 بطاقة لاعيب: %s (%s · %s)" % (e["web_name"], _tn(bs, e["team"]), pos_ar.get(e["element_type"], "")),
                 "💷 السعر %.1f · 👥 مملوك %.1f%%" % (e["now_cost"] / 10.0, _num(e.get("selected_by_percent"))),
                 "⚽ %d هدف · 🎯 %d أسيست · ⏱️ %d دقيقة" % (e["goals_scored"], e["assists"], e["minutes"]),
                 "⭐ %d نقطة فانتازي · 🔥 فورمة %.1f" % (e["total_points"], _num(e.get("form"))),
                 "📊 من بيانات FPL الرسمية"]
        out.append(("p", ["p%d" % e["id"]], "\n".join(lines)))
    for t in bs["teams"]:
        mine = [e for e in els if e["team"] == t["id"]]
        if not mine:
            continue
        g = max(mine, key=lambda e: e["goals_scored"])
        a = max(mine, key=lambda e: e["assists"])
        pt = max(mine, key=lambda e: e["total_points"])
        if g["goals_scored"] <= 0:
            continue
        lines = ["🏟️ بطاقة فريق: %s" % _tn(bs, t["id"]),
                 "⚽ هداف الفريق: %s (%d)" % (g["web_name"], g["goals_scored"]),
                 "🎯 أكتر أسيست: %s (%d)" % (a["web_name"], a["assists"]),
                 "⭐ أكتر نقط فانتازي: %s (%d)" % (pt["web_name"], pt["total_points"]),
                 "📊 من بيانات FPL الرسمية"]
        out.append(("t", ["t%d" % t["id"]], "\n".join(lines)))
    return out


def stat_candidates(bs):
    """بيرجع قايمة (نوع، مفاتيح الكيانات، نص البوست) بالترتيب. كله محسوب من بيانات FPL."""
    out = []
    els = bs["elements"]
    for i in range(max(len(PLAYER_STATS), len(TEAM_STATS))):
        if i < len(PLAYER_STATS):
            f, title, unit, pos = PLAYER_STATS[i]
            pool = els
            if pos == "min900":
                pool = [e for e in els if e.get("minutes", 0) >= 900]
            elif pos is not None:
                allowed = pos if isinstance(pos, tuple) else (pos,)
                pool = [e for e in els if e["element_type"] in allowed]
            top = sorted(pool, key=lambda e: -_num(e.get(f)))[:3]
            if top and _num(top[0].get(f)) > 0:
                lines = [title]
                for n, e in enumerate(top, 1):
                    v = _num(e.get(f))
                    vs = _fmt(f, v)
                    lines.append("%d. %s (%s): %s %s" % (n, e["web_name"], _tn(bs, e["team"]), vs, unit))
                lines.append("📊 من بيانات FPL الرسمية")
                out.append(("p", ["p%d" % top[0]["id"]], "\n".join(lines)))
        if i < len(TEAM_STATS):
            f, title, unit = TEAM_STATS[i]
            tot = {}
            for e in els:
                tot[e["team"]] = tot.get(e["team"], 0) + _num(e.get(f))
            top = sorted(tot.items(), key=lambda x: -x[1])[:3]
            if top and top[0][1] > 0:
                lines = [title]
                for n, (tid, v) in enumerate(top, 1):
                    lines.append("%d. %s: %s %s" % (n, _tn(bs, tid), _fmt(f, v), unit))
                lines.append("📊 من بيانات FPL الرسمية")
                out.append(("t", ["t%d" % top[0][0]], "\n".join(lines)))
    out += spotlights(bs)
    # بالتناوب: لاعب، فريق، لاعب...
    ps = [c for c in out if c[0] == "p"]
    ts = [c for c in out if c[0] == "t"]
    mixed = []
    for k in range(max(len(ps), len(ts))):
        if k < len(ps):
            mixed.append(ps[k])
        if k < len(ts):
            mixed.append(ts[k])
    return mixed


def stats_allowed(now=None, force=False):
    now = now or datetime.now(CAIRO)
    if force:
        return True
    if not (STATS_HOURS[0] <= now.hour + now.minute / 60.0 < STATS_HOURS[1]):
        return False
    if state.get("stat_day") == cairo_day(now) and state.get("stat_count", 0) >= STATS_PER_DAY:
        return False
    t = now.timestamp()
    if t - state.get("last_post", 0) < STATS_GAP_MIN * 60:
        return False
    if t - state.get("stat_last", 0) < STATS_EVERY_MIN * 60:
        return False
    for v in (state.get("matches", {}).values() if STATS_AVOID_MATCHES else []):
        if v.get("done"):
            continue
        if v.get("phase") in ("in1", "in2", "ht"):
            return False
        if v.get("kick") and v["kick"] - t <= 3 * 3600:   # ماتش شغال أو هيبدأ في 3 ساعات
            return False
    return True


def _send_stat(text):
    """الإحصائية: كل التفاصيل جوه كارت، وتحتها عنوان قصير بس."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if len(lines) < 2:
        return send(text)
    title = lines[0]
    src = next((l for l in lines[1:] if "المصدر" in l or l.startswith("📡") or l.startswith("📊 من")), "من FPL الرسمي")
    body = [l for l in lines[1:] if l != src]
    rows = [((0, 255, 133) if i % 2 == 0 else (205, 190, 230), l) for i, l in enumerate(body)]
    return send_detail_card(title, text, lambda: card_text(title, "", rows, src, "stat"))


def poll_stat_of_day(force=False):
    try:
        if not stats_allowed(force=force):
            return
        bs = fpl_bootstrap()
        if not bs:
            return
        now = time.time()
        seen = state.setdefault("stat_seen", {})
        for k in [k for k, v in seen.items() if now - v > STATS_NO_REPEAT_DAYS * 86400]:
            del seen[k]
        cands = stat_candidates(bs)
        if not cands:
            return
        n = len(cands)
        start = state.get("stat_idx", 0) % n
        for off in range(n):
            idx = (start + off) % n
            kind, keys, text = cands[idx]
            if any(k in seen for k in keys):
                continue
            _send_stat(text)
            for k in keys:
                seen[k] = now
            state["stat_idx"] = idx + 1
            state["stat_last"] = now
            today = cairo_day()
            state["stat_count"] = state.get("stat_count", 0) + 1 if state.get("stat_day") == today else 1
            state["stat_day"] = today
            save_state()
            return
    except Exception as e:
        log("مشكلة في إحصائية اليوم: %s" % e)

# ----------------------- ترجمة آلية (MyMemory، وبعده Google كاحتياطي) -----------------------

_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _digits(t):
    return sorted(re.findall(r"\d+", t.translate(_AR_DIGITS)))


def _tr_mymemory(text):
    url = "https://api.mymemory.translated.net/get?" + urllib.parse.urlencode({"q": text, "langpair": "en|ar"})
    d = http_get_json(url, tries=1)
    if d.get("responseStatus") != 200 or d.get("quotaFinished"):
        return None
    return (d.get("responseData") or {}).get("translatedText")


def _tr_google(text):
    url = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode(
        {"client": "gtx", "sl": "auto", "tl": "ar", "dt": "t", "q": text})
    d = http_get_json(url, tries=1)
    return "".join(x[0] for x in d[0] if x and x[0])


TR_FAIL_TTL = 600
_tr_fail = {}


def _looks_english(t):
    w = " " + re.sub(r"[^a-z ]", " ", t.lower()) + " "
    return sum(1 for x in (" the ", " to ", " of ", " in ", " for ", " and ", " after ", " with ", " is ", " are ", " as ", " on ", " his ", " he ") if x in w) >= 1


def translate_ar(text):
    """بيرجع ترجمة عربي، أو None لو مفيش ترجمة موثوقة (وقتها الخبر ينزل بالإنجليزي بس)."""
    if not TRANSLATE or not text:
        return None
    cache = state.setdefault("tr_cache", {})
    if cache.get(text):
        return cache[text]
    if time.time() - _tr_fail.get(text, 0) < TR_FAIL_TTL:      # فشل قريب: نستنى شوية قبل ما نجرب تاني (مش للأبد)
        return None
    today = cairo_day()
    if state.get("tr_day") != today:
        state["tr_day"], state["tr_chars"] = today, 0
    if state["tr_chars"] + len(text) > TRANSLATE_DAILY_CHARS or len(text.encode("utf-8")) > 480:
        return None
    result = None
    for fn in ((_tr_mymemory, _tr_google) if _looks_english(text) else (_tr_google,)):
        try:
            out = fn(text)
        except Exception as e:
            log("الترجمة (%s): %s" % (fn.__name__, e))
            continue
        state["tr_chars"] += len(text)
        if not out or "MYMEMORY" in out.upper():
            continue
        out = out.strip()
        arabic = sum(1 for c in out if "\u0600" <= c <= "\u06FF")
        if arabic < 3 or out.lower() == text.lower() or len(out) > 4 * len(text) + 20:
            continue
        if _digits(text) != _digits(out):      # أرقام مختلفة = ترجمة مش آمنة، نسيبها إنجليزي
            continue
        result = out
        break
    if result:
        cache[text] = result
    else:
        _tr_fail[text] = time.time()
        log("الترجمة فشلت (هتتعاد بعد %d دقيقة): %s" % (TR_FAIL_TTL // 60, text[:70]))
        if len(_tr_fail) > 500:
            for k in list(_tr_fail)[:200]:
                del _tr_fail[k]
    if len(cache) > 300:
        for k in list(cache)[:100]:
            del cache[k]
    return result


# ----------------------- أخبار وإشاعات (RSS) -----------------------
# المصادر: سكاي سبورتس (مركز الانتقالات + أخبار الدوري) وBBC. العناوين بالإنجليزي زي ما هي من المصدر
# (البوت مبيترجمش عشان مايألفش). كل خبر عليه اسم المصدر والرابط، والإشاعة متعلّمة إنها إشاعة.

FEEDS = [
    ("Sky Sports · الانتقالات", "https://www.skysports.com/rss/12691", True),
    ("Sky Sports · الدوري", "https://www.skysports.com/rss/12040", False),
    ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/premier-league/rss.xml", False),
]
PL_WORDS = ["arsenal", "aston villa", "bournemouth", "brentford", "brighton", "chelsea", "coventry",
            "crystal palace", "everton", "fulham", "hull", "ipswich", "leeds", "liverpool", "man city",
            "manchester city", "man utd", "manchester united", "newcastle", "nottingham forest", "forest",
            "spurs", "tottenham", "sunderland", "premier league", "pl ",
            "ليفربول", "أرسنال", "ارسنال", "مانشستر", "تشيلسي", "توتنهام", "نيوكاسل", "برايتون", "أستون فيلا", "استون فيلا",
            "إيفرتون", "ايفرتون", "برينتفورد", "فولهام", "كريستال بالاس", "وست هام", "ليدز", "سندرلاند", "بورنموث",
            "نوتنجهام", "الدوري الإنجليزي", "الدوري الانجليزي", "البريميرليج", "صلاح", "مرموش", "هالاند",
            "west ham", "wolves", "wolverhampton", "burnley", "leicester", "southampton", "luton"]
FOOTBALL_AR = ["كرة القدم", "الدوري", "كأس", "مباراة", "هدف", "لاعب", "مدرب", "الأهلي", "الزمالك", "ريال مدريد",
               "برشلونة", "دوري أبطال", "المنتخب", "كرة", "انتقال", "صفقة", "إصابة", "فيفا", "اليويفا", "الكاف"]
RUMOUR_WORDS = ["target", "linked", "interest", " bid", "approach", "talks", "in running", "eyes ", "eye ",
                "considering", "set to", "move for", "swoop", "race for", "rumour", "reportedly", "claim", "monitor"]
DONE_WORDS = ["done deal", "complete ", "completes", "completed", "signs ", "signed", "joins ", "confirmed", "agrees",
              "official", "sacked", "appointed", "extends", "new contract"]


def _classify(title, from_transfer_feed):
    t = title.lower()
    if any(w in t for w in DONE_WORDS):
        return "done"
    if t.startswith("papers"):
        return "rumour"
    if "latest:" in t:
        return "team"
    if any(w in t for w in RUMOUR_WORDS):
        return "rumour"
    return "news"


TOP5_WORDS = [
    "la liga", "laliga", "serie a", "bundesliga", "ligue 1", "real madrid", "barcelona", "barca", "atletico madrid",
    "atlético madrid", "sevilla", "real sociedad", "villarreal", "athletic club", "athletic bilbao", "real betis", "valencia",
    "girona", "celta vigo", "osasuna", "getafe", "rayo vallecano", "mallorca", "alaves", "alavés", "espanyol", "levante",
    "elche", "real oviedo", "juventus", "inter milan", "internazionale", "ac milan", "napoli", "roma", "lazio", "atalanta",
    "fiorentina", "bologna", "torino", "udinese", "genoa", "cagliari", "como", "parma", "lecce", "sassuolo", "cremonese",
    "hellas verona", "pisa", "bayern", "borussia dortmund", "dortmund", "leverkusen", "rb leipzig", "leipzig",
    "eintracht", "stuttgart", "wolfsburg", "freiburg", "gladbach", "monchengladbach", "mönchengladbach", "hoffenheim",
    "werder bremen", "union berlin", "mainz", "augsburg", "heidenheim", "st pauli", "st. pauli", "koln", "köln",
    "hamburg", "paris saint-germain", "paris saint germain", "psg", "marseille", "monaco", "lyon", "lille", "nice",
    "lens", "rennes", "strasbourg", "nantes", "toulouse", "brest", "reims", "auxerre", "angers", "le havre", "lorient",
    "metz", "paris fc"]


def _top5_transfer(title, desc=""):
    """انتقالات من أي دوري من الخمسة الكبار (إسباني، إيطالي، ألماني، فرنسي) بتتنشر حتى لو مش دوري إنجليزي."""
    t = (title + " " + desc).lower()
    if any(w in t for w in ("women", "wsl", "u21", "u18", "u23", "للسيدات")):
        return False
    if not is_transfer(title):
        return False
    tt = " " + re.sub(r"[^a-zàâçéèêëîïôûùüÿñæœáíóúãõöäß .'-]", " ", t) + " "
    return any((" " + w + " ") in tt or (" " + w + "'") in tt or (" " + w + "s ") in tt for w in TOP5_WORDS)


def _is_pl(title, desc=""):
    t = (title + " " + desc).lower()
    if any(w in t for w in ("women", "wsl", "u21", "u18", "u23", "للسيدات")):
        return False
    if any(w in t for w in PL_WORDS):
        return True
    try:
        return _player_hit(title) is not None      # اسم لاعيب FPL واضح في العنوان حتى من غير اسم النادي
    except Exception:
        return False


def fetch_feed(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    root = ET.fromstring(raw)
    out = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        link = (it.findtext("link") or "").strip()
        guid = (it.findtext("guid") or link).strip()
        author = (it.findtext("{http://purl.org/dc/elements/1.1/}creator") or it.findtext("author") or "").strip()
        pub = None
        try:
            from email.utils import parsedate_to_datetime
            pub = parsedate_to_datetime(it.findtext("pubDate")).timestamp()
        except Exception:
            pass
        src = (it.findtext("source") or "").strip()
        if src and title.endswith(" - " + src):      # أخبار جوجل: العنوان بيخلص باسم الصحيفة
            title = title[: -len(" - " + src)].strip()
        if title and link:
            out.append({"title": title, "link": link, "guid": guid, "pub": pub, "author": author, "src": src,
                        "desc": (it.findtext("description") or "")[:300] if not src else ""})
    return out


def feed_text(item, source, kind):
    tag = {"rumour": "🔁 انتقالات · 🗞️ إشاعة / تقارير (مش مؤكدة)", "done": "🔁 انتقالات · ✅ خبر (بحسب المصدر)",
           "team": "🧢 أخبار نادي", "news": "📰 خبر"}[kind]
    ar = translate_ar(item["title"])
    if ar:
        return "%s\n%s\n🌐 ترجمة آلية، وممكن تغلط في الأسماء\n🇬🇧 الأصل: %s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (
            tag, ar, item["title"], item["link"], source)
    return "%s\n%s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (tag, item["title"], item["link"], source)


def _item_key(it):
    return hashlib.sha1(it["title"].lower().encode("utf-8")).hexdigest()[:16]


def poll_feeds(force=False):
    now = time.time()
    if not force and now - state.get("feed_last", 0) < FEED_MINUTES * 60:
        return
    state["feed_last"] = now
    seen = state.setdefault("feed_seen", {})
    queue = state.setdefault("feed_queue", [])
    first = not state.get("feed_seeded")
    for name, url, transfer in FEEDS:
        try:
            items = fetch_feed(url)
        except Exception as e:
            log("مشكلة في مصدر الأخبار %s: %s" % (name, e))
            continue
        for it in items:
            k = _item_key(it)
            if it["guid"] in seen or k in seen:
                continue
            seen[it["guid"]] = now
            seen[k] = now
            if first:
                continue
            if it["pub"] and now - it["pub"] > FEED_MAX_AGE_H * 3600:
                continue
            if not (_is_pl(it["title"], it["desc"]) or _top5_transfer(it["title"], it["desc"])):
                continue
            if "/watch/video" in it["link"]:
                continue
            kind = _classify(it["title"], transfer)
            if is_manager_story(it["title"]):
                kind = "coach"
            queue.append({"title": it["title"], "link": it["link"], "source": name, "author": it.get("author", ""),
                          "kind": kind, "pub": it["pub"] or now})
    state["feed_seeded"] = True
    for k in [k for k, v in seen.items() if now - v > 14 * 86400]:
        del seen[k]
    queue.sort(key=lambda q: q["pub"])
    del queue[:-60]       # الطابور الأحدث بس
    save_state()



# ----------------------- صور اللاعيبة (صور FPL الرسمية بس) + ملخص كل كام ساعة -----------------------
import unicodedata
PHOTO_URL = "https://resources.premierleague.com/premierleague25/photos/players/110x140/%s.png"
DIGEST_HOURS = 3          # ملخص آخر الأخبار كل كام ساعة
QUIET_MIN = 90            # لو الجروب ساكت أكتر من كده (في ساعات النهار) ينزل ملخص بدري


def _norm(t):
    t = unicodedata.normalize("NFKD", t)
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


STOP_SHORT = {"king", "hill", "gray", "wood", "cook", "long", "best", "bell", "dean", "pope", "rose", "reed", "rice",
              "bird", "lamb", "dunk", "cash", "fish", "ward", "hall", "gold", "mark", "paul", "john", "vale", "moss",
              "sims", "cole", "hunt", "ness", "star", "kane", "young", "green", "white", "brown", "price", "grant",
              "moore", "stone", "sharp", "small", "mount", "walker", "james", "jones", "evans", "smith", "wilson"}
TEAM_ALIASES = {"man city": ["manchester city", "city"], "man utd": ["manchester united", "man united", "united"],
                "spurs": ["tottenham"], "nott'm forest": ["nottingham forest", "forest"], "wolves": ["wolverhampton"],
                "newcastle": ["newcastle united"], "leeds": ["leeds united"], "brighton": ["albion"],
                "west ham": ["hammers"], "hull city": ["hull"], "ipswich town": ["ipswich"], "coventry city": ["coventry"]}


def _team_words(bs, tid):
    t = next((x for x in bs["teams"] if x["id"] == tid), None)
    if not t:
        return []
    n = _norm(t["name"])
    return [n] + TEAM_ALIASES.get(n, [])


def match_player(title):
    """بيرجع (اسم اللاعيب, كود الصورة) لو لقى لاعيب FPL واحد بس بثقة:
    الاسم الكامل، أو اسم العيلة (لازم كابيتال ومش مشترك) + اسم ناديه أو اسمه الأول في العنوان. غير كده None."""
    bs = fpl_cache.get("bs")
    if not bs:
        return None
    nt = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ']", " ", _norm(title))) + " "
    orig = re.findall(r"[A-Za-zÀ-ÿ\-']+", title)
    full, sur = {}, {}
    for el in bs["elements"]:
        fnm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ]", " ", _norm(el["first_name"] + " " + el["second_name"]))).strip()
        sn = re.sub(r"[^a-z0-9\- ]", "", _norm(el["second_name"])).strip()
        wn = re.sub(r"[^a-z0-9\- ]", "", _norm(el["web_name"])).strip()
        full.setdefault(fnm, []).append(el)
        for key in {sn, wn}:
            if len(key) >= 4 and " " not in key and not (len(key) <= 4 and key in STOP_SHORT) and key not in STOP_SHORT:
                sur.setdefault(key, []).append(el)
    found = {}
    for fnm, els in full.items():
        if len(els) == 1 and " " in fnm and (" " + fnm + " ") in nt:
            found[els[0]["id"]] = els[0]
    for key, els in sur.items():
        if len(els) != 1 or (" " + key + " ") not in nt:
            continue
        el = els[0]
        if el["id"] in found:
            continue
        raw = [w for w in orig if _norm(w) == key]
        if not (raw and any(w[:1].isupper() for w in raw)):
            continue
        first = _norm(el["first_name"]).split(" ")[0] if el["first_name"] else ""
        ok = any((" " + w + " ") in nt for w in _team_words(bs, el["team"])) or (first and (" " + first + " ") in nt)
        if ok:
            found[el["id"]] = el
    if len(found) != 1:
        return None
    el = next(iter(found.values()))
    return (el["web_name"], str(el["code"]))


def send_photo(photo_code, caption, chat=None):
    target = chat if chat is not None else bound_chat()
    if not target:
        return None
    res = tg_call("sendPhoto", {"chat_id": target, "photo": PHOTO_URL % photo_code, "caption": caption[:1000]})
    if res and res.get("ok"):
        log("🖼️ " + caption.split("\n")[0][:80])
        state["last_post"] = time.time()
    time.sleep(1.1)
    return res


def send_item(text, title, transfer):
    """الانتقالات: صورة اللاعيب من FPL مع الكابشن لو اتعرف بثقة، وإلا نص عادي."""
    if transfer:
        try:
            m = match_player(title)
        except Exception as e:
            log("مطابقة اللاعيب: %s" % e)
            m = None
        if m:
            res = send_photo(m[1], text)
            if res and res.get("ok"):
                return res
            log("الصورة فشلت، هبعت نص")
    return send(text)


def note_recent(title, link, source, transfer):
    r = state.setdefault("recent_all", [])
    r.append({"title": title, "link": link, "source": source, "t": time.time(), "tr": bool(transfer)})
    del r[:-60]


def poll_recap():
    """ملخص كل DIGEST_HOURS ساعات (أو أبكر لو الجروب ساكت) من آخر الأخبار اللي نزلت، من غير تكرار."""
    now = datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    if not (9.0 <= h < 23.5):
        return
    t = time.time()
    last = state.get("recap_last", 0)
    quiet = t - state.get("last_post", 0) > QUIET_MIN * 60 and t - last > 45 * 60
    if not (t - last >= DIGEST_HOURS * 3600 or quiet):
        return
    if not state.get("recap_started"):
        state["recap_started"] = True
        state["recap_last"] = t
        return
    items = [r for r in state.get("recent_all", []) if r["t"] > last]
    if len(items) < 3:
        if quiet:
            state["recap_last"] = t       # مفيش حاجة جديدة، متكررش
        return
    items = items[-10:]
    lines = ["📋 ملخص آخر الأخبار (بعد آخر ملخص)"]
    for r in items:
        ar = ar_or_none(r["title"])
        if ar:
            lines.append("%s %s" % ("🔁" if r["tr"] else "🕵️", ar[:150]))
    if len(lines) < 4:
        state["recap_last"] = t       # مفيش ترجمة كفاية، متنزلش ملخص إنجليزي
        return
    lines.append("📡 مصادر خارجية (ثانوي، مش FPL). تفاصيل كل خبر في البوست اللي نزل بوقته.")
    send("\n".join(lines))
    state["recap_last"] = t
    save_state()


KEEPALIVE_MIN = 4        # لو الجروب ساكت أكتر من كده بينزل حاجة جديدة (من 9 الصبح لـ 2 بعد نص الليل بتوقيت القاهرة)


def fpl_fact(bs):
    """معلومة FPL رسمية بتتغير كل يوم، بتتدور واحدة واحدة. مفيش تكرار في نفس اليوم."""
    today = cairo_day()
    seen = state.setdefault("fact_seen", {})
    for k in [k for k in seen if not k.startswith(today)]:
        del seen[k]
    els = [e for e in bs["elements"] if e.get("status") != "u"]

    def top(key, n=5, cast=float):
        def v(e):
            try:
                return cast(e.get(key) or 0)
            except (TypeError, ValueError):
                return 0
        return sorted(els, key=lambda e: -v(e))[:n]
    facts = []
    facts.append(("form", "🔥 أحسن 5 فورمة دلوقتي (FPL)", [("%s (%s): %s" % (e["web_name"], _tn(bs, e["team"]), e["form"])) for e in top("form")]))
    facts.append(("ep", "🎯 أعلى 5 نقط متوقعة للجولة الجاية (FPL)", [("%s (%s): %s" % (e["web_name"], _tn(bs, e["team"]), e["ep_next"])) for e in top("ep_next")]))
    facts.append(("tin", "➕ الأكتر انتقالًا للفرق الجولة دي (FPL)", [("%s (%s): %s انتقال" % (e["web_name"], _tn(bs, e["team"]), format(e["transfers_in_event"], ","))) for e in top("transfers_in_event", cast=int)]))
    facts.append(("tout", "➖ الأكتر خروجًا من الفرق الجولة دي (FPL)", [("%s (%s): %s" % (e["web_name"], _tn(bs, e["team"]), format(e["transfers_out_event"], ","))) for e in top("transfers_out_event", cast=int)]))
    facts.append(("own", "👥 الأكتر تملّكًا (FPL)", [("%s (%s): %s%%" % (e["web_name"], _tn(bs, e["team"]), e["selected_by_percent"])) for e in top("selected_by_percent")]))
    facts.append(("val", "💎 أحسن قيمة مقابل السعر (FPL)", [("%s (%s): %.1fم · %s نقطة" % (e["web_name"], _tn(bs, e["team"]), e["now_cost"] / 10, e["total_points"])) for e in top("value_season")]))
    facts.append(("pts", "🏅 أعلى نقط في الموسم (FPL)", [("%s (%s): %s" % (e["web_name"], _tn(bs, e["team"]), e["total_points"])) for e in top("total_points", cast=int)]))
    for key, head, rows in facts:
        if (today + key) in seen or not rows:
            continue
        seen[today + key] = 1
        return head + "\n" + "\n".join("• " + r for r in rows)
    return None


# ----------------------- مواجهات الماتشات الجاية: لاعيبة ضد الخصم + تاريخ الفريقين -----------------------
# كل بوست جديد (مفيش تكرار). المصادر: FPL الرسمي (لاعيبة، ماتشات الموسم، ملف اللاعيب)،
# وتاريخ المواجهات من football-data.co.uk (نتايج الدوري الإنجليزي آخر 10 مواسم، ملفات CSV مجانية).
MATCHUP_POSTS = True
MATCHUP_EVERY_MIN = 4       # فاصل بوستات المواجهات لما مفيش أخبار (بالدقايق)
MATCHUP_DAYS = 10            # بيجهز ماتشات الأيام الجاية بس
PLAYERS_PER_TEAM = 2
H2H_SEASONS = ["2627", "2526", "2425", "2324", "2223", "2122", "2021", "1920", "1819", "1718"]
FD_NAME = {"Man Utd": "Man United", "Spurs": "Tottenham", "Hull City": "Hull", "Ipswich Town": "Ipswich",
           "Coventry City": "Coventry"}
POS_AR = {1: "حارس", 2: "مدافع", 3: "وسط", 4: "مهاجم"}
_fd_cache = {"rows": None, "at": 0}


def _fx_all():
    c = fpl_cache.get("fx_all")
    if c and time.time() - c[0] < 3 * 3600:
        return c[1]
    d = http_get_json(FPL + "fixtures/") or []
    fpl_cache["fx_all"] = (time.time(), d)
    return d


def _team_record(fx, tid):
    done = [f for f in fx if f.get("team_h_score") is not None and f.get("team_a_score") is not None
            and (f.get("finished") or f.get("finished_provisional")) and tid in (f["team_h"], f["team_a"])]
    done.sort(key=lambda f: f.get("kickoff_time") or "")
    res = []
    for f in done:
        home = f["team_h"] == tid
        gf, ga = (f["team_h_score"], f["team_a_score"]) if home else (f["team_a_score"], f["team_h_score"])
        res.append({"gf": gf, "ga": ga, "opp": f["team_a"] if home else f["team_h"], "home": home})
    return res


def _fmt_rec(bs, rec, n=5):
    out = []
    for r in rec[-n:]:
        icon = "✅" if r["gf"] > r["ga"] else ("🟰" if r["gf"] == r["ga"] else "❌")
        out.append("%s %d-%d %s" % (icon, r["gf"], r["ga"], _tn(bs, r["opp"])))
    return out


def _when(f):
    try:
        k = datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00")).astimezone(CAIRO)
        days = ["الإثنين", "التلات", "الأربع", "الخميس", "الجمعة", "السبت", "الحد"]
        return "%s %s %s" % (days[k.weekday()], k.strftime("%d/%m"), k.strftime("%H:%M"))
    except Exception:
        return ""


def _real_table(bs, fx):
    """ترتيب الدوري محسوب من نتايج ماتشات FPL الرسمية (حقل points في bootstrap مش بيتحدث). {team: (مركز, نقط)}"""
    rows = []
    for t in bs["teams"]:
        rec = _team_record(fx, t["id"])
        pts = sum(3 if r["gf"] > r["ga"] else (1 if r["gf"] == r["ga"] else 0) for r in rec)
        rows.append((pts, sum(r["gf"] - r["ga"] for r in rec), sum(r["gf"] for r in rec), t["id"]))
    rows.sort(reverse=True)
    return {tid: (i + 1, pts) for i, (pts, _, _, tid) in enumerate(rows)}


def post_form(bs, f, fx):
    cd = {}
    lines = ["📊 قبل %s ضد %s · %s" % (_tn(bs, f["team_h"]), _tn(bs, f["team_a"]), _when(f)), "(بيانات FPL الرسمي، الموسم ده)"]
    for tid in (f["team_h"], f["team_a"]):
        rec = _team_record(fx, tid)
        t = next((x for x in bs["teams"] if x["id"] == tid), {})
        if not rec:
            continue
        gf = sum(r["gf"] for r in rec) / len(rec)
        ga = sum(r["ga"] for r in rec) / len(rec)
        cs = sum(1 for r in rec if r["ga"] == 0)
        lines.append("")
        lines.append("%s · المركز %s · %s نقطة · %d ماتش" % (_tn(bs, tid), _real_table(bs, fx)[tid][0], _real_table(bs, fx)[tid][1], len(rec)))
        lines.append("⚽ %.1f هدف/ماتش · 🛡️ بيدخل %.1f · كلين شيت %d" % (gf, ga, cs))
        lines.append("آخر 5: " + " | ".join(_fmt_rec(bs, rec)))
        _tab = _real_table(bs, fx)
        cd[tid] = dict(pos=_tab.get(tid, (t.get("position", "؟"), 0))[0], pts=_tab.get(tid, (0, t.get("points", "؟")))[1], gf=gf, ga=ga, cs=cs, n=len(rec),
                       last=[(r["gf"], r["ga"], _tn(bs, r["opp"])) for r in rec[-5:]])
    if f["team_h"] in cd and f["team_a"] in cd:
        h_, a_ = f["team_h"], f["team_a"]
        _card["fn"] = lambda: card_form(_tn(bs, h_), _tn(bs, a_), _when(f), cd[h_], cd[a_])
    return "\n".join(lines) if len(lines) > 3 else None


def _fd_rows():
    if _fd_cache["rows"] is not None and time.time() - _fd_cache["at"] < 24 * 3600:
        return _fd_cache["rows"]
    import csv
    import io
    rows = []
    for sn in H2H_SEASONS:
        try:
            req = urllib.request.Request("https://football-data.co.uk/mmz4281/%s/E0.csv" % sn, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                raw = r.read()
            if raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig", "replace"))):
                if row.get("FTHG") not in (None, "") and row.get("HomeTeam"):
                    row["_season"] = sn
                    rows.append(row)
        except Exception as e:
            log("تاريخ المواجهات (%s): %s" % (sn, e))
    if rows:
        _fd_cache["rows"], _fd_cache["at"] = rows, time.time()
    return rows or None


def _fd_date(d):
    try:
        p = d.split("/")
        y = int(p[2])
        y = y + 2000 if y < 100 else y
        return datetime(y, int(p[1]), int(p[0]))
    except Exception:
        return datetime(1900, 1, 1)


def post_h2h(bs, f, fx):
    ha = next((x["name"] for x in bs["teams"] if x["id"] == f["team_h"]), "")
    aa = next((x["name"] for x in bs["teams"] if x["id"] == f["team_a"]), "")
    hn, an = FD_NAME.get(ha, ha), FD_NAME.get(aa, aa)
    rows = _fd_rows()
    if rows is None:
        return None
    ms = [r for r in rows if {r["HomeTeam"], r["AwayTeam"]} == {hn, an}]
    ms.sort(key=lambda r: _fd_date(r["Date"]), reverse=True)
    title = "📜 تاريخ %s ضد %s في الدوري الإنجليزي · %s" % (_tn(bs, f["team_h"]), _tn(bs, f["team_a"]), _when(f))
    if not ms:
        return title + "\nمفيش مقابلات بينهم في الدوري الإنجليزي في آخر 10 مواسم (من 2017/18)."
    hw = aw = dr = hg = ag = 0
    for r in ms:
        gh, ga_ = int(r["FTHG"]), int(r["FTAG"])
        if r["HomeTeam"] == hn:
            hg, ag = hg + gh, ag + ga_
        else:
            hg, ag = hg + ga_, ag + gh
        w = "H" if gh > ga_ else ("A" if ga_ > gh else "D")
        if w == "D":
            dr += 1
        elif (w == "H") == (r["HomeTeam"] == hn):
            hw += 1
        else:
            aw += 1
    lines = [title, "آخر %d مواجهة (من 2017/18): %s فاز %d · تعادل %d · %s فاز %d · الأهداف %d-%d" % (
        len(ms), _tn(bs, f["team_h"]), hw, dr, _tn(bs, f["team_a"]), aw, hg, ag), "", "آخر المواجهات:"]
    for r in ms[:5]:
        d = _fd_date(r["Date"])
        lines.append("• %s: %s %s-%s %s" % (d.strftime("%d/%m/%Y"), _tn_by_fd(bs, r["HomeTeam"]),
                                          r["FTHG"], r["FTAG"], _tn_by_fd(bs, r["AwayTeam"])))
    last5 = [(_fd_date(r["Date"]).strftime("%Y-%m-%d"), _tn_by_fd(bs, r["HomeTeam"]), int(r["FTHG"]),
              _tn_by_fd(bs, r["AwayTeam"]), int(r["FTAG"])) for r in ms[:5]]
    _card["fn"] = lambda: card_h2h(_tn(bs, f["team_h"]), _tn(bs, f["team_a"]), _when(f), hw, dr, aw, hg, ag, last5, len(ms))
    lines.append("📡 المصدر: football-data.co.uk (نتايج الدوري الإنجليزي بس، من غير الكاس)")
    return "\n".join(lines)


def _tn_by_fd(bs, fdname):
    for t in bs["teams"]:
        if FD_NAME.get(t["name"], t["name"]) == fdname:
            return _tn(bs, t["id"])
    return fdname


def post_player(bs, f, fx, side, idx):
    tid = f["team_h"] if side == "h" else f["team_a"]
    opp = f["team_a"] if side == "h" else f["team_h"]
    cands = []
    for el in bs["elements"]:
        if el["team"] != tid or el.get("status") != "a":
            continue
        ch = el.get("chance_of_playing_next_round")
        if ch is not None and ch < 75:
            continue
        try:
            cands.append((float(el.get("ep_next") or 0), el))
        except ValueError:
            pass
    cands.sort(key=lambda x: -x[0])
    if idx >= len(cands):
        return None
    ep, el = cands[idx]
    try:
        form_ = float(el.get("form") or 0)
    except ValueError:
        form_ = 0.0
    if not (ep >= 4.0 or form_ >= 5.0 or el.get("total_points", 0) >= 60):
        return None       # مش من الأبرز، مفيش بوست
    pos = el["element_type"]
    orec = _team_record(fx, opp)
    notes = []
    lines = ["🎯 %s (%s · %s) ضد %s %s · %s" % (el["web_name"], _tn(bs, tid), POS_AR.get(pos, ""), _tn(bs, opp),
                                              "(في ملعبه)" if side == "h" else "(بره ملعبه)", _when(f))]
    lines.append("💰 %.1fم · 📈 فورمة %s · 🎯 متوقع %s نقطة · 🏅 %s نقطة في الموسم" % (
        el["now_cost"] / 10, el.get("form"), el.get("ep_next"), el.get("total_points")))
    if pos in (3, 4):
        lines.append("⚽ %s هدف · 🎁 %s أسيست · xG %s" % (el.get("goals_scored"), el.get("assists"), el.get("expected_goals")))
    else:
        lines.append("🧱 %s كلين شيت · دخل عليه %s هدف" % (el.get("clean_sheets"), el.get("goals_conceded")))
    if orec:
        if pos in (3, 4):
            ga = sum(r["ga"] for r in orec) / len(orec)
            lines.append("🛡️ %s بيدخل عليه %.1f هدف في الماتش (%d ماتش)" % (_tn(bs, opp), ga, len(orec)))
            notes.append("%s بيدخل عليه %.1f هدف في الماتش" % (_tn(bs, opp), ga))
        else:
            gf = sum(r["gf"] for r in orec) / len(orec)
            lines.append("⚔️ %s بيسجل %.1f هدف في الماتش (%d ماتش)" % (_tn(bs, opp), gf, len(orec)))
            notes.append("%s بيسجل %.1f هدف في الماتش" % (_tn(bs, opp), gf))
    try:
        sm = http_get_json(FPL + "element-summary/%d/" % el["id"])
        vs = [h for h in sm.get("history", []) if h.get("opponent_team") == opp]
        if vs:
            for h in vs:
                notes.append("قدامه الموسم ده: %s-%s · %d نقطة · %d هدف" % (h["team_h_score"], h["team_a_score"], h["total_points"], h["goals_scored"]))
                lines.append("📜 قدامه الموسم ده: %s-%s (%s) · %d نقطة · %d هدف · %d أسيست" % (
                    h["team_h_score"], h["team_a_score"], "في ملعبه" if h["was_home"] else "بره", h["total_points"],
                    h["goals_scored"], h["assists"]))
        else:
            lines.append("📜 لسه ماقابلش %s الموسم ده." % _tn(bs, opp))
            notes.append("لسه ماقابلش %s الموسم ده" % _tn(bs, opp))
    except Exception as e:
        log("ملف اللاعيب: %s" % e)
    hh = _h2h_line(el, opp, bs)
    if hh:
        lines.append(hh)
        notes.insert(0, hh[2:])
    flr = _flank_line(el, opp, bs)
    if flr:
        lines.append(flr[0])
        notes.insert(0, flr[1])
    src = "📡 المصدر: FPL الرسمي"
    if hh:
        src += " + أرشيف FPL (آخر موسمين كاملين)"
    if flr:
        src += " + أماكن تسديدات Sofascore (حتى الجولة %d)" % FLANK_ROUND
    lines.append(src)
    if pos in (3, 4):
        tiles = [("نقط الموسم", el.get("total_points")), ("فورمة آخر 5", el.get("form")), ("متوقع الجولة الجاية", el.get("ep_next")),
                 ("أهداف الموسم", el.get("goals_scored")), ("أسيست الموسم", el.get("assists")), ("أهداف متوقعة", el.get("expected_goals"))]
    else:
        tiles = [("نقط الموسم", el.get("total_points")), ("فورمة آخر 5", el.get("form")), ("متوقع الجولة الجاية", el.get("ep_next")),
                 ("كلين شيت الموسم", el.get("clean_sheets")), ("دخل عليه الموسم", el.get("goals_conceded")), ("بونص الموسم", el.get("bonus"))]
    pd_ = dict(name=el["web_name"], team=_tn(bs, tid), pos=POS_AR.get(pos, ""), price=el["now_cost"] / 10, code=el["code"])
    _card["fn"] = lambda: card_player(pd_, _tn(bs, opp), "في ملعبه" if side == "h" else "بره ملعبه", _when(f), tiles, notes,
                                      ("FPL الرسمي + Sofascore (حتى جولة %d)" % FLANK_ROUND) if flr else "FPL الرسمي")
    return "\n".join(lines)


def post_avail(bs, f):
    """مين مصاب أو مشكوك فيه في الفريقين قبل الماتش، من أخبار FPL الرسمية (حقل news). نص بس."""
    lines = []
    for tid in (f["team_h"], f["team_a"]):
        rows = [e for e in bs["elements"] if e["team"] == tid and e.get("status") in ("i", "d", "s", "u", "n")
                and (e.get("news") or "").strip() and (_pf(e.get("selected_by_percent")) or 0) >= 1.0]
        rows.sort(key=lambda e: -(_pf(e.get("selected_by_percent")) or 0))
        if rows:
            lines.append("")
            lines.append("%s:" % _tn(bs, tid))
            for e in rows[:5]:
                ch = e.get("chance_of_playing_next_round")
                lines.append("• %s (%s%% تملّك): %s%s" % (e["web_name"], e.get("selected_by_percent"), e["news"],
                                                         (" · احتمال اللعب %s%%" % ch) if ch is not None else ""))
    if not lines:
        return None
    return "\n".join(["🩺 الغيابات والشكوك قبل %s ضد %s · %s" % (_tn(bs, f["team_h"]), _tn(bs, f["team_a"]), _when(f)),
                      "(أخبار FPL الرسمية)"] + lines + ["📡 المصدر: FPL الرسمي (نص الأخبار من FPL بالإنجليزي)"])


def next_matchup_post():
    bs = fpl_bootstrap()
    if not bs:
        return None
    _c = fpl_cache.get("fut")
    if _c and time.time() - _c[0] < 1800:
        fut = _c[1]
    else:
        fut = http_get_json(FPL + "fixtures/?future=1") or []
        fpl_cache["fut"] = (time.time(), fut)
    now = datetime.now(timezone.utc)
    cand = []
    for f in fut:
        if not f.get("kickoff_time") or f.get("finished"):
            continue
        k = datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00"))
        if now < k <= now + timedelta(days=MATCHUP_DAYS):
            cand.append((k, f))
    cand.sort(key=lambda x: x[0])
    if not cand:
        return None
    fx = _fx_all()
    seen = state.setdefault("mu_seen", {})
    ids = {str(f["id"]) for _, f in cand}
    for k in [k for k in seen if k.split("|")[0] not in ids]:
        del seen[k]
    kinds = ["form", "h2h", "avail"]
    for i in range(PLAYERS_PER_TEAM):
        kinds += ["h%d" % i, "a%d" % i]
    for kd in kinds:
        for _, f in cand:
            key = "%d|%s" % (f["id"], kd)
            if key in seen:
                continue
            seen[key] = 1
            _card["fn"] = None
            try:
                if kd == "form":
                    txt = post_form(bs, f, fx)
                elif kd == "h2h":
                    txt = post_h2h(bs, f, fx)
                elif kd == "avail":
                    txt = post_avail(bs, f)
                else:
                    txt = post_player(bs, f, fx, kd[0], int(kd[1:]))
            except Exception as e:
                log("بوست مواجهة (%s): %s" % (key, e))
                txt = None
            if txt:
                return txt
    return None


# ======= كروت =======

# ======================= كروت التصميم (صور بيتعمل جواها المعلومات) =======================
# بتحتاج مكتبة Pillow. لو مش موجودة البوت بينزلها وقت التشغيل (pip install --target) من غير ما تغير حاجة في Render،
# وبينزل خط عربي (Tajawal) من GitHub مرة واحدة. لو أي حاجة فشلت، البوت بينزل البوست نص عادي.
CARDS = True
CARD_LIB = "/tmp/koora_lib"
CARD_FONTS = "/tmp/koora_fonts"
FONT_URLS = {"b": "https://raw.githubusercontent.com/google/fonts/main/ofl/tajawal/Tajawal-Bold.ttf",
             "r": "https://raw.githubusercontent.com/google/fonts/main/ofl/tajawal/Tajawal-Regular.ttf"}
_cards = {"ready": False, "tried": False, "err": "", "photos": {}, "fonts": {}}
LAST_CARD = {"v": None}


def ensure_cards():
    """يرجع True لو Pillow والخط جاهزين. بيحاول مرة واحدة بس."""
    if _cards["ready"]:
        return True
    if _cards["tried"] or not CARDS:
        return False
    _cards["tried"] = True
    try:
        try:
            import PIL  # noqa
        except ImportError:
            import subprocess
            log("بنزل Pillow للكروت...")
            subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--target", CARD_LIB, "pillow"],
                           check=True, timeout=240)
            sys.path.insert(0, CARD_LIB)
        from PIL import Image, ImageDraw, ImageFont, features  # noqa
        os.makedirs(CARD_FONTS, exist_ok=True)
        for k, u in FONT_URLS.items():
            p = os.path.join(CARD_FONTS, "t_%s.ttf" % k)
            if not os.path.exists(p) or os.path.getsize(p) < 10000:
                req = urllib.request.Request(u, headers=UA)
                with urllib.request.urlopen(req, timeout=30) as r:
                    open(p, "wb").write(r.read())
            _cards["fonts"][k] = p
        _cards["raqm"] = features.check("raqm")
        _cards["ready"] = True
        log("الكروت جاهزة (raqm=%s)" % _cards["raqm"])
    except Exception as e:
        _cards["err"] = str(e)
        log("الكروت مش شغالة (هنزل نص): %s" % e)
    return _cards["ready"]


def start_cards_thread():
    import threading
    threading.Thread(target=ensure_cards, daemon=True).start()


C_BG1, C_BG2 = (30, 0, 52), (70, 8, 100)
C_GREEN, C_PINK, C_WHITE, C_MUTE = (0, 255, 133), (255, 40, 130), (255, 255, 255), (205, 190, 230)
C_PANEL, C_GOLD = (255, 255, 255, 28), (255, 205, 60)
_AR = re.compile(r"[\u0600-\u06FF]")


def _font(kind, size):
    from PIL import ImageFont
    key = (kind, size)
    if key not in _cards["fonts"]:
        try:
            lay = ImageFont.Layout.RAQM if _cards.get("raqm") else ImageFont.Layout.BASIC
            _cards["fonts"][key] = ImageFont.truetype(_cards["fonts"][kind], size, layout_engine=lay)
        except Exception:
            _cards["fonts"][key] = ImageFont.truetype(_cards["fonts"][kind], size)
    return _cards["fonts"][key]


def _t(d, xy, s, kind="b", size=40, fill=C_WHITE, anchor="la"):
    """نص (عربي أو إنجليزي). anchor: l/m/r + a/m/s. بيستخدم raqm لو متاح عشان العربي يتشكّل صح."""
    s = str(s)
    f = _font(kind, size)
    kw = {}
    if _AR.search(s) and _cards.get("raqm"):
        kw["direction"] = "rtl"
    d.text(xy, s, font=f, fill=fill, anchor=anchor, **kw)


def _w(s, kind, size):
    s = str(s)
    f = _font(kind, size)
    kw = {"direction": "rtl"} if (_AR.search(s) and _cards.get("raqm")) else {}
    return f.getlength(s, **kw)


def _fit(s, kind, size, maxw, minsize=22):
    while size > minsize and _w(s, kind, size) > maxw:
        size -= 2
    return size


def _wrap(s, kind, size, maxw, maxlines=3):
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if _w(t, kind, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        lines[-1] = lines[-1].rstrip() + "…"
    return lines


def _canvas(w=1080, h=1080):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, h), C_BG1)
    px = img.load()
    for y in range(h):
        k = y / (h - 1)
        c = tuple(int(C_BG1[i] + (C_BG2[i] - C_BG1[i]) * k) for i in range(3))
        for x in range(w):
            px[x, y] = c
    img = img.convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse((w - 420, -260, w + 220, 380), fill=(0, 255, 133, 22))
    od.ellipse((-260, h - 380, 380, h + 220), fill=(255, 40, 130, 22))
    img = Image.alpha_composite(img, ov)
    return img


def _panel(img, box, fill=C_PANEL, radius=36, outline=None):
    from PIL import Image, ImageDraw
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=3 if outline else 0)
    return Image.alpha_composite(img, ov)


def _photo(code, size=None):
    """صورة لاعيب FPL الرسمية (PNG شفاف). None لو مش متاحة."""
    from PIL import Image
    import io
    if code not in _cards["photos"]:
        try:
            req = urllib.request.Request(PHOTO_URL % code, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                im = Image.open(io.BytesIO(r.read())).convert("RGBA")
            _cards["photos"][code] = im
        except Exception as e:
            log("صورة اللاعيب %s: %s" % (code, e))
            _cards["photos"][code] = None
        if len(_cards["photos"]) > 80:
            for k in list(_cards["photos"])[:30]:
                del _cards["photos"][k]
    im = _cards["photos"][code]
    if im is None:
        return None
    if size:
        r = min(size[0] / im.width, size[1] / im.height)
        im = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return im


def _paste(img, im, xy, anchor="mm"):
    x, y = xy
    if anchor == "mm":
        x, y = x - im.width // 2, y - im.height // 2
    elif anchor == "mb":
        x, y = x - im.width // 2, y - im.height
    img.alpha_composite(im, (int(x), int(y)))


def _header(img, d, title, sub=None):
    _t(d, (540, 70), title, "b", 54, C_GREEN, "mm")
    if sub:
        _t(d, (540, 122), sub, "r", 28, C_MUTE, "mm")


def _footer(d, text, h=1080):
    _t(d, (540, h - 38), text, "r", 24, C_MUTE, "mm")


def _tile(img, d, x, y, w, h, label, value, vcol=C_WHITE):
    img2 = _panel(img, (x, y, x + w, y + h), radius=24)
    img.paste(img2)
    _t(d, (x + w // 2, y + h * 0.36), value, "b", _fit(str(value), "b", 52, w - 20, 26), vcol, "mm")
    _t(d, (x + w // 2, y + h * 0.80), label, "r", 24, C_MUTE, "mm")


_EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d\u2B00-\u2BFF]")


def card_text(title, subtitle, rows, source_line, hashtag=""):
    """كارت تفاصيل: كل الأرقام والمعلومات جوه الصورة. rows = [(لون، نص)]. الخط بيصغر والصورة بتطول لحد ما كله يتحط وبيفضل مقروء على الموبايل."""
    from PIL import ImageDraw
    clean = lambda t: re.sub(r"\s+", " ", _EMOJI_RE.sub("", str(t))).strip()
    title, subtitle = clean(title), clean(subtitle)
    rows = [(c, "\u200f" + re.sub(r"^(\d+)\.\s*", r"#\1 ", clean(t))) for c, t in rows if clean(t)]
    maxh = 2000
    for size in (46, 42, 40, 38, 36, 34, 32, 30, 28):
        lh = int(size * 1.42)
        laid = []
        for col, t in rows:
            laid.append((col, _wrap(t, "r", size, 880, 6)))
        body = sum(len(ls) * lh + 26 for _, ls in laid)
        H = max(720, 260 + body + 170)
        if H <= maxh:
            break
    else:
        while rows and H > maxh:
            rows.pop()
            laid = [(c, _wrap(t, "r", 28, 880, 6)) for c, t in rows]
            body = sum(len(ls) * lh + 26 for _, ls in laid)
            H = max(720, 260 + body + 170)
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), title, "b", _fit(title, "b", 50, 980, 30), C_GREEN, "mm")
    if subtitle:
        _t(d, (540, 124), subtitle, "r", 26, C_MUTE, "mm")
    img = _panel(img, (40, 170, 1040, H - 150), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    y = 205
    for col, ls in laid:
        h = len(ls) * lh
        d.rounded_rectangle((1000, y + 4, 1010, y + h - 4), radius=4, fill=col)
        for ln in ls:
            _t(d, (985, y), ln, "r", size, C_WHITE, "ra")
            y += lh
        y += 26
    img = _panel(img, (40, H - 130, 1040, H - 30))
    d = ImageDraw.Draw(img)
    _t(d, (1010, H - 95), clean(source_line), "b", _fit(clean(source_line), "b", 34, 940, 22), C_GREEN, "rm")
    if hashtag != "stat":
        _t(d, (1010, H - 55), "مصدر خارجي · ترجمة آلية", "r", 22, C_MUTE, "rm")
    return _png(img)


def send_detail_card(caption, fulltext, builder):
    """بيبعت كارت فيه كل التفاصيل وتحته عنوان قصير بس. لو الكارت فشل بيبعت النص الكامل (مش بيضيّع المحتوى)."""
    if CARDS and ensure_cards():
        try:
            res = send_card_png(builder(), caption)
            if res and res.get("ok"):
                return res
        except Exception as e:
            log("كارت التفاصيل فشل، هنزل النص الكامل: %s" % e)
    return send(fulltext)


_ROW_COL = {"out": (255, 90, 90), "susp": (255, 40, 130), "doubt": (255, 200, 60), "back": (0, 255, 133),
            "other": (205, 190, 230), "fpl": (120, 190, 255)}


def _png(img):
    import io
    b = io.BytesIO()
    img.convert("RGB").save(b, "PNG", optimize=True)
    return b.getvalue()


def card_transfer(o, i, gw, reasons_out, reasons_in):
    """كارت تبديل: اللي يطلع (يمين) واللي يدخل (شمال) وسهم بينهم. o/i = dict(name, team, pos, price, form, ep, pts, code)."""
    img = _canvas(1080, 1080)
    d = None
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _header(img, d, "تبديل مقترح · الجولة %s" % gw, "تحليل البوت من بيانات FPL (مش توصية رسمية)")
    for side, p, col, tag, rs in (("out", o, C_PINK, "يطلع", reasons_out), ("in", i, C_GREEN, "يدخل", reasons_in)):
        x0 = 560 if side == "out" else 40
        img = _panel(img, (x0, 170, x0 + 480, 960), outline=col)
        d = ImageDraw.Draw(img)
        _t(d, (x0 + 240, 215), tag, "b", 44, col, "mm")
        ph = _photo(p["code"], (300, 380))
        if ph:
            _paste(img, ph, (x0 + 240, 270 + 190))
        _t(d, (x0 + 240, 690), p["name"], "b", _fit(p["name"], "b", 50, 440), C_WHITE, "mm")
        _t(d, (x0 + 240, 735), "%s · %s · %.1fم" % (p["team"], p["pos"], p["price"]), "r", 28, C_MUTE, "mm")
        for k, (lab, val) in enumerate((("فورمة", p["form"]), ("متوقع", p["ep"]), ("نقط", p["pts"]))):
            _tile(img, d, x0 + 20 + k * 150, 765, 140, 95, lab, val, col)
        d = ImageDraw.Draw(img)
        yy = 880
        for ln in rs[:2]:
            for w_ in _wrap(ln, "r", 24, 440, 1):
                _t(d, (x0 + 240, yy), w_, "r", 24, C_WHITE, "mm")
                yy += 34
    # سهم من اليمين (يطلع) للشمال (يدخل)
    d = ImageDraw.Draw(img)
    cx, cy = 540, 520
    d.polygon([(cx + 30, cy - 50), (cx + 30, cy + 50), (cx - 60, cy)], fill=C_GREEN)
    _footer(d, "الأرقام من FPL الرسمي، والاختيار تحليل البوت")
    return _png(img)


def card_player(p, opp_name, where, when, tiles, notes, footer="FPL الرسمي"):
    """كارت إحصائيات لاعيب: صورة + أرقام جوه التصميم. tiles = [(label, value)] لحد 6."""
    img = _canvas(1080, 1080)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _header(img, d, "%s ضد %s" % (p["name"], opp_name), "%s · %s · %s" % (where, when, p["team"]))
    img = _panel(img, (40, 170, 440, 700), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    ph = _photo(p["code"], (330, 410))
    if ph:
        _paste(img, ph, (240, 385))
    _t(d, (240, 640), p["name"], "b", _fit(p["name"], "b", 46, 360), C_WHITE, "mm")
    _t(d, (240, 678), "%s · %.1fم" % (p["pos"], p["price"]), "r", 26, C_MUTE, "mm")
    for k, (lab, val) in enumerate(tiles[:6]):
        cx, cy = 480 + (k % 2) * 290, 170 + (k // 2) * 185
        _tile(img, d, cx, cy, 270, 165, lab, val, C_GREEN if k == 1 else C_WHITE)
    d = ImageDraw.Draw(img)
    img = _panel(img, (40, 730, 1040, 1010))
    d = ImageDraw.Draw(img)
    _t(d, (540, 768), "مواجهتهم الموسم ده: %s" % opp_name, "b", 30, C_GREEN, "mm")
    yy = 828
    for n in notes[:3]:
        for w_ in _wrap(n, "r", 32, 940, 1):
            _t(d, (540, yy), w_, "r", 32, C_WHITE, "mm")
            yy += 60
    _footer(d, footer)
    return _png(img)


def card_league(rows, name, gw):
    img = _canvas(1080, 1080 if len(rows) <= 8 else 1280)
    from PIL import ImageDraw
    h = img.height
    d = ImageDraw.Draw(img)
    _header(img, d, "ترتيب دوري %s" % name, "بعد الجولة %s" % gw)
    n = len(rows)
    rh = min(100, (h - 300) // max(n, 1))
    medal = {1: C_GOLD, 2: (200, 205, 215), 3: (205, 127, 50)}
    _t(d, (400, 172), "الجولة", "r", 24, C_MUTE, "mm")
    _t(d, (150, 172), "المجموع", "r", 24, C_MUTE, "mm")
    for k, r in enumerate(rows):
        y = 200 + k * rh
        img = _panel(img, (40, y, 1040, y + rh - 10), radius=22, outline=C_GREEN if r["rank"] == 1 else None)
        d = ImageDraw.Draw(img)
        cy = y + rh // 2 - 5
        rr = (rh - 26) // 2
        d.ellipse((1020 - 2 * rr, cy - rr, 1020, cy + rr), fill=medal.get(r["rank"], (90, 40, 130)))
        _t(d, (1020 - rr, cy), r["rank"], "b", 38, (30, 0, 52) if r["rank"] <= 3 else C_WHITE, "mm")
        nx = 1020 - 2 * rr - 20
        _t(d, (nx, cy), r["entry_name"], "b", _fit(r["entry_name"], "b", 40, 330), C_WHITE, "rm")
        mv = (r.get("last_rank") or r["rank"]) - r["rank"]
        cx = 610
        if mv > 0:
            d.polygon([(cx, cy - 14), (cx - 14, cy + 12), (cx + 14, cy + 12)], fill=C_GREEN)
        elif mv < 0:
            d.polygon([(cx, cy + 14), (cx - 14, cy - 12), (cx + 14, cy - 12)], fill=C_PINK)
        _t(d, (400, cy), r["event_total"], "b", 42, C_GREEN, "mm")
        _t(d, (150, cy), r["total"], "b", 44, C_WHITE, "mm")
    _footer(d, "FPL الرسمي · سهم أخضر صعد / سهم وردي نزل عن الجولة اللي فاتت", h)
    return _png(img)


def card_prices(rise, fall, when):
    """rise/fall = list of dict(name, team, price, cur, pred, code, sure)."""
    img = _canvas(1080, 1080)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _header(img, d, "توقع الأسعار (تقدير FPL، مش مضمون)", when)
    for col_i, (rows, col, ttl) in enumerate(((rise, C_GREEN, "متوقع يغلوا"), (fall, C_PINK, "متوقع يرخصوا"))):
        x0 = 40 if col_i == 0 else 560
        img = _panel(img, (x0, 160, x0 + 480, 1010), outline=col)
        d = ImageDraw.Draw(img)
        _t(d, (x0 + 240, 205), ttl, "b", 44, col, "mm")
        for k, r in enumerate(rows[:5]):
            y = 250 + k * 150
            ph = _photo(r["code"], (96, 122))
            if ph:
                _paste(img, ph, (x0 + 70, y + 66))
            _t(d, (x0 + 140, y + 38), r["name"], "b", _fit(r["name"], "b", 36, 320), C_WHITE, "lm")
            _t(d, (x0 + 140, y + 80), "%s · %.1f" % (r["team"], r["price"]), "r", 24, C_MUTE, "lm")
            bw = 300
            d.rounded_rectangle((x0 + 140, y + 105, x0 + 140 + bw, y + 123), radius=9, fill=(110, 70, 150))
            fillw = int(bw * min(abs(r["pred"]), 100) / 100)
            d.rounded_rectangle((x0 + 140, y + 105, x0 + 140 + max(fillw, 10), y + 123), radius=9, fill=col)
            _t(d, (x0 + 470, y + 38), "%+.0f%%" % r["pred"], "b", 30, col, "rm")
    _footer(d, "FPL الرسمي · الشريط = مؤشر تقدم نحو التغيير، مش احتمال ولا ضمان")
    return _png(img)


def card_deadline(gw, label, when, sub):
    img = _canvas(1080, 1080)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _t(d, (540, 250), "ديدلاين الجولة %s" % gw, "b", 70, C_WHITE, "mm")
    img = _panel(img, (110, 340, 970, 700), outline=C_GREEN, radius=60)
    d = ImageDraw.Draw(img)
    _t(d, (540, 470), "باقي", "r", 50, C_MUTE, "mm")
    _t(d, (540, 580), label, "b", _fit(label, "b", 150, 760), C_GREEN, "mm")
    _t(d, (540, 790), when, "b", 46, C_WHITE, "mm")
    _t(d, (540, 870), sub, "r", 34, C_MUTE, "mm")
    _footer(d, "FPL الرسمي")
    return _png(img)


def card_form(home, away, when, hr, ar_):
    """hr/ar_ = dict(pos, pts, gf, ga, cs, n, last=[(gf, ga, اسم الخصم)]) (من الأقدم للأحدث)."""
    img = _canvas(1080, 1080)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _header(img, d, "%s ضد %s" % (home, away), when)
    for side, nm, r in ((0, home, hr), (1, away, ar_)):
        x0 = 560 if side == 0 else 40
        img = _panel(img, (x0, 170, x0 + 480, 1010), outline=C_GREEN if side == 0 else C_PINK)
        d = ImageDraw.Draw(img)
        _t(d, (x0 + 240, 225), nm, "b", _fit(nm, "b", 50, 440), C_WHITE, "mm")
        _t(d, (x0 + 240, 275), "المركز %s · %s نقطة" % (r["pos"], r["pts"]), "r", 30, C_MUTE, "mm")
        _tile(img, d, x0 + 20, 310, 140, 120, "كلين شيت", r["cs"])
        _tile(img, d, x0 + 170, 310, 140, 120, "بيدخل", "%.1f" % r["ga"], C_PINK)
        _tile(img, d, x0 + 320, 310, 140, 120, "هدف/ماتش", "%.1f" % r["gf"], C_GREEN)
        d = ImageDraw.Draw(img)
        _t(d, (x0 + 240, 468), "آخر 5 ماتشات (الأحدث فوق)", "r", 28, C_MUTE, "mm")
        _t(d, (x0 + 215, 508), "له", "b", 24, C_GREEN, "mm")
        _t(d, (x0 + 155, 508), "عليه", "b", 24, C_PINK, "mm")
        for k, (gf, ga, opp) in enumerate(r["last"][-5:][::-1]):
            y = 535 + k * 88
            col = C_GREEN if gf > ga else (C_GOLD if gf == ga else C_PINK)
            word = "فوز" if gf > ga else ("تعادل" if gf == ga else "خسارة")
            d.rounded_rectangle((x0 + 20, y, x0 + 460, y + 80), radius=18, fill=(88, 40, 122))
            d.rounded_rectangle((x0 + 444, y, x0 + 460, y + 80), radius=8, fill=col)
            _t(d, (x0 + 430, y + 40), opp, "b", _fit(opp, "b", 32, 190), C_WHITE, "rm")
            _t(d, (x0 + 215, y + 40), gf, "b", 40, col, "mm")
            _t(d, (x0 + 185, y + 40), "-", "b", 36, C_MUTE, "mm")
            _t(d, (x0 + 155, y + 40), ga, "b", 40, col, "mm")
            _t(d, (x0 + 80, y + 40), word, "r", 26, col, "mm")
    _footer(d, "FPL الرسمي · له = أهداف الفريق نفسه، عليه = أهداف الخصم")
    return _png(img)


def card_h2h(home, away, when, hw, dr, aw, hg, ag, last, n):
    """last = [(تاريخ, اسم المضيف, أهدافه, اسم الضيف, أهدافه)]."""
    img = _canvas(1080, 1080)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _header(img, d, "%s ضد %s" % (home, away), "تاريخ المواجهات · %s" % when)
    tot = max(hw + dr + aw, 1)
    x, y0, wtot = 60, 190, 960
    segs = ((hw, C_GREEN, home), (dr, C_GOLD, "تعادل"), (aw, C_PINK, away))
    
    cx = x + wtot
    for si, (v, col, _) in enumerate(segs):
        w_ = int(wtot * v / tot) if si < 2 else cx - x
        if w_ > 0:
            d.rectangle((cx - w_, y0, cx, y0 + 70), fill=col)
        cx -= w_
    for k, (v, col, nm) in enumerate(segs):
        xc = 890 - k * 350
        _t(d, (xc, 330), v, "b", 90, col, "mm")
        _t(d, (xc, 410), nm, "r", _fit(nm, "r", 34, 320), C_WHITE, "mm")
    _t(d, (540, 490), "آخر %d مواجهة · الأهداف %d - %d" % (n, hg, ag), "r", 32, C_MUTE, "mm")
    for k, (dt_, hn, hgl, an, agl) in enumerate(last[:5]):
        y = 540 + k * 82
        img = _panel(img, (60, y, 1020, y + 72), radius=18)
        d = ImageDraw.Draw(img)
        cy = y + 36
        _t(d, (90, cy), dt_, "r", 28, C_MUTE, "lm")
        _t(d, (1000, cy), hn, "b", _fit(hn, "b", 32, 270), C_WHITE, "rm")
        _t(d, (640, cy), hgl, "b", 40, C_GREEN if hn == home else C_PINK, "mm")
        _t(d, (600, cy), "-", "b", 36, C_MUTE, "mm")
        _t(d, (560, cy), agl, "b", 40, C_GREEN if an == home else C_PINK, "mm")
        _t(d, (520, cy), an, "b", _fit(an, "b", 32, 270), C_WHITE, "rm")
    _footer(d, "football-data.co.uk · الدوري الإنجليزي من 2017/18")
    return _png(img)


def _multipart(fields, fname, data):
    import uuid
    b = uuid.uuid4().hex
    out = b""
    for k, v in fields.items():
        out += ("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode("utf-8")
    out += ("--%s\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (b, fname)).encode()
    out += data + ("\r\n--%s--\r\n" % b).encode()
    return out, "multipart/form-data; boundary=" + b


def send_card_png(png, caption, chat=None):
    target = chat if chat is not None else bound_chat()
    if not target or not png:
        return None
    body, ctype = _multipart({"chat_id": target, "caption": caption[:1000]}, "card.png", png)
    req = urllib.request.Request(TG.format(BOT_TOKEN, "sendPhoto"), data=body, headers={"Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            res = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        b = e.read().decode("utf-8", "replace")
        log("sendPhoto %s: %s" % (e.code, b[:200]))
        if e.code == 400 and "migrate_to_chat_id" in b:
            try:
                new_id = json.loads(b)["parameters"]["migrate_to_chat_id"]
                state["chat_id"] = str(new_id)
                save_state()
                return send_card_png(png, caption, chat=str(new_id))
            except Exception:
                pass
        return None
    except Exception as e:
        log("sendPhoto: %s" % e)
        return None
    if res.get("ok"):
        log("🖼️ كارت: " + caption.split("\n")[0][:70])
        state["last_post"] = time.time()
    time.sleep(1.1)
    return res


# ----------------------- كروت قبل كل جولة: تحويلات، سوق FPL، كلين شيت متوقع (v51) -----------------------
_badges = {}


def _badge(code, size=64):
    from PIL import Image
    import io
    k = (code, size)
    if k not in _badges:
        try:
            req = urllib.request.Request("https://resources.premierleague.com/premierleague/badges/100/t%s.png" % code, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                im = Image.open(io.BytesIO(r.read())).convert("RGBA")
            r_ = size / max(im.width, im.height)
            _badges[k] = im.resize((max(1, int(im.width * r_)), max(1, int(im.height * r_))), Image.LANCZOS)
        except Exception as e:
            log("شعار %s: %s" % (code, e))
            _badges[k] = None
    return _badges[k]


def _kfmt(n):
    return "%dK" % round(n / 1000.0) if n < 1000000 else "%.2fM" % (n / 1e6)


def _gw_target(bs):
    cur, nxt = _fpl_events(bs)
    ev = nxt or cur
    return ev["id"] if ev else None


def card_top10(bs, gw, key, title, accent):
    from PIL import ImageDraw
    els = sorted(bs["elements"], key=lambda e: -e[key])[:10]
    teams = {t["id"]: t for t in bs["teams"]}
    H = 1180
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), title, "b", _fit(title, "b", 60, 980, 36), accent, "mm")
    _t(d, (540, 142), "الجولة %d" % gw, "r", 34, C_MUTE, "mm")
    img = _panel(img, (36, 190, 740, H - 40), outline=accent)
    img = _panel(img, (764, 190, 1044, H - 40), outline=accent)
    d = ImageDraw.Draw(img)
    top = els[0]
    ph = _photo(str(top["code"]), (250, 320))
    if ph:
        _paste(img, ph, (904, 400), "mm")
    d = ImageDraw.Draw(img)
    nm = _name_ar(top)
    _t(d, (904, 620), nm, "b", _fit(nm, "b", 46, 250, 28), C_WHITE, "mm")
    _t(d, (904, 676), _tn(bs, top["team"]), "r", 30, C_MUTE, "mm")
    _t(d, (904, 740), "£%.1fm" % (top["now_cost"] / 10.0), "b", 40, accent, "mm")
    _t(d, (904, 800), "تملّك %s%%" % top["selected_by_percent"], "r", 30, C_WHITE, "mm")
    y0, rh = 225, 91
    for i, e in enumerate(els):
        cy = y0 + i * rh + rh // 2
        if i == 0:
            img = _panel(img, (48, cy - 40, 728, cy + 40), fill=(accent[0], accent[1], accent[2], 70), radius=22)
            d = ImageDraw.Draw(img)
        _t(d, (700, cy), str(i + 1), "b", 34, accent, "mm")
        b = _badge(teams[e["team"]]["code"], 54)
        if b:
            _paste(img, b, (640, cy), "mm")
        nm = _name_ar(e)
        _t(d, (600, cy), nm, "b", _fit(nm, "b", 40, 330, 24), C_WHITE, "rm")
        _t(d, (70, cy), _kfmt(e[key]), "b", 40, accent, "lm")
    return _png(img)


def card_market(bs, gw):
    from PIL import ImageDraw
    teams = {t["id"]: t for t in bs["teams"]}
    pos = [(1, "حراس"), (2, "مدافعين"), (3, "وسط"), (4, "مهاجمين")]
    H = 1260
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "حركة سوق FPL", "b", 62, C_GREEN, "mm")
    _t(d, (540, 142), "الأكتر انتقالًا في كل مركز · الجولة %d" % gw, "r", 32, C_MUTE, "mm")
    colw, x0 = 250, 40
    lab = {"out": ("اتباع", C_PINK), "in": ("اتشترى", C_GREEN)}
    for ri, kind in enumerate(("out", "in")):
        top = 190 + ri * 515
        img = _panel(img, (28, top, 1052, top + 490), outline=lab[kind][1], radius=30)
        d = ImageDraw.Draw(img)
        _t(d, (540, top + 26), lab[kind][0], "b", 32, lab[kind][1], "mm")
        for ci, (pt, pname) in enumerate(pos):
            cx = 1052 - 18 - colw // 2 - ci * (colw + 4)
            key = "transfers_out_event" if kind == "out" else "transfers_in_event"
            cand = [e for e in bs["elements"] if e["element_type"] == pt]
            e = max(cand, key=lambda x: x[key])
            ph = _photo(str(e["code"]), (170, 215))
            if ph:
                _paste(img, ph, (cx, top + 195), "mm")
            d = ImageDraw.Draw(img)
            _t(d, (cx, top + 64), pname, "r", 26, C_MUTE, "mm")
            b = _badge(teams[e["team"]]["code"], 40)
            if b:
                _paste(img, b, (cx - 85, top + 326), "mm")
            nm = _name_ar(e)
            _t(d, (cx + 10, top + 326), nm, "b", _fit(nm, "b", 32, 170, 20), C_WHITE, "mm")
            _t(d, (cx, top + 374), _kfmt(e[key]), "b", 34, lab[kind][1], "mm")
            _t(d, (cx, top + 418), "£%.1fm" % (e["now_cost"] / 10.0), "b", 30, C_WHITE, "mm")
            _t(d, (cx, top + 459), "تملّك %s%%" % e["selected_by_percent"], "r", 26, C_MUTE, "mm")
    return _png(img)


def cs_predictions(bs, gw):
    """[(بيت، ضيف، كلين شيت البيت %، كلين شيت الضيف %)]: تقدير بوسون من نتايج الموسم الفعلية لكل فريق (أهداف بيسجلها ويستقبلها، بيتي وبره)."""
    import math
    allfx = http_get_json(FPL + "fixtures/") or []
    done = [f for f in allfx if f.get("finished") and f.get("team_h_score") is not None]
    if len(done) < 20:
        return []
    gh = sum(f["team_h_score"] for f in done) / len(done)
    ga = sum(f["team_a_score"] for f in done) / len(done)
    sc, cn, n = {}, {}, {}
    for f in done:
        for t, s_, c_ in ((f["team_h"], f["team_h_score"], f["team_a_score"]), (f["team_a"], f["team_a_score"], f["team_h_score"])):
            sc[t] = sc.get(t, 0) + s_
            cn[t] = cn.get(t, 0) + c_
            n[t] = n.get(t, 0) + 1
    avg = (gh + ga) / 2.0
    K = 6.0                                           # انكماش ناحية المتوسط عشان العينة الصغيرة

    def att(t):
        m = n.get(t, 0)
        return (sc.get(t, 0) + K * avg) / (m + K) / avg

    def dfn(t):
        m = n.get(t, 0)
        return (cn.get(t, 0) + K * avg) / (m + K) / avg
    out = []
    for f in sorted([x for x in allfx if x.get("event") == gw], key=lambda x: x.get("kickoff_time") or ""):
        h, a = f["team_h"], f["team_a"]
        xg_h = gh * att(h) * dfn(a)
        xg_a = ga * att(a) * dfn(h)
        out.append((h, a, math.exp(-xg_a) * 100, math.exp(-xg_h) * 100))
    return out


def card_cs(bs, gw, preds):
    from PIL import ImageDraw
    teams = {t["id"]: t for t in bs["teams"]}
    n = len(preds)
    rh = 96
    H = 260 + n * rh + 60
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "نسبة الكلين شيت المتوقعة", "b", 62, C_GREEN, "mm")
    _t(d, (540, 142), "الجولة %d" % gw, "r", 34, C_MUTE, "mm")
    img = _panel(img, (36, 190, 1044, H - 30), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    col = lambda p: (0, 230, 120) if p >= 40 else (255, 205, 60) if p >= 28 else (255, 90, 140)
    for i, (h, a, ph_, pa) in enumerate(preds):
        cy = 190 + 24 + i * rh + rh // 2
        if i % 2 == 0:
            img = _panel(img, (50, cy - rh // 2 + 4, 1030, cy + rh // 2 - 4), fill=(255, 255, 255, 14), radius=18)
            d = ImageDraw.Draw(img)
        hn, an = _tn(bs, h), _tn(bs, a)
        _t(d, (540, cy), "×", "b", 34, C_MUTE, "mm")
        # البيت يمين (RTL)
        bh = _badge(teams[h]["code"], 56)
        if bh:
            _paste(img, bh, (985, cy), "mm")
        _t(d, (945, cy), hn, "b", _fit(hn, "b", 34, 200, 22), C_WHITE, "rm")
        _t(d, (680, cy), "%d%%" % round(ph_), "b", 44, col(ph_), "mm")
        _t(d, (400, cy), "%d%%" % round(pa), "b", 44, col(pa), "mm")
        _t(d, (330, cy), an, "b", _fit(an, "b", 34, 200, 22), C_WHITE, "rm")
        ba = _badge(teams[a]["code"], 56)
        if ba:
            _paste(img, ba, (95, cy), "mm")
    return _png(img)


GW_CAPS = {
    "in": "أعلى 10 لاعيبة اتشتروا للجولة %d ✳️\n\nاشتريت حد منهم؟ 🤔\nأيوا 🔥\nلا ❤️",
    "out": "أعلى 10 لاعيبة اتباعوا للجولة %d ⭕\n\nطيرت حد منهم؟ 🤔\nأيوا 🔥\nلا ❤️",
    "market": "أكتر عمليات الانتقال هذا الأسبوع (الجولة %d)\n\nعملت حاجة منهم؟ 🤔\nأيوه 🔥\nلا ❤️",
    "cs": "نسبة الكلين شيت المتوقعة لكل فرق الجولة %d 🔐\n\nمين حارسك؟ 🧤🤔",
}


def build_gw_cards(bs, gw):
    """[(مفتاح، PNG، كابشن)]"""
    out = [("in", card_top10(bs, gw, "transfers_in_event", "أعلى 10 لاعيبة اتشتروا", C_GREEN)),
           ("out", card_top10(bs, gw, "transfers_out_event", "أعلى 10 لاعيبة اتباعوا", C_PINK)),
           ("market", card_market(bs, gw))]
    preds = cs_predictions(bs, gw)
    if preds:
        out.append(("cs", card_cs(bs, gw, preds)))
    return [(k, png, GW_CAPS[k] % gw) for k, png in out]


GW_CARDS_HOURS = 20       # بتنزل لما يفضل على الديدلاين أقل من كده


def poll_gw_cards():
    try:
        bs = fpl_bootstrap()
        if not bs or not (CARDS and ensure_cards()):
            return
        _, nxt = _fpl_events(bs)
        if not nxt or not nxt.get("deadline_time"):
            return
        gw = nxt["id"]
        left = (datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
        sent = state.setdefault("gw_cards_sent", {})
        if left <= 15 * 60 or left > GW_CARDS_HOURS * 3600 or sent.get(str(gw)):
            return
        sent[str(gw)] = True
        save_state()
        pm = _mute["on"]
        _mute["on"] = False                      # بينزل حتى في نافذة الكتم بعد التشغيل
        try:
            for k, png, cap in build_gw_cards(bs, gw):
                send_card_png(png, cap)
        finally:
            _mute["on"] = pm
    except Exception as e:
        log("كروت الجولة: %s" % e)



def send_with_card(text, builder):
    """بيجرب يعمل كارت (builder دالة بترجع PNG) وينزله بالنص كشرح؛ لو فشل ينزل النص بس."""
    if CARDS and ensure_cards():
        try:
            png = builder()
            if len(text) <= 1000:
                res = send_card_png(png, text)
                if res and res.get("ok"):
                    return res
            else:
                res = send_card_png(png, text.split("\n")[0][:300])
                if res and res.get("ok"):
                    return send("\n".join(text.split("\n")[1:]) or text)
        except Exception as e:
            log("الكارت فشل، هنزل نص: %s" % e)
    return send(text)



_card = {"fn": None}


def _take_card():
    fn, _card["fn"] = _card["fn"], None
    return fn


def post_text_or_card(text):
    fn = _take_card()
    if fn:
        return send_with_card(text, fn)
    return send(text)




# ----------------------- اقتراحات تبديل فريق الفانتازي (تحليل البوت، مش رسمي) -----------------------
TRANSFER_SUGG = True


def _next_fix(fxs, tid):
    for f in fxs:
        if tid in (f["team_h"], f["team_a"]):
            home = f["team_h"] == tid
            return (f["team_a"] if home else f["team_h"]), home, f["team_h_difficulty"] if home else f["team_a_difficulty"]
    return None


def transfer_suggestions(bs, gw):
    """[(caption, builder)] + نص ختامي. OUT: لاعيب مملوك (3%+) مصاب/مشكوك أو فورمته ضعيفة. IN: نفس المركز، سعر لحد +0.2م،
    متاح، أعلى ep_next/فورمة. كله من بيانات FPL الرسمية؛ الاختيار نفسه تحليل البوت."""
    fxs = http_get_json(FPL + "fixtures/?event=%d" % gw) or []
    playing = {t for f in fxs for t in (f["team_h"], f["team_a"])}
    els = [e for e in bs["elements"] if e["team"] in playing]

    def fl(v):
        try:
            return float(v or 0)
        except (TypeError, ValueError):
            return 0.0
    outs = []
    for e in els:
        own = fl(e.get("selected_by_percent"))
        if own < 3 or e.get("minutes", 0) < 200:
            continue
        ch = e.get("chance_of_playing_next_round")
        hurt = e.get("status") in ("i", "d", "s", "n") and (ch is None or ch <= 50)
        weak = fl(e.get("form")) < 2.0 and fl(e.get("ep_next")) <= 2.5
        if hurt:
            outs.append((0, -own, e, "hurt"))
        elif weak and own >= 5:
            outs.append((1, fl(e.get("ep_next")), e, "weak"))
    outs.sort(key=lambda x: (x[0], x[1]))
    used_in, pairs = set(), []
    for _, _, o, why in outs:
        best = None
        for e in els:
            if e["id"] == o["id"] or e["id"] in used_in or e["element_type"] != o["element_type"] or e.get("status") != "a":
                continue
            ch = e.get("chance_of_playing_next_round")
            if (ch is not None and ch < 75) or e["now_cost"] > o["now_cost"] + 2 or e.get("minutes", 0) < 450:
                continue
            nf = _next_fix(fxs, e["team"])
            diff = nf[2] if nf else 3
            sc = fl(e.get("ep_next")) + 0.4 * fl(e.get("form")) - 0.3 * max(diff - 3, 0)
            if best is None or sc > best[0]:
                best = (sc, e, nf)
        if best and fl(best[1].get("ep_next")) > fl(o.get("ep_next")):
            used_in.add(best[1]["id"])
            pairs.append((o, why, best[1], best[2]))
        if len(pairs) >= 3:
            break
    if not pairs:
        return None, None

    def P(e):
        return dict(name=e["web_name"], team=_tn(bs, e["team"]), pos=POS_AR.get(e["element_type"], ""), price=e["now_cost"] / 10,
                    form=e.get("form"), ep=e.get("ep_next"), pts=e.get("total_points"), code=e["code"])
    cards = []
    for o, why, i, nf in pairs:
        ro = ["مصاب/مشكوك فيه" + (" (%s%%)" % o["chance_of_playing_next_round"] if o.get("chance_of_playing_next_round") is not None else "")] \
            if why == "hurt" else ["فورمة %s ومتوقع %s بس" % (o.get("form"), o.get("ep_next"))]
        ri = ["متوقع %s نقطة وفورمة %s" % (i.get("ep_next"), i.get("form"))]
        if nf:
            ri.append("ماتش %s %s (صعوبة %d من 5)" % ("قدام" if nf[1] else "عند", _tn(bs, nf[0]), nf[2]))
        cap = "🔄 تبديل مقترح للجولة %d (تحليل البوت من بيانات FPL، مش توصية رسمية)\n" % gw
        cap += "⬇️ يطلع: %s (%s) %.1fم · %s\n" % (o["web_name"], _tn(bs, o["team"]), o["now_cost"] / 10, " / ".join(ro))
        cap += "⬆️ يدخل: %s (%s) %.1fم · %s\n" % (i["web_name"], _tn(bs, i["team"]), i["now_cost"] / 10, " · ".join(ri))
        cap += "📡 أرقام اللاعيبة من FPL الرسمي، الاختيار تحليلنا."
        cards.append((cap, (lambda o=o, i=i, ro=ro, ri=ri: card_transfer(P(o), P(i), gw, ro, ri))))
    top_in = sorted(bs["elements"], key=lambda e: -int(e.get("transfers_in_event") or 0))[:3]
    top_out = sorted(bs["elements"], key=lambda e: -int(e.get("transfers_out_event") or 0))[:3]
    tail = "📊 للمقارنة، اللي بيحصل فعلًا عند ملايين اللاعيبين (إحصائية FPL الرسمية، مش تحليلنا):\n"
    tail += "➕ الأكتر دخولًا: " + " · ".join("%s (%s)" % (e["web_name"], format(int(e["transfers_in_event"]), ",")) for e in top_in) + "\n"
    tail += "➖ الأكتر خروجًا: " + " · ".join("%s (%s)" % (e["web_name"], format(int(e["transfers_out_event"]), ",")) for e in top_out)
    return cards, tail


def post_transfer_suggestions(bs, gw):
    cards, tail = transfer_suggestions(bs, gw)
    if not cards:
        log("اقتراحات التبديل: مفيش حالة واضحة الجولة دي")
        return
    for cap, fn in cards:
        send_with_card(cap, fn)
    send(tail)


def poll_matchups():
    """لما الجروب ساكت MATCHUP_EVERY_MIN دقيقة (من 9 الصبح لـ 2 بعد نص الليل) بينزل بوست مواجهات جديد."""
    if not MATCHUP_POSTS:
        return False
    now = datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    if 2.0 <= h < 9.0:
        return False
    t = time.time()
    if t - state.get("last_post", 0) < MATCHUP_EVERY_MIN * 60:
        return False
    if not state.get("keepalive_armed"):
        return False
    txt = next_matchup_post()
    if not txt:
        return False
    post_text_or_card(txt)
    save_state()
    return True



def poll_keepalive():
    now = datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    if 2.0 <= h < 9.0:
        return
    t = time.time()
    if not state.get("keepalive_armed"):
        state["keepalive_armed"] = True          # أول تشغيل بعد ريستارت: ماننزلش حاجة فورًا
        state["last_post"] = t
        return
    try:
        if poll_matchups():
            return
    except Exception as e:
        log("المواجهات: %s" % e)
    if t - state.get("last_post", 0) < KEEPALIVE_MIN * 60:
        return
    before = state.get("last_post", 0)
    # 1) انتقال أو تسريب جديد (مع صورة لو اتعرف اللاعيب)
    if state.get("leak_queue"):
        send_leaks(limit=1)
    # 2) خبر من الطابور العادي
    elif state.get("feed_queue"):
        item = state["feed_queue"].pop(0)
        if "text" in item:
            send(item["text"])
        else:
            tr = item["kind"] in ("rumour", "done")
            send_item(feed_text(item, item["source"], item["kind"]), item["title"], tr)
            note_recent(item["title"], item["link"], item["source"], tr)
        save_state()
    # 3) إحصائية FPL (تتجاوز حدود الوقت والفاصل)
    else:
        poll_stat_of_day(force=True)
        if state.get("last_post", 0) == before:
            # 4) معلومة FPL بتتغير
            bs = fpl_bootstrap()
            msg = fpl_fact(bs) if bs else None
            if msg:
                send(msg)
                save_state()


def send_feed_item(now=None):
    """بينزّل كل الأخبار الجديدة ورا بعض (حد أقصى 15 في الدورة)، بس مسافة تليجرام (1.1 ثانية)."""
    for _ in range(15):
        if not _send_feed_one(now):
            break


def _send_feed_one(now=None):
    now = now or datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    q = state.get("feed_queue")
    if not q or not (STATS_HOURS[0] <= h < STATS_HOURS[1]):
        return False
    t = now.timestamp()
    today = cairo_day(now)
    if state.get("feed_day") != today:
        state["feed_day"], state["feed_count"] = today, 0
    if state["feed_count"] >= FEED_PER_DAY:
        return False
    item = q.pop(0)
    state["feed_count"] += 1
    if "text" in item:       # عناصر قديمة من نسخة سابقة
        send(item["text"])
    else:
        tr = item["kind"] in ("rumour", "done")
        send_item(feed_text(item, item["source"], item["kind"]), item["title"], tr)
        note_recent(item["title"], item["link"], item["source"], tr)
    save_state()
    return True



# ----------------------- فقرة التسريبات -----------------------
# المصادر اللي اتجربت وشغالة: صحف RSS (Guardian, BBC, Sky, Mirror, Independent, Daily Mail, Standard,
# Manchester Evening News, Express, talkSPORT, CaughtOffside, Fantasy Football Scout) + قناة فابريزيو الرسمية على تليجرام.
# حسابات X مش متاحة ببلاش، فمفيش قراية مباشرة منها.

LEAK_FEEDS = [
    ("The Guardian", "https://www.theguardian.com/football/premierleague/rss"),
    ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/premier-league/rss.xml"),
    ("Sky Sports", "https://www.skysports.com/rss/12040"),
    ("Sky Sports · الانتقالات", "https://www.skysports.com/rss/12691"),
    ("Fantasy Football Scout", "https://www.fantasyfootballscout.co.uk/feed/"),
    ("Mirror", "https://www.mirror.co.uk/sport/football/?service=rss"),
    ("The Independent", "https://www.independent.co.uk/sport/football/rss"),
    ("Daily Mail", "https://www.dailymail.co.uk/sport/premierleague/index.rss"),
    ("Evening Standard", "https://www.standard.co.uk/sport/football/rss"),
    ("Manchester Evening News", "https://www.manchestereveningnews.co.uk/sport/football/?service=rss"),
    ("Express", "https://www.express.co.uk/posts/rss/67/football"),
    ("talkSPORT", "https://talksport.com/football/feed/"),
    ("CaughtOffside", "https://www.caughtoffside.com/feed/"),
]
# مصادر إضافية: (الاسم، الرابط، النطاق). pl = لازم ناد/لاعيب دوري إنجليزي، world = أي خبر كورة، gen = موقع عام ولازم كلمة كورة
EXTRA_FEEDS = [
    ("اليوم السابع", "https://www.youm7.com/rss/SectionRss?SectionID=332", "egy"),
    ("سكاي نيوز عربية", "https://www.skynewsarabia.com/rss.xml", "egy"),
    ("بي بي سي عربي", "https://feeds.bbci.co.uk/arabic/sports/rss.xml", "egy"),
    ("RT عربي", "https://arabic.rt.com/rss/sport/", "egy"),
    ("ESPN", "https://www.espn.com/espn/rss/soccer/news", "pl"),
    ("The Athletic", "https://www.nytimes.com/athletic/rss/football/", "pl"),
    ("90min", "https://www.90min.com/feed", "pl"),
    ("FourFourTwo", "https://www.fourfourtwo.com/feeds/all", "pl"),
    ("Metro", "https://metro.co.uk/sport/football/feed/", "pl"),
    ("GiveMeSport", "https://www.givemesport.com/feed/", "pl"),
    ("The Sun", "https://www.thesun.co.uk/sport/football/feed/", "pl"),
    ("Daily Star", "https://www.dailystar.co.uk/sport/football/?service=rss", "pl"),
    ("Sports Mole", "https://www.sportsmole.co.uk/rss/football.xml", "pl"),
    ("101 Great Goals", "https://www.101greatgoals.com/feed/", "pl"),
    ("All About FPL", "https://allaboutfpl.com/feed/", "pl"),
    ("Liverpool Echo", "https://www.liverpoolecho.co.uk/all-about/liverpool-fc?service=rss", "pl"),
    ("Manchester Evening News", "https://www.manchestereveningnews.co.uk/all-about/manchester-united-fc?service=rss", "pl"),
    ("Chronicle Live", "https://www.chroniclelive.co.uk/all-about/newcastle-united-fc?service=rss", "pl"),
    ("CBS Sports", "https://www.cbssports.com/rss/headlines/soccer/", "pl"),
    ("Brighton (الموقع الرسمي)", "https://www.brightonandhovealbion.com/rss", "pl"),
    ("Sky Sports · مان يونايتد", "https://www.skysports.com/rss/11095", "pl"),
    ("Sky Sports · توتنهام", "https://www.skysports.com/rss/12098", "pl"),
]
# أخبار جوجل (RSS عام ومجاني): بيجمع عناوين كل الصحف والمواقع، واسم الصحيفة الأصلي بيطلع مع كل خبر.
# استعلامات المؤتمرات الصحفية لكل نادي وأخبار التشكيل والإصابات، بتتفحص كل دورة.
_GN = "https://news.google.com/rss/search?q=%s&hl=en-GB&gl=GB&ceid=GB:en"
_CLUBS = ["Arsenal", "Aston Villa", "Bournemouth", "Brentford", "Brighton", "Burnley", "Chelsea", "Coventry",
          "Crystal Palace", "Everton", "Fulham", "Hull City", "Ipswich", "Leeds United", "Liverpool", "Manchester City",
          "Manchester United", "Newcastle United", "Nottingham Forest", "Sunderland", "Tottenham", "West Ham", "Wolves"]
GN_QUERIES = ["Premier+League+when:1h", "Premier+League+press+conference+when:1d", "Premier+League+team+news+when:1d",
              "Premier+League+injury+news+when:1d", "Fantasy+Premier+League+when:1d", "FPL+when:1d",
              "Premier+League+manager+says+when:6h", "Premier+League+transfer+news+when:3h"]
for _i in range(0, len(_CLUBS), 3):
    _grp = "+OR+".join('"%s"' % c.replace(" ", "+") for c in _CLUBS[_i:_i + 3])
    GN_QUERIES.append("(%s)+(press+conference+OR+said+OR+says+OR+team+news)+when:1d" % _grp)
for _lg in ("La+Liga", "Serie+A", "Bundesliga", "Ligue+1"):
    GN_QUERIES.append("%s+transfer+(here+we+go+OR+agreed+OR+bid+OR+talks+OR+deal+OR+signs)+when:1d" % _lg)
GN_QUERIES += ["Real+Madrid+OR+Barcelona+OR+Juventus+OR+Bayern+OR+PSG+transfer+news+when:1d",
               "Fabrizio+Romano+here+we+go+when:1d", "transfer+news+Serie+A+OR+Bundesliga+OR+Ligue+1+when:6h"]
for _q in GN_QUERIES:
    EXTRA_FEEDS.append(("أخبار جوجل", _GN % _q, "pl"))
EXTRA_FEEDS += [
    ("أخبار جوجل · الأهلي", "https://news.google.com/rss/search?q=%D8%A7%D9%84%D9%86%D8%A7%D8%AF%D9%8A+%D8%A7%D9%84%D8%A3%D9%87%D9%84%D9%8A+when:1d&hl=ar&gl=EG&ceid=EG:ar", "egy"),
    ("أخبار جوجل · المنتخب", "https://news.google.com/rss/search?q=%D9%85%D9%86%D8%AA%D8%AE%D8%A8+%D9%85%D8%B5%D8%B1+%D9%83%D8%B1%D8%A9+%D8%A7%D9%84%D9%82%D8%AF%D9%85+when:1d&hl=ar&gl=EG&ceid=EG:ar", "egy"),
]
EGY_YES = ["النادي الأهلي", "الأهلي", "منتخب مصر", "الفراعنة", "المنتخب المصري", "المنتخب الوطني"]
EGY_IMPORTANT = ["انتقال", "صفقة", "ضم ", "يضم", "تعاقد", "التعاقد", "رحيل", "يرحل", "إعارة", "تجديد", "عقد", "رسميا", "رسمياً", "رسمي",
                 "إصابة", "إصابه", "مصاب", "يغيب", "غياب", "إيقاف", "إيقاف", "عقوبة", "قائمة", "القائمة", "استدعاء", "يستدعي", "تشكيل",
                 "فوز", "يفوز", "تعادل", "خسارة", "يخسر", "هزيمة", "يتأهل", "التأهل", "نتيجة", "ينتصر", "يهزم", "يتغلب", "بطل", "يتوج", "نهائي",
                 "إقالة", "يقيل", "تعيين", "مدرب جديد", "استقالة", "يعلن", "إعلان", "قرار", "بيان", "اتحاد الكرة", "الاتحاد المصري", "كاف", "فيفا",
                 "تصفيات", "كأس العالم", "أمم أفريقيا", "الدوري", "ريمونتادا", "يغادر", "ينضم", "ينتقل", "مفاجأة", "عاجل"]
EGY_NO = ["السعودي", "الجدة", "طرابلس", "بنغازي", "البنك الأهلي", "الأهلي القطري", "الأهلي الإماراتي", "الإفتاء"]
SCOPE_NOWORDS = ("women", "wsl", "u21", "u18", "u23", "للسيدات")


def _in_scope(scope, title, desc):
    t = (title + " " + desc).lower()
    if any(w in t for w in SCOPE_NOWORDS):
        return False
    if scope == "egy":      # مصر: الأهلي والمنتخب بس
        if any(w in t for w in EGY_NO):
            return False
        if not (any(w in t for w in EGY_YES) and any(w in t for w in FOOTBALL_AR)):
            return False
        return any(w in title for w in EGY_IMPORTANT)      # الأهلي والمنتخب: المهم بس (انتقالات، إصابات، قوائم، نتائج، قرارات كبيرة)
    return _is_pl(title, desc) or _top5_transfer(title, desc)


# صحفيين على Bluesky (مش X): الـAPI العام ببلاش من غير تسجيل دخول. حسابات موثقة ونشطة بس.
BLOCK_SRC = ["bookies.com", "paddy power", "bet365", "betfair", "oddschecker", "william hill", "ladbrokes", "skybet",
             "betway", "covers.com", "sportsbook", "casino", "betting", "tipico"]
LEAK_BSKY = [("David Ornstein", "david-ornstein.bsky.social"), ("Ben Jacobs", "jacobsben.bsky.social"),
             ("Jack Pitt-Brooke", "jackpittbrooke.bsky.social")]


def fetch_bsky(handle):
    url = "https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?" + urllib.parse.urlencode(
        {"actor": handle, "limit": 15, "filter": "posts_no_replies"})
    d = http_get_json(url, tries=1)
    out = []
    for f in d.get("feed", []):
        if f.get("reason"):          # ريبوست: مش كلامه
            continue
        post = f["post"]
        rec = post.get("record", {})
        text = re.sub(r"https?://\S+", "", rec.get("text", "")).strip()
        if len(text) < 25:
            continue
        try:
            pub = datetime.fromisoformat(rec["createdAt"].replace("Z", "+00:00")).timestamp()
        except Exception:
            pub = None
        rk = post["uri"].rsplit("/", 1)[-1]
        out.append({"title": text[:300], "link": "https://bsky.app/profile/%s/post/%s" % (handle, rk),
                    "guid": "bsky:" + post["uri"], "pub": pub, "desc": ""})
    return out


LEAK_TG = [("فابريزيو رومانو (قناته الرسمية على تليجرام)", "FabrizioRomanoTG")]
LEAK_WORDS = ["team news", "predicted", "line-up", "lineup", "line up", "starting xi", "starts", "to start", "start for",
              "start against", "injur", "doubt", "ruled out", "rule out", "fitness", "fit to", "return", "suspend",
              "bench", "dropped", "drop ", "press conference", "late test", "scan", "back in training", "available",
              "unavailable", "miss ", "misses", "sidelined", "knock", "confirmed team", "expected to", "set to play",
              "will play", "boost", "blow", "recall", "rotation", "rested", "rest ", "captain", "selection",
              "squad", "out for", "weeks", "dilemma", "double blow", "fpl", "fantasy", "gameweek", "deadline"]
LEAK_WORDS += ["hamstring", "calf", "ankle", "groin", "muscle", "strain", "knee", "thigh", "setback", "surgery",
               "fracture", "concussion", "illness", "ill ", "sick", "absent", "absence", "withdrawn", "pulls out",
               "pulled out", "limp", "stretcher", "off injured", "walking boot", "crutches", "fitness test",
               "concern", "worry", "scare", "fears", "fear ", "layoff", "lay-off", "week", "months", "return date",
               "expected back", "back for", "wont start", "won't start", "unlikely to start", "left out", "axed",
               "benched", "rotated", "in contention", "ahead of", "verdict", "update on", "latest on",
               "إصابة", "مصاب", "يغيب", "غياب", "تمزق", "الأساسي", "استبعاد"]
INJ_WORDS = ["injur", "doubt", "ruled out", "rule out", "hamstring", "calf", "ankle", "knee", "groin", "muscle",
             "strain", "sidelined", "knock", "setback", "surgery", "fracture", "concussion", "out for", "to miss",
             "will miss", "misses", "fitness", "scan", "illness", "withdrawn", "pulls out", "pulled out", "blow",
             "unavailable", "limp", "stretcher", "off injured", "layoff", "lay-off", "weeks out", "months out"]
BENCH_WORDS = ["unlikely to start", "won't start", "wont start", "will not start", "not to start", "set to be dropped",
               "dropped", "benched", "left out", "on the bench", "rotated", "rotation", "rested", "axed",
               "start on the bench", "miss out on a place"]


TRANSFER_WORDS = ["transfer", "signing", "sign ", "signs", "signed", "bid", "loan", "fee", "deal", "here we go",
                  "medical", "agreed", "agrees", "contract", "release clause", "linked", "target", "swoop",
                  "move for", "january", "summer window", "joins", "join ", "joined", "£", "€", "m move", "approach",
                  "talks", "negotiat", "offer", "interest", "wantaway", "exit", "depart", "leave ", "leaves",
                  "permanent", "buy option", "buyout", "free agent", "extend", "new deal"]
TRANSFER_DONE = ["here we go", "done deal", "official", "confirmed", "completed", "completes", "signs", "signed",
                 "joins", "unveiled", "agreed", "medical"]


def is_transfer(title, desc=""):
    return any(w in (" " + title.lower() + " ") for w in TRANSFER_WORDS)


def transfer_status(title):
    t = title.lower()
    return "done" if any(w in t for w in TRANSFER_DONE) else "rumour"


PRESSER_WORDS = ["press conference", "press conf", "pre-match", "post-match", "told reporters", "told the media",
                 "speaking ahead", "speaking after", "said after", "said ahead", "media duties", "presser",
                 "in his press", "news conference"]
COACH_WORDS = ["boss", "manager", "head coach", "coach"]
COACH_VERBS = [" says", " said", " admits", " confirms", " reveals", " insists", " warns", " hints", " provides",
               " updates", " responds", " backs", " defends", " rules out", " explains", " delivers"]


def is_presser(title):
    t = " " + title.lower()
    if any(w in t for w in PRESSER_WORDS):
        return True
    return any(w in t for w in COACH_WORDS) and any(v in t for v in COACH_VERBS)


def _clean_html(t):
    import html as _h
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    return _h.unescape(t).strip()


def fetch_tg_channel(chan):
    req = urllib.request.Request("https://t.me/s/" + chan, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    page = raw.decode("utf-8", "replace")
    out = []
    for blk in page.split('class="tgme_widget_message_wrap')[1:]:
        m = re.search(r'data-post="([^"]+)"', blk)
        tx = re.search(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', blk, re.S)
        tm = re.search(r'<time[^>]*datetime="([^"]+)"', blk)
        if not (m and tx):
            continue
        text = _clean_html(tx.group(1))
        text = re.sub(r"\s*—\s*Fabrizio Romano.*$", "", text, flags=re.S).strip()
        text = re.sub(r"https?://\S+", "", text).strip()
        pub = None
        if tm:
            try:
                pub = datetime.fromisoformat(tm.group(1)).timestamp()
            except Exception:
                pass
        if len(text) < 15:
            continue
        out.append({"title": text[:300], "link": "https://t.me/" + m.group(1), "guid": "tg:" + m.group(1),
                    "pub": pub, "desc": ""})
    return out


def _leak_match(title, desc):
    t = (title + " " + desc).lower()
    return any(w in t for w in LEAK_WORDS)


def poll_leaks(force=False):
    now = time.time()
    if not force and now - state.get("leak_last", 0) < LEAK_MINUTES * 60:
        return
    state["leak_last"] = now
    seen = state.setdefault("leak_seen", {})
    fseen = state.setdefault("feed_seen", {})
    q = state.setdefault("leak_queue", [])
    first_global = not state.get("leak_seeded")
    seeded_srcs = state.setdefault("src_seeded", [])
    sources = [(n, u, "rss", "pl") for n, u in LEAK_FEEDS] + [(n, u, "rss", sc) for n, u, sc in EXTRA_FEEDS] + \
              [(n, c, "tg", "pl") for n, c in LEAK_TG] + [(n, h, "bsky", "pl") for n, h in LEAK_BSKY]
    n_new = 0
    for name, ref, kind, scope in sources:
        first = first_global or (name + "|" + ref) not in seeded_srcs
        try:
            items = fetch_feed(ref) if kind == "rss" else fetch_bsky(ref) if kind == "bsky" else fetch_tg_channel(ref)
        except Exception as e:
            log("مصدر التسريبات %s: %s" % (name, e))
            continue
        if (name + "|" + ref) not in seeded_srcs:
            seeded_srcs.append(name + "|" + ref)       # مصدر جديد: أول مرة بنسجّل بس
        for it in items:
            k = _item_key(it)
            if it["guid"] in seen or k in seen:
                continue
            seen[it["guid"]] = now
            seen[k] = now
            try:
                _note_report(it, name, now)
            except Exception as e:
                log("تسجيل التقارير: %s" % e)
            if first:      # أول فحص بعد إعادة تشغيل: بنسجّل اللي موجود بس ومش بننشر (الحالة بتضيع في Render المجاني)
                continue
            if it["pub"] and now - it["pub"] > LEAK_MAX_AGE_H * 3600:
                continue
            if "/watch/video" in it["link"] or "/video/" in it["link"]:
                continue
            if not _in_scope(scope, it["title"], it["desc"]):
                continue
            n_new += 1
            coach = kind != "tg" and is_manager_story(it["title"])
            pr = kind != "tg" and (is_presser(it["title"]) or coach)
            tr = (kind == "tg" or is_transfer(it["title"])) and not pr
            general = kind != "tg" and not tr and not pr and not _leak_match(it["title"], it["desc"])
            if k in fseen or it["guid"] in fseen:      # الخبر العادي نزل قبل كده
                continue
            fseen[it["guid"]] = now
            fseen[k] = now
            if any(b in (it.get("src") or name).lower() for b in BLOCK_SRC):
                continue
            q.append({"title": it["title"], "link": it["link"], "source": it.get("src") or name, "pub": it["pub"] or now,
                      "author": it.get("author", ""), "tg": kind == "tg", "transfer": tr, "presser": pr,
                      "general": general,
                      "src_line": ("المصدر: %s على Bluesky (مش X)" % name) if kind == "bsky" else ""})
    log("فحص المصادر: %d خبر جديد دخل الطابور، الطابور دلوقتي %d" % (n_new, len(q)))
    state["leak_seeded"] = True
    for kk in [kk for kk, v in seen.items() if now - v > 7 * 86400]:
        del seen[kk]
    q.sort(key=lambda x: x["pub"])
    del q[:-120]
    save_state()


_pres_cache = {}
_SAYV = r"(said|says|told|admitted|insisted|added|revealed|explained|confirmed|stressed|warned|claimed)"


def _title_names(title):
    return {w.lower() for w in re.findall(r"[A-Z][\w'\u2019-]{2,}", title)}


def _speaker_in_title(par, title):
    """بيرجّع اسم المتكلم لو الفقرة فيها نسبة صريحة (X said / said X) والاسم ده موجود في عنوان التقرير، والعنوان فيه كلمة مدرب/boss/manager."""
    if not re.search(r"(?i)\b(boss|manager|head coach|coach)\b", title):
        return None
    names = _title_names(title)
    m = re.search(r"([A-Z][\w'\u2019-]{2,})\s+" + _SAYV + r"\b", par) or re.search(r"\b" + _SAYV + r"\s+([A-Z][\w'\u2019-]{2,})", par)
    if not m:
        return None
    nm = m.group(1) if m.re.pattern.startswith("([A-Z]") else m.group(2)
    return nm if nm.lower() in names else None


def presser_points(link, title, maxn=3):
    """بيرجع (النوع، [فقرات]). النوع 'manager' = فقرات فيها نسبة صريحة لاسم موجود في عنوان التقرير (ومعاه كلمة مدرب).
    'excerpt' = مقتطف محايد من التقرير (مش كلام المدير). فاضي لو النص مش متاح."""
    key = (link, title)
    if key in _pres_cache:
        return _pres_cache[key]
    res = ("none", [])
    try:
        import html as _h
        req = urllib.request.Request(link, headers=UA)
        with urllib.request.urlopen(req, timeout=15) as r:
            raw = r.read(900000)
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        page = raw.decode("utf-8", "replace")
        page = re.sub(r"(?is)<(script|style|nav|footer|aside)[^>]*>.*?</\1>", "", page)
        pars = []
        for p_ in re.findall(r"(?is)<p[^>]*>(.*?)</p>", page):
            p_ = re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", "", p_))).strip()
            if len(p_) < 70 or re.search(r"(?i)^(published|updated)|cookie|subscribe|sign up|newsletter|round-?up|briefing|click here|follow us|read more|privacy notice|emailed about|copyright|search for|sidebar|advertis", p_):
                continue
            if len(p_) > 230:
                cut = [m.end() for m in re.finditer("[.!?\u201d\"]\\s", p_[:230])]
                p_ = p_[:cut[-1]].strip() if cut else p_[:227].rstrip() + "\u2026"
            pars.append(p_)
        said = []
        for p_ in pars:
            if re.search("[\u201c\"\u2018']", p_):
                sp = _speaker_in_title(p_, title)
                if sp:
                    said.append((sp, p_))
        if said:
            res = ("manager", said[:maxn])
        elif pars:
            res = ("excerpt", [("", pars[0])])
    except Exception as e:
        log("نص التقرير (%s): %s" % (link[:60], e))
    _pres_cache[key] = res
    if len(_pres_cache) > 60:
        _pres_cache.pop(next(iter(_pres_cache)))
    return res


def presser_body(item):
    kind, pts = presser_points(item["link"], item["title"])
    if kind == "none":
        return "⚠️ نص التقرير مش متاح للبوت، فده العنوان بس، مش ملخص لكلام المدير."
    if kind == "excerpt":
        lines = ["📄 مقتطف من التقرير (مش كلام المدير ولا ملخص مؤتمر، البوت ماقدرش يحدد كلام منسوب للمدير بوضوح):"]
    else:
        who = pts[0][0]
        lines = ["📝 كلام منسوب صراحة لـ%s في نص التقرير (اسمه ظاهر في عنوان الخبر والعنوان بيوصفه مدرب، مش مؤتمر مسجل):" % who]
    for sp, p_ in pts:
        a_ = translate_ar(p_)
        lines.append("• " + (a_ if a_ else p_))
        if a_:
            lines.append("   🇬🇧 " + p_)
    return "\n".join(lines)


def leak_text(item):
    ar = translate_ar(item["title"])
    if item.get("transfer"):
        done = transfer_status(item["title"]) == "done"
        head = "🔁 انتقالات · " + ("✅ خبر مؤكد/قريب من التأكيد" if done else "🗞️ إشاعة")
        if item.get("tg"):
            head += " · فابريزيو"
        if ar:
            return "%s\n%s\n🌐 ترجمة آلية، وممكن تغلط في الأسماء\n🇬🇧 الأصل: %s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (
                head, ar, item["title"], item["link"], item["source"])
        return "%s\n%s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (head, item["title"], item["link"], item["source"])
    if item.get("presser"):
        head = "🎙️ المدير الفني (من تقرير صحفي، مش المؤتمر نفسه)"
        body_ = presser_body(item)
        if ar:
            return "%s\n%s\n🌐 ترجمة آلية، وممكن تغلط\n🇬🇧 الأصل: %s\n%s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (
                head, ar, item["title"], body_, item["link"], item["source"])
        return "%s\n%s\n%s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (head, item["title"], body_, item["link"], item["source"])
    head = "🕵️ تسريب" if not item.get("tg") else "🕵️ من فابريزيو"
    if ar:
        return "%s (مش مؤكد)\n%s\n🌐 ترجمة آلية، وممكن تغلط في الأسماء\n🇬🇧 الأصل: %s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (
            head, ar, item["title"], item["link"], item["source"])
    return "%s (مش مؤكد)\n%s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (head, item["title"], item["link"], item["source"])


def send_leaks(limit=15):
    q = state.get("leak_queue")
    sent = 0
    while q and sent < limit:
        item = q.pop(0)
        send_item(leak_text(item), item["title"], bool(item.get("transfer")))
        note_recent(item["title"], item["link"], item["source"], item.get("transfer"))
        state["leak_last_sent"] = time.time()
        if not item.get("transfer"):
            state.setdefault("leak_recent", []).append({"title": item["title"], "link": item["link"],
                                                        "source": item["source"], "t": time.time()})
            del state["leak_recent"][:-40]
        sent += 1
    if sent:
        save_state()


def leak_digest(bs, gw):
    lines = ["🕵️ فقرة التسريبات قبل ديدلاين الجولة %d بساعتين" % gw]
    teams = _next_gw_teams(gw)
    flagged = []
    for el in bs["elements"]:
        if teams and el["team"] not in teams:
            continue
        ch = el.get("chance_of_playing_next_round")
        news = (el.get("news") or "").strip()
        if not news or "joined" in news.lower() or "departed" in news.lower():
            continue
        if el.get("status") == "a" and (ch is None or ch >= 100):
            continue
        try:
            own = float(el.get("selected_by_percent") or 0)
        except ValueError:
            own = 0
        if own >= 1.0:
            flagged.append((own, el))
    flagged.sort(key=lambda x: -x[0])
    if flagged:
        lines.append("")
        lines.append("🩺 من FPL الرسمي (لاعيبة مملوكة ومعاهم خبر):")
        for own, el in flagged[:10]:
            ch = el.get("chance_of_playing_next_round")
            extra = (" · %d%%" % ch) if ch is not None else ""
            lines.append("• %s (%s)%s: %s" % (el["web_name"], _tn(bs, el["team"]), extra, el.get("news")))
    recent = [r for r in state.get("leak_recent", []) if time.time() - r["t"] < 24 * 3600]
    if recent:
        lines.append("")
        lines.append("📰 مصادر خارجية (ثانوي، مش من FPL) · آخر تسريبات الصحف بالعربي (مش مؤكدة):")
        for r in recent[-8:]:
            ar = ar_or_none(r["title"])
            if ar:
                lines.append("• %s (%s)" % (ar[:140], src_ar(r.get("source", ""))))
    if not flagged and not recent:
        lines.append("مفيش تسريبات أو إصابات جديدة لحد دلوقتي. هبعتلك أي جديد أول بأول.")
    lines.append("")
    lines.append("ℹ️ ده تجميع من مصادر منشورة، مش مؤكد. هنزل أي تسريب جديد أول بأول حتى لو الماتشات بدأت.")
    return "\n".join(lines)


def poll_leak_digest():
    try:
        bs = fpl_bootstrap()
        if not bs:
            return
        _, nxt = _fpl_events(bs)
        if not nxt or not nxt.get("deadline_time"):
            return
        gw = nxt["id"]
        dl = datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00"))
        left = (dl - datetime.now(timezone.utc)).total_seconds()
        done = state.setdefault("leak_digest", {})
        if 0 < left <= 2 * 3600 + 120 and not done.get(str(gw)):
            done[str(gw)] = True
            save_state()
            send(leak_digest(bs, gw))
    except Exception as e:
        log("مشكلة في ملخص التسريبات: %s" % e)


# ----------------------- أخبار بالعربي بس، جوه كارت، من غير روابط ولا نص إنجليزي -----------------------
SRC_AR = [("guardian", "الغارديان"), ("bbc", "بي بي سي سبورت"), ("sky", "سكاي سبورتس"),
          ("fantasy football scout", "فانتسي فوتبول سكاوت"), ("mirror", "ميرور"), ("independent", "الإندبندنت"),
          ("daily mail", "ديلي ميل"), ("manchester evening", "مانشستر إيفنينج نيوز"), ("standard", "إيفننج ستاندرد"),
          ("express", "إكسبريس"), ("talksport", "توك سبورت"), ("caughtoffside", "كوت أوفسايد")]


def src_ar(name):
    n = (name or "").lower()
    for k, v in SRC_AR:
        if k in n:
            return v
    return name or ""


def clean_author(a):
    """اسم الصحفي من حقل المؤلف في الـRSS (بس لو موجود فعلًا). مفيش تخمين.
    'James Robson (Evening Standard)' -> 'James Robson'؛ '(BBC Sport)' -> اسم الموقع مش صحفي، يترفض."""
    a = re.sub(r"\S+@\S+", "", (a or "").strip())
    a = re.sub(r"(?i)^by\s+", "", a).strip()
    out = re.sub(r"\([^)]*\)", "", a).strip(" ,;-")
    if not out:
        m = re.search(r"\(([^)]+)\)", a)
        out = (m.group(1) if m else a).strip(" ,;-")
    low = out.lower()
    if (not out or len(out) > 60 or re.search(r"(?i)(staff|editor|reporter|agency|pa media|press association|sport|news|media)", low)
            or any(k in low for k, _ in SRC_AR) or any(v == out for _, v in SRC_AR)):
        return ""
    return out


def _arabic_ratio(s):
    al = [c for c in s if c.isalpha()]
    return (sum(1 for c in al if "\u0600" <= c <= "\u06FF") / len(al)) if al else 0


def ar_or_none(text):
    if _arabic_ratio(text) >= 0.6:       # المصدر عربي أصلًا: بننشره زي ما هو من غير ترجمة
        return text
    ar = translate_ar(text)
    if ar and _arabic_ratio(ar) >= 0.6:
        return ar
    return None


PRESSURE_WORDS = ["sack", "axed", "fired", "under pressure", "on the brink", "dismissed", "job on the line",
                  "exit", "future of", "future in doubt"]
STRONG_TRANSFER = ["signs", "signed", "signing", "agrees", "agreed", "agree ", "bid", "medical", "here we go",
                   "done deal", "joins", "join ", "joined", "completes", "completed", "£", "€", "loan",
                   "release clause", "unveiled", "swoop", "move for", "target"]


def is_manager_story(title):
    """خبر عن وضع مدرب (ضغط/إقالة/مستقبل/عقد)، مش انتقال لاعيب. الإقالة بتكسب على كلمة انتقال،
    والعقد مع كلمة مدرب بيتعتبر خبر مدرب، وغير كده كلمة انتقال قوية بتكسب."""
    t = " " + title.lower()
    coach = re.search(r"\b(boss|manager|head coach|coach|gaffer)\b", t) is not None
    pressure = any(w in t for w in PRESSURE_WORDS)
    if pressure:
        return True
    if coach and any(w in t for w in ("contract", "extends", "new deal", "future", "sack", "exit")):
        return True
    strong = any(w in t for w in STRONG_TRANSFER)
    return bool(coach and not strong)


def card_news(tag, headline, quotes, source_line, author_line, code=None):
    img = _canvas(1080, 1080)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), tag, "b", 50, C_GREEN, "mm")
    _t(d, (540, 122), "مصدر خارجي (ثانوي) · مش من FPL", "r", 26, C_MUTE, "mm")
    img = _panel(img, (40, 170, 1040, 850), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    ph = _photo(code, (280, 360)) if code else None
    if ph:
        _paste(img, ph, (880, 380))
        xr, wid = 740, 660
    else:
        xr, wid = 1000, 940
    lines = _wrap(headline, "b", 52, wid, 5)
    y = 215
    for ln in lines:
        _t(d, (xr, y), ln, "b", 52, C_WHITE, "ra")
        y += 76
    y += 14
    shown = 0
    for sp, q in quotes[:3]:
        if y > 760:
            break
        txt = ("%s: «%s»" % (sp, q)) if sp else q
        for ln in _wrap(txt, "r", 34, wid + (0 if ph else 0), 3 if len(quotes) == 1 else 2):
            if y > 800:
                break
            _t(d, (xr, y), ln, "r", 34, C_MUTE, "ra")
            y += 48
        y += 10
        shown += 1
    img = _panel(img, (40, 875, 1040, 1020))
    d = ImageDraw.Draw(img)
    _t(d, (1010, 920), source_line, "b", 38, C_GREEN, "rm")
    if author_line:
        _t(d, (1010, 972), author_line, "r", 32, C_WHITE, "rm")
    _t(d, (70, 985), "ترجمة آلية", "r", 22, C_MUTE, "lm")
    return _png(img)


_gn_cache = {}


def gn_resolve(link):
    """بيحل لينك أخبار جوجل للينك المقال الأصلي (نفس اللي المتصفح بيعمله، من غير تسجيل دخول). None لو فشل."""
    if link in _gn_cache:
        return _gn_cache[link]
    out = None
    try:
        gid = link.split("/articles/")[1].split("?")[0]
        hd = {"User-Agent": "Mozilla/5.0"}
        page = urllib.request.urlopen(urllib.request.Request("https://news.google.com/rss/articles/" + gid, headers=hd), timeout=15).read().decode("utf-8", "replace")
        sig = re.search(r'data-n-a-sg="([^"]+)"', page)
        ts = re.search(r'data-n-a-ts="([^"]+)"', page)
        if sig and ts:
            req = ["Fbv4je", json.dumps(["garturlreq", [["X", "X", ["X", "X"], None, None, 1, 1, "US:en", None, 1, None, None, None, None, None, 0, 1],
                                                        "X", "X", 1, [1, 1, 1], 1, 1, None, 0, 0, None, 0], gid, int(ts.group(1)), sig.group(1)])]
            body = "f.req=" + urllib.parse.quote(json.dumps([[req]]))
            r = urllib.request.Request("https://news.google.com/_/DotsSplashUi/data/batchexecute", data=body.encode(),
                                       headers={**hd, "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"})
            res = urllib.request.urlopen(r, timeout=15).read().decode()
            m = re.search(r'garturlres\\",\\"(https?:[^"\\]+)', res)
            out = m.group(1) if m else None
    except Exception as e:
        log("فك لينك جوجل: %s" % e)
    _gn_cache[link] = out
    if len(_gn_cache) > 300:
        _gn_cache.clear()
    return out


def presser_quotes_ar(item):
    """(النوع، [(الاسم، النص بالعربي)]). 'manager' = فقرات منسوبة صراحة لاسم ظاهر في العنوان.
    'excerpt' = مقتطف محايد من أول التقرير (مش كلام المدير). 'none' = مفيش نص متاح/مترجم. مفيش إنجليزي أبدًا."""
    link = item["link"]
    if "news.google.com" in link:       # لينك جوجل بيتحل للمقال الأصلي (مرة واحدة)، ولو مفيش: العنوان بس
        link = gn_resolve(link)
        if not link:
            return ("none", [])
    kind, pts = presser_points(link, item["title"])
    if kind == "none":
        return ("none", [])
    out = []
    for sp, p_ in pts:
        a_ = ar_or_none(p_)
        if a_:
            out.append((sp, a_[:260]))
    return (kind, out) if out else ("none", [])


CLUB_ALIAS = {"albion": "Brighton", "seagulls": "Brighton", "hurzeler": "Brighton", "hürzeler": "Brighton",
              "maresca": "Man City", "pochettino": "Man United"}


def _club_ar(title):
    """النادي اللي اسمه (أو لقبه) أول حاجة ظاهرة في العنوان. فاضي لو مفيش."""
    t = title.lower()
    best = None
    for key, ar in TEAM_NAMES_AR.items():
        if len(key) >= 4 and "Al " not in key:
            i = t.find(key.lower())
            if i >= 0 and (best is None or i < best[0]):
                best = (i, ar)
    for al, club in CLUB_ALIAS.items():
        i = t.find(al)
        if i >= 0 and (best is None or i < best[0]):
            ar = next((v for k, v in TEAM_NAMES_AR.items() if club.lower() in k.lower()), "")
            if ar:
                best = (i, ar)
    return best[1] if best else ""


def _gw_hash():
    bs = fpl_cache.get("bs")
    if not bs:
        return 0
    cur, nxt = _fpl_events(bs)
    return (nxt or cur or {}).get("id", 0)


# ----------------------- مؤتمرات المدربين: محتوى حقيقي من نص مقروء (v50) -----------------------
CLUB_ALIASES = {  # اسم FPL -> (اسم البحث، كلمات تدل على النادي في العنوان)
    "Arsenal": ("Arsenal", ["arsenal", "arteta"]), "Aston Villa": ("Aston Villa", ["aston villa", "villa", "emery"]),
    "Bournemouth": ("Bournemouth", ["bournemouth", "cherries"]), "Brentford": ("Brentford", ["brentford", "bees"]),
    "Brighton": ("Brighton", ["brighton", "albion", "seagulls", "hurzeler", "hürzeler"]),
    "Chelsea": ("Chelsea", ["chelsea", "blues"]), "Coventry City": ("Coventry", ["coventry", "lampard"]),
    "Crystal Palace": ("Crystal Palace", ["crystal palace", "palace"]), "Everton": ("Everton", ["everton", "toffees"]),
    "Fulham": ("Fulham", ["fulham"]), "Hull City": ("Hull City", ["hull city", "hull", "tigers"]),
    "Ipswich Town": ("Ipswich", ["ipswich"]), "Leeds": ("Leeds United", ["leeds"]), "Liverpool": ("Liverpool", ["liverpool", "reds"]),
    "Man City": ("Manchester City", ["man city", "manchester city", "maresca"]),
    "Man Utd": ("Manchester United", ["man utd", "man united", "manchester united", "pochettino"]),
    "Newcastle": ("Newcastle United", ["newcastle", "magpies"]), "Nott'm Forest": ("Nottingham Forest", ["nottingham forest", "forest"]),
    "Spurs": ("Tottenham", ["tottenham", "spurs"]), "Sunderland": ("Sunderland", ["sunderland"]),
}
PN_OUT = ["ruled out", "out for", "out until", "sidelined", "long-term", "unavailable", "will miss", "to miss", "miss the",
          "misses", "absent", "surgery", "fracture", "torn", "ruptured", "out injured", "remain out", "still out", "injured"]
PN_DOUBT = ["doubt", "late fitness", "fitness test", "assess", "knock", "touch and go", "50-50", "waiting on", "uncertain",
            "concern", "day-to-day", "see how", "not sure", "illness", "unwell", "minor issue", "problem"]
PN_BACK = ["return", "back in training", "available", "fit again", "recovered", "boost", "back from", "comeback",
           "trained", "will be back", "expected back", "free from", "cleared", "ready to play", "back in contention", "fit "]
PN_SUSP = ["suspend", "suspension", "banned", "ban ", "red card"]
PN_OTHER = ["no new injur", "no fresh injur", "no injur", "squad", "selection", "rotation", "rest ", "rested", "training",
            "team news", "line-up", "lineup", "starting", "start "]
_pn_cache = {}
_pn_bad = ("cookie", "subscribe", "sign up", "newsletter", "advertis", "privacy", "follow us", "click here", "read more",
           "whatsapp", "copyright", "all rights reserved", "download the", "odds", "bet ", "sponsored", "terms and")


def _club_tid(title, bs):
    """(tid، اسم البحث بالإنجليزي) للنادي الأول الظاهر في العنوان، أو None."""
    t = title.lower()
    best = None
    for tm in bs["teams"]:
        al = CLUB_ALIASES.get(tm["name"])
        if not al:
            continue
        for w in al[1]:
            m = re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", t)
            if m and (best is None or m.start() < best[0]):
                best = (m.start(), tm["id"], al[0])
    return (best[1], best[2]) if best else None


def _read_sentences(url):
    """جمل نص المقال من الصفحة نفسها (فقرات + JSON-LD). بترجع (عنوان الصفحة، [جمل]) أو (None، [])."""
    import html as _h
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
                                               "Accept-Language": "en-GB,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=15) as r:
        raw = r.read(1200000)
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    page = raw.decode("utf-8", "replace")
    mt = re.search(r'(?is)<meta[^>]+property="og:title"[^>]+content="([^"]*)"', page) or re.search(r"(?is)<title[^>]*>(.*?)</title>", page)
    title = _h.unescape(mt.group(1)).strip() if mt else ""
    chunks = []
    for m in re.finditer(r'"articleBody"\s*:\s*"((?:[^"\\]|\\.)*)"', page):
        try:
            chunks.append(json.loads('"' + m.group(1) + '"'))
        except Exception:
            pass
    body = re.sub(r"(?is)<(script|style|nav|footer|aside|header)[^>]*>.*?</\1>", "", page)
    for p_ in re.findall(r"(?is)<(?:p|li)[^>]*>(.*?)</(?:p|li)>", body):
        chunks.append(re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", "", p_))).strip())
    sents, seen = [], set()
    for ch in chunks:
        for sn in re.split(r"(?<=[.!?\u201d\"])\s+(?=[A-Z\u2018\u201c\"'])", ch):
            sn = sn.strip()
            if 35 <= len(sn) <= 300 and sn.lower() not in seen and not any(b in sn.lower() for b in _pn_bad):
                seen.add(sn.lower())
                sents.append(sn)
    return title, sents


_JUNK = ("modal", "deactivate", "piano", "get involved", "stream", "commentary", "highlights", "tickets", "kick-off", "kick off",
         "comments", "newsletter", "podcast", "quiz", "vote", "poll", "odds", "prediction", "predicted", "how to watch", "tv channel")


def _club_names(bs, tid):
    """أسماء عائلة لاعيبة النادي (من FPL) واللاعيبة اللي في الأندية التانية. بنستخدمهم نتأكد إن الجملة عن النادي ده."""
    mine, others = set(), set()
    for el in bs["elements"]:
        for nm in {_norm(el["second_name"]).strip(), _norm(el["web_name"]).strip()}:
            if len(nm) >= 4 and " " not in nm and nm.isalpha() and nm not in STOP_SHORT:
                (mine if el["team"] == tid else others).add(nm)
    others -= mine
    return mine, others


def _sent_ok(sn, mine, others, club_words):
    low = sn.lower()
    if any(j in low for j in _JUNK) or not sn.rstrip('"\u201d').endswith((".", "!", "?")):
        return False
    words = set(re.findall(r"[a-z]+", _norm(sn)))
    if not (words & mine or any(re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low) for w in club_words)):
        return False
    return True


def _pn_cat(sn):
    t = " " + sn.lower() + " "
    for cat, words in (("susp", PN_SUSP), ("out", PN_OUT), ("doubt", PN_DOUBT), ("back", PN_BACK), ("other", PN_OTHER)):
        if any(w in t for w in words):
            return cat
    return None


def presser_content(item, tid, club_en):
    """بيدور على نص مقروء لمؤتمر النادي: لينك الخبر نفسه، وبعدين مقالات تانية من أخبار جوجل عن نفس النادي.
    بيرجع {"pts": {فئة: [(جملة، مصدر)]}، "srcs": [أسماء]} أو None لو مفيش محتوى حقيقي. مفيش اختراع: الجمل من نصوص المقالات بس."""
    hit = _pn_cache.get(tid)
    if hit and time.time() - hit[0] < (1500 if hit[1] else 600):
        return hit[1]
    cands = [(item["link"], item.get("source", ""))]
    for q in ("%s+press+conference+team+news+when:1d" % club_en.replace(" ", "+"),
              "%s+injury+news+boss+says+when:1d" % club_en.replace(" ", "+"),
              "%s+team+news+ahead+of+when:1d" % club_en.replace(" ", "+")):
        try:
            for it in fetch_feed(_GN % q)[:8]:
                if it.get("pub") and time.time() - it["pub"] > 30 * 3600:
                    continue
                cands.append((it["link"], it.get("src") or "?"))
        except Exception as e:
            log("بحث مؤتمر %s: %s" % (club_en, e))
    cl = [w.lower() for w in CLUB_ALIASES.get(next((t["name"] for t in fpl_cache["bs"]["teams"] if t["id"] == tid), ""), ("", [club_en.lower()]))[1]]
    bs_ = fpl_cache["bs"]
    pts, srcs, tried, seen_l = {}, [], 0, set()
    for link, src in cands:
        if tried >= 16:
            break
        if any(b in src.lower() for b in BLOCK_SRC):
            continue
        real = link
        if "news.google.com" in link:
            time.sleep(0.6)
            real = gn_resolve(link)
        if not real or real in seen_l:
            continue
        seen_l.add(real)
        tried += 1
        try:
            title, sents = _read_sentences(real)
        except Exception as e:
            log("نص مؤتمر %s (%s): %s" % (club_en, src, str(e)[:60]))
            continue
        tl = (title or "").lower()
        if not any(w in tl for w in cl) and real != item["link"]:
            continue                        # المقال مش عن النادي ده
        if len([c for c in CLUB_ALIASES.values() if any(w in tl for w in c[1])]) >= 3:
            continue                        # ملخص عام لفرق كتير
        got = 0
        mine, others = _club_names(bs_, tid)
        for sn in sents:
            if not _sent_ok(sn, mine, others, cl):
                continue
            cat = _pn_cat(sn)
            if cat and (cat != "other" or any(w in sn.lower() for w in ("said", "says", "boss", "manager", "told", "added", "confirmed", "update"))):
                if cat == "back" and not any(w in sn.lower() for w in ("return", "back", "available", "fit", "recover", "boost", "cleared", "ready", "trained", "training")):
                    continue
                if sum(len(v) for v in pts.values()) < 12 and not any(sn.lower() == x[0].lower() for v in pts.values() for x in v):
                    pts.setdefault(cat, []).append((sn, src))
                    got += 1
        if got and src not in srcs:
            srcs.append(src)
        if sum(len(v) for v in pts.values()) >= 6 and len(srcs) >= 1:
            break
    res = {"pts": pts, "srcs": srcs} if pts else None
    _pn_cache[tid] = (time.time(), res)
    log("محتوى مؤتمر %s: %d جملة من %d مصدر (جربت %d)" % (club_en, sum(len(v) for v in pts.values()), len(srcs), tried))
    return res


# ----------------------- مؤتمر بشكل حالة لاعيبة: سطر لكل لاعيب (v50) -----------------------
_BODY_AR = [("hamstring", "عضلة خلفية"), ("ankle", "الكاحل"), ("knee", "الركبة"), ("thigh", "الفخذ"), ("hip", "الورك"),
            ("calf", "السمانة"), ("groin", "أسفل البطن"), ("foot", "القدم"), ("shoulder", "الكتف"), ("hernia", "فتق"),
            ("back problem", "الظهر"), ("back injury", "الظهر"), ("muscle", "عضلة"), ("fracture", "كسر"), ("broken", "كسر"),
            ("surgery", "جراحة"), ("concussion", "ارتجاج"), ("illness", "مرض"), ("unwell", "مرض"), ("knock", "كدمة"),
            ("hip", "الورك")]


def _sent_status(sn):
    """(حالة، سبب قصير): out / doubt / back، من جملة واحدة. بيتعامل مع الرجوع من الإيقاف (= متاح مش موقوف)."""
    t = " " + sn.lower() + " "
    reason = next((ar for en, ar in _BODY_AR if en in t), "")
    susp = any(w in t for w in ("suspen", "banned", "red card", "yellow cards", "dismissal", "sent off"))
    if susp and reason == "":
        reason = "إيقاف"
    neg = any(w in t for w in ("not be available", "won't be available", "unavailable", "ruled out", "remain out", "still out",
                               "will miss", "to miss", "misses", "missing", "sidelined", "absentee", "out for", "out until",
                               "will be without", "without ", "yet to feature", "still remains", "remains sidelined"))
    served = any(w in t for w in ("served", "available again", "available after", "returns from", "back from suspension",
                                  "completed his suspension", "has become available", "become available", "now available",
                                  "will be available", "is available", "are available", "back available", "available for"))
    ret = any(w in t for w in ("return", "back in training", "fit again", "recovered", "cleared", "comeback", "trained",
                               "ready to play", "back in contention", "boost", "back for", "will be back", "welcome back",
                               "has returned", "returned to"))
    doubt = any(w in t for w in ("doubt", "assess", "late fitness", "fitness test", "touch and go", "50-50", "uncertain",
                                 "minor", "concern", "knock", "waiting on", "see how", "problem", "unwell", "illness"))
    if any(w in t for w in ("whether", "yet to confirm", "not confirmed", "had not confirmed", "a doubt", "as a doubt",
                            "uncertain", "unsure")) and "ruled out" not in t:
        return "doubt", reason
    if susp and served and not neg:
        return "back", ""
    if neg and not (served and not ("not be available" in t or "unavailable" in t or "ruled out" in t)):
        return "out", reason
    if served:
        return "back", ""
    if doubt:
        return "doubt", reason
    if ret:
        if "closer to" in t or "approaching" in t or "near" in t:
            return "doubt", reason
        return "back", ""
    if susp:
        return "out", reason or "إيقاف"
    return None, ""


def presser_status_rows(bs, tid, res):
    """[(حالة، اسم اللاعيب، سبب)] من جمل المقالات (اللاعيب لازم يكون في فريق FPL للنادي) + FPL الرسمي للناقص. + سطر 'مفيش إصابات جديدة' لو اتقال."""
    els = {}
    for el in bs["elements"]:
        if el["team"] == tid:
            for nm in {_norm(el["second_name"]).strip(), _norm(el["web_name"]).strip()}:
                if len(nm) >= 4 and " " not in nm and nm.isalpha() and nm not in STOP_SHORT:
                    els.setdefault(nm, []).append(el)
    found, noinj = {}, False
    for cat_sents in res["pts"].values():
        for sn, src in cat_sents:
            low = sn.lower()
            if any(w in low for w in ("no new injur", "no fresh injur", "no injury concern", "no new injury", "no injuries")):
                noinj = True
            st, why = _sent_status(sn)
            if not st:
                continue
            words = set(re.findall(r"[a-z]+", _norm(sn)))
            hit = {es[0]["id"]: es[0] for nm, es in words and els.items() if nm in words and len(es) == 1}
            if not hit or len(hit) > 2:
                continue
            for pid, el in hit.items():
                prev = found.get(pid)
                if prev and prev[0] != st:
                    prev[3] = True           # تضارب بين جملتين: FPL يحسم
                elif not prev:
                    found[pid] = [st, why, src, False, el]
    rows = []
    fplst = {"i": "out", "s": "out", "u": "out", "d": "doubt"}
    for pid, (st, why, src, conflict, el) in found.items():
        if conflict or (el.get("status") in fplst and st == "back" and (el.get("chance_of_playing_next_round") or 0) < 100 and False):
            f = fplst.get(el.get("status"))
            st = f or ("back" if el.get("status") == "a" else st)
        rows.append((st, el, why))
    seen = {el["id"] for _, el, _ in rows}
    for el in bs["elements"]:       # FPL الرسمي: لاعيبة النادي المصابين/المشكوك فيهم واللي المقالات ما ذكرتهمش
        if el["team"] == tid and el["id"] not in seen and el.get("status") in fplst and (el.get("news") or "").strip() \
                and float(el.get("selected_by_percent") or 0) >= 1.0:
            low = el["news"].lower()
            why = next((ar for en, ar in _BODY_AR if en in low), "") or ("إيقاف" if "suspen" in low else "")
            rows.append((fplst[el["status"]], el, why))
    order = {"out": 0, "doubt": 1, "back": 2}
    rows.sort(key=lambda r: (order[r[0]], -float(r[1].get("selected_by_percent") or 0)))
    return rows[:12], noinj



def _name_ar(el):
    """اسم عربي من القاموس (PLAYER_AR)؛ لو مش موجود بنكتب اسم اللاعيب بالإنجليزي زي ما FPL كاتبه (من غير ترجمة آلية عشان ما نغلطش في الاسم)."""
    return PLAYER_AR.get(el["web_name"]) or el["web_name"]


_PN_CACHE = {}


def card_status(title, sub, rows, note, source_line):
    """سطر لكل لاعيب: أيقونة حالة (❌ ⚠️ ✅ مرسومة) + الاسم + سبب قصير. زي كروت مؤتمرات القناة."""
    from PIL import ImageDraw
    n = max(len(rows), 1)
    rh = 84
    H = max(760, 250 + n * rh + (90 if note else 0) + 170)
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), title, "b", _fit(title, "b", 56, 980, 32), C_GREEN, "mm")
    if sub:
        _t(d, (540, 126), sub, "r", 28, C_MUTE, "mm")
    img = _panel(img, (40, 170, 1040, H - 150), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    y = 215
    for st, name, why in rows:
        cx, cy = 985, y + 30
        if st == "out":
            d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(235, 60, 60))
            d.line((cx - 12, cy - 12, cx + 12, cy + 12), fill=(255, 255, 255), width=8)
            d.line((cx - 12, cy + 12, cx + 12, cy - 12), fill=(255, 255, 255), width=8)
        elif st == "doubt":
            d.polygon([(cx, cy - 28), (cx + 30, cy + 24), (cx - 30, cy + 24)], fill=(255, 195, 40))
            d.rectangle((cx - 3, cy - 10, cx + 3, cy + 6), fill=(60, 40, 0))
            d.ellipse((cx - 4, cy + 10, cx + 4, cy + 18), fill=(60, 40, 0))
        else:
            d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(0, 200, 110))
            d.line((cx - 13, cy + 1, cx - 3, cy + 12), fill=(255, 255, 255), width=8)
            d.line((cx - 3, cy + 12, cx + 14, cy - 11), fill=(255, 255, 255), width=8)
        txt = "\u200f" + (name + (" (%s)" % why if why else ""))
        _t(d, (925, cy), txt, "b", _fit(txt, "b", 44, 860, 28), C_WHITE, "rm")
        y += rh
    if note:
        _t(d, (985, y + 30), "\u200f" + note, "r", 36, C_MUTE, "rm")
    img = _panel(img, (40, H - 130, 1040, H - 30))
    d = ImageDraw.Draw(img)
    _t(d, (1010, H - 95), source_line, "b", _fit(source_line, "b", 34, 940, 22), C_GREEN, "rm")
    _t(d, (1010, H - 55), "مصدر خارجي · الحالة من تقارير الصحف وFPL الرسمي", "r", 22, C_MUTE, "rm")
    return _png(img)


def publish_presser(item):
    """False = مفيش محتوى حقيقي لسه (هيتعاد بعدين)؛ مابينزلش كارت فاضي ولا عنوان لوحده."""
    bs = fpl_cache.get("bs")
    if not bs:
        return False
    if item.get("club_tid"):
        ct = (item["club_tid"], CLUB_ALIASES[next(t2["name"] for t2 in bs["teams"] if t2["id"] == item["club_tid"])][0])
    else:
        ct = _club_tid(item["title"], bs)
    if not ct:
        return False
    tid, club_en = ct
    res = presser_content(item, tid, club_en)
    if not res:
        return False
    prow, noinj = presser_status_rows(bs, tid, res)
    if not prow and not noinj:
        return False                       # مفيش حالة لاعيب مؤكدة من مصدر مقروء: ما ننزلش كارت فاضي
    club_ar = _tn(bs, tid)
    icon = {"out": "❌", "doubt": "⚠️", "back": "✅"}
    rows = [(st, _name_ar(el), why) for st, el, why in prow]
    # ما نكررش كارت نفس النادي النهارده: ننزل بس لو فيه لاعيب/حالة جديدة عن اللي نزل قبل كده
    sigd = state.setdefault("presser_sig", {})
    today_k = cairo_day()
    for k_ in [k_ for k_ in sigd if k_ != today_k]:
        del sigd[k_]
    done_sigs = set(sigd.setdefault(today_k, {}).get(str(tid), []))
    new_sigs = {"%s:%s" % (el["id"], st) for st, el, _w in prow}
    if new_sigs and new_sigs <= done_sigs:
        log("مؤتمر %s: نزل قبل كده النهارده، بتخطاه" % club_en)
        return True
    sigd[today_k][str(tid)] = sorted(done_sigs | new_sigs)
    # "جاهزية باقي اللاعبين": بس لو 1-2 غايبين/مشكوك فيهم، والمصدر قال إن الباقي جاهز أو FPL مفيهوش حد تاني متعلّم
    n_bad = sum(1 for r in rows if r[0] != "back")
    shown = {el["id"] for _st, el, _w in prow}
    _PH = ("rest of the squad", "rest of the team", "everyone else", "all other players", "other players are fit",
           "otherwise fully fit", "otherwise a full", "full-strength", "full strength", "no other injur", "no other absen",
           "no further injur", "no new injur", "no fresh injur", "everybody else", "remaining players are fit", "rest are fit")
    src_says = any(w in sn.lower() for cat in res["pts"].values() for sn, _src in cat for w in _PH)
    fpl_clear = not any(el["team"] == tid and el.get("status") in ("i", "s", "d") and el["id"] not in shown for el in bs["elements"])
    if 1 <= n_bad <= 2 and (src_says or fpl_clear):
        rows.append(("back", "جاهزية باقي الفريق" if all(r[0] == "out" for r in rows) else "جاهزية باقي اللاعبين", ""))
        noinj = False
    note = "مفيش إصابات جديدة حسب المدرب" if (noinj and not any(r[0] == "out" for r in rows)) else ("لا إصابات جديدة أُعلنت" if noinj else "")
    gw = _gw_hash()
    srcs = "الصحيفة: " + "، ".join(src_ar(x) for x in res["srcs"][:3])
    tag = ("#مؤتمرات_الجولة_%d" % gw) if gw else ""
    cap = "🎩 مؤتمر %s\n%s\n%s" % (club_ar, srcs, tag)
    full = "🎩 مؤتمر %s (مصدر خارجي، مش FPL)\n" % club_ar + "\n".join("%s %s%s" % (icon[st], nm, (" (%s)" % w) if w else "") for st, nm, w in rows)
    if note:
        full += "\n" + note
    full += "\n📰 " + srcs + "\n" + tag
    sub = ("الجولة %d" % gw) if gw else ""
    send_detail_card(cap, full, lambda: card_status("مؤتمر %s" % club_ar, sub, rows, note, srcs))
    return True


def publish_news(item, tag, tag_emoji, transfer=False, coach=False):
    """بينزل الخبر كارت بالعربي. False = الترجمة فشلت (يتعاد بعدين). مفيش رابط ولا إنجليزي في الجروب."""
    if coach and item.get("presser") and (item.get("presser_only") or not is_manager_story(item["title"])):
        return publish_presser(item)      # مؤتمر حقيقي: لازم محتوى مقروء، مفيش عنوان لوحده
    ar = ar_or_none(item["title"])
    if not ar:
        return False
    quotes = []
    if coach:
        mode, quotes = presser_quotes_ar(item)
        if mode == "excerpt":
            quotes = [("", "مقتطف من التقرير (مش كلام المدير): " + quotes[0][1])]
    code = None
    if not coach:
        try:
            m = match_player(item["title"])
            code = m[1] if m else None
        except Exception as e:
            log("مطابقة اللاعيب: %s" % e)
    if item.get("src_line"):
        source_line, author_line = item["src_line"], ""
    elif item.get("tg"):
        source_line, author_line = "المصدر: قناة فابريزيو رومانو الرسمية على تليجرام", ""
    else:
        source_line = "الصحيفة: %s" % src_ar(item.get("source", ""))
        au = clean_author(item.get("author", ""))
        author_line = ("الصحفي: %s" % au) if au else ""
    hashtag = ""
    if coach:
        club = _club_ar(item["title"])
        if club:
            tag = "مؤتمر %s" % club
        gw = _gw_hash()
        hashtag = ("\n#مؤتمرات_الجولة_%d" % gw) if gw else ""
    cap = "%s %s (مصدر خارجي، مش FPL)\n%s" % (tag_emoji, tag, ar)
    for sp, q in quotes:
        cap += "\n• " + (("%s: «%s»" % (sp, q)) if sp else q)
    cap += "\n📰 " + source_line + ((" · " + author_line) if author_line else "") + hashtag
    send_with_card(cap, lambda: card_news(tag, ar, quotes, source_line, author_line, code))
    return True


def _due(item):
    return item.get("retry_at", 0) <= time.time()


def _retry_later(item):
    item["tries"] = item.get("tries", 0) + 1
    item["retry_at"] = time.time() + 300 * min(item["tries"], 3)
    if item["tries"] >= (14 if item.get("presser") else 8):
        log("خبر اتشال بعد 8 محاولات ترجمة: [%s] %s" % (item.get("source", ""), item.get("title", "")[:80]))
        return False
    return True


def leak_tag(item):
    if item.get("transfer"):
        done = transfer_status(item["title"]) == "done"
        return ("انتقالات · خبر (بحسب المصدر)" if done else "انتقالات · إشاعة"), "🔁"
    if item.get("presser"):
        return "المدرب", "🎩"
    if item.get("general"):
        return "خبر", "📰"
    if any(w in item["title"].lower() for w in INJ_WORDS):
        return "عاجل · تسريب (مش مؤكد)", "🚨"
    return "تسريب (مش مؤكد)", "🕵️"


def feed_tag(kind):
    return {"rumour": ("انتقالات · إشاعة", "🔁"), "done": ("انتقالات · خبر (بحسب المصدر)", "🔁"),
            "team": ("أخبار نادي", "🧢"), "news": ("خبر", "📰"), "coach": ("المدرب", "🎩")}.get(kind, ("خبر", "📰"))


def publish_feed_item(item):
    tag, em = feed_tag(item["kind"])
    ok = publish_news(item, tag, em, coach=(item["kind"] == "coach"))
    if ok:
        note_recent(item["title"], item["link"], item["source"], item["kind"] in ("rumour", "done"))
    return ok


def send_leaks(limit=15):
    q = state.get("leak_queue")
    sent = 0
    if not q:
        return 0
    for _ in range(len(q)):
        if sent >= limit:
            break
        idx = next((i for i, it in enumerate(q) if _due(it)), None)
        if idx is None:
            break
        item = q.pop(idx)
        tag, em = leak_tag(item)
        _pm = _mute["on"]
        if item.get("backfill"):
            _mute["on"] = False          # استرجاع مؤتمرات النهارده: بينزل حتى في نافذة الكتم بعد التشغيل
        try:
            ok = publish_news(item, tag, em, coach=bool(item.get("presser")))
        finally:
            _mute["on"] = _pm
        if not ok:
            if _retry_later(item):
                q.append(item)
            else:
                pass
            continue
        note_recent(item["title"], item["link"], item["source"], item.get("transfer"))
        state["leak_last_sent"] = time.time()
        if not item.get("transfer"):
            state.setdefault("leak_recent", []).append({"title": item["title"], "link": item["link"],
                                                        "source": item["source"], "t": time.time()})
            del state["leak_recent"][:-40]
        sent += 1
    save_state()
    return sent


SET_PIECE_CATS = [("ركلات الجزاء", "🎯", 0), ("الركنيات", "🚩", 1), ("الضربات الحرة المباشرة", "⚡", 2)]

# تعريب ثابت لأسماء منفذي الضربات الثابتة المعروفين؛ أي اسم مش موجود بيظهر زي ما هو في FPL (إنجليزي)
PLAYER_AR = {
    "Kroupi.Jr": "كروبي", "Tavernier": "تافرنييه", "Thiago": "تياجو", "Jensen": "ينسن",
    "Lewis-Potter": "لويس-بوتر", "Rudoni": "رودوني", "Mateta": "ماتيتا", "Yeremy": "يريمي",
    "Muniz": "مونيز", "Iwobi": "إيووبي", "McBurnie": "ماكبيرني", "Belloumi": "بلومي",
    "Clarke": "كلارك", "Lukić": "لوكيتش", "Enciso": "إنسيسو", "Calvert-Lewin": "كالفرت-لوين",
    "Stach": "شتاخ", "Haaland": "هالاند", "Cherki": "شركي", "B.Fernandes": "برونو فرنانديز",
    "Gibbs-White": "جيبس-وايت", "McAtee": "مكاتي", "Solanke": "سولانكي", "Pedro Porro": "بيدرو بورو",
    "Saka": "ساكا", "Rice": "رايس", "McGinn": "مكجين", "Barry": "باري", "Garner": "جارنر",
    "Groß": "جروس", "Palmer": "بالمر", "Henderson": "هندرسون", "James": "جيمس",
    "Szoboszlai": "سوبوسلاي", "Barnes": "بارنز", "Hall": "هول", "Xhaka": "جاكا", "E.Le Fée": "لو في",
}
PLAYER_AR.update({
    "Jacquet": "جاكيه",
    "Raya": "رايا", "Gabriel": "غابرييل", "J.Timber": "تيمبر", "Calafiori": "كالافيوري", "White": "وايت", "Mosquera": "موسكيرا",
    "Eze": "إيزي", "Ødegaard": "أوديجارد", "Gyökeres": "يوكيريس", "Havertz": "هافرتز", "Konsa": "كونسا", "Watkins": "واتكينز",
    "N.Jackson": "نيكولاس جاكسون", "Forster": "فورستر", "Dunk": "دانك", "Vuskovic": "فوسكوفيتش", "Rogers": "روجرز",
    "Caicedo": "كايسيدو", "João Pedro": "جواو بيدرو", "Pickford": "بيكفورد", "Branthwaite": "برانثويت", "Mykolenko": "ميكولينكو",
    "Dewsbury-Hall": "ديوسبري-هول", "Leno": "ليينو", "Robinson": "روبنسون", "Bassey": "باسي", "Castagne": "كاستاني",
    "Mendy": "ميندي", "Diop": "ديوب", "Wilson": "ويلسون", "Bogle": "بوجل", "Okafor": "أوكافور", "A.Becker": "أليسون بيكر",
    "Virgil": "فان ديك", "Frimpong": "فريمبونج", "Kerkez": "كيركيز", "Wirtz": "فيرتز", "Gakpo": "جاكبو", "Mac Allister": "ماك أليستر",
    "Isak": "إيزاك", "Araujo": "أراوخو", "Enzo": "إنزو", "Ndiaye": "ندياي", "Donnarumma": "دوناروما", "Guéhi": "جويهي",
    "Gvardiol": "جفارديول", "Semenyo": "سيمينيو", "Foden": "فودين", "Doku": "دوكو", "Anderson": "أندرسون", "Tielemans": "تيليمانس",
    "Dalot": "دالوت", "Maguire": "ماجواير", "Shaw": "شو", "Mbeumo": "مبيومو", "Cunha": "كونيا", "Mainoo": "مينو",
    "Thiaw": "ثياو", "Wissa": "ويسا", "Delap": "ديلاب", "Muñoz": "مونيوز", "Murillo": "موريلو", "Yates": "يايتس",
    "Igor Jesus": "إيجور جيسوس", "Van Hecke": "فان هيكي", "Marmoush": "مرموش", "Tonali": "تونالي", "Dubravka": "دوبرافكا",
    "Senesi": "سينيسي", "Robertson": "روبرتسون", "Van de Ven": "فان دي فين", "Kudus": "كودوس", "Maddison": "ماديسون",
    "Mukiele": "موكييلي", "Kelleher": "كيليهر", "Kluivert": "كلويفرت", "Evanilson": "إيفانيلسون", "Ajer": "أجير",
    "Rayan": "ريان", "Hill": "هيل", "Cash": "كاش", "Lacroix": "لاكروا", "Martinez": "مارتينيز", "Neto": "نيتو",
    "Tarkowski": "تاركوفسكي", "Ouattara": "واتارا", "Justin": "جاستن", "Trafford": "ترافورد", "Lammens": "لامينز",
    "Sels": "سيلز", "Aina": "أينا", "Kinsky": "كينسكي", "Roefs": "رويفس", "Brobbey": "بروبي", "Ayari": "أياري",
    "Gomez": "جوميز", "Silva": "سيلفا", "Thomas": "توماس", "King": "كينج", "Reed": "ريد", "Phillips": "فيليبس",
    "Mitchell": "ميتشيل", "Hughes": "هيوز", "Matthews": "ماثيوز", "Egan": "إيجان", "Wilson ": "ويلسون",
})
# أسماء عربية إضافية (الأسماء اللي مش موثوقة سابناها بالإنجليزي)
for _k, _v in {
    'Arrizabalaga': 'كيبا',
    'Saliba': 'ساليبا',
    'Lewis-Skelly': 'لويس-سكيلي',
    'Hincapie': 'هينكابي',
    'Madueke': 'مادويكي',
    'Merino': 'ميرينو',
    'Martinelli': 'مارتينيلي',
    'Zubimendi': 'زوبيمندي',
    'Nwaneri': 'نوانيري',
    'Fábio Vieira': 'فابيو فييرا',
    'G.Jesus': 'جابرييل جيسوس',
    'Digne': 'دين',
    'Mings': 'مينجز',
    'Pau': 'باو توريس',
    'Maatsen': 'ماتسن',
    'Lindelöf': 'ليندلوف',
    'Buendía': 'بوينديا',
    'Bailey': 'بايلي',
    'Barkley': 'باركلي',
    'Onana': 'أونانا',
    'Alysson': 'أليسون',
    'Abraham': 'أبراهام',
    'Garnacho': 'جارناتشو',
    'Rowe': 'رو',
    'Wan-Bissaka': 'وان بيساكا',
    'Goretzka': 'جوريتسكا',
    'Cissé': 'سيسيه',
    'Dennis': 'دينيس',
    'Diakité': 'دياكيتي',
    'Soler': 'سولير',
    'Cook': 'كوك',
    'Adams': 'آدامز',
    'Brooks': 'بروكس',
    'Christie': 'كريستي',
    'Adli': 'أدلي',
    'Enes Ünal': 'إينيس أونال',
    'Di Gregorio': 'دي جريجوريو',
    'Collins': 'كولينز',
    'Henry': 'هنري',
    'Hickey': 'هيكي',
    'Schade': 'شادي',
    'Damsgaard': 'دامسجارد',
    'Janelt': 'يانيلت',
    'Carvalho': 'كارفاليو',
    'Yarmoliuk': 'ياريمولوك',
    'Furo': 'فورو',
    'Nunes': 'نونيس',
    'Verbruggen': 'فيربروجن',
    'Steele': 'ستيل',
    'F.Kadıoğlu': 'كاديوغلو',
    'Boscagli': 'بوسكالي',
    'De Cuyper': 'دي كويبر',
    'Coppola': 'كوبولا',
    'Igor': 'إيجور',
    'Costinha': 'كوستينيا',
    'Svoboda': 'سفوبودا',
    'Mitoma': 'ميتوما',
    'Minteh': 'مينتيه',
    'Hinshelwood': 'هينشيلوود',
    'Georginio': 'جورجينيو',
    "O'Riley": 'أورايلي',
    'Buonanotte': 'بونانوتي',
    'Wieffer': 'ويفر',
    'Howell': 'هاول',
    'Watson': 'واتسون',
    'Tzimas': 'تزيماس',
    'Kostoulas': 'كوستولاس',
    'Ferguson': 'فيرجسون',
    'Struijk': 'ستروييك',
    'Welbeck': 'ويلبيك',
    'Sánchez': 'سانشيز',
    'Jörgensen': 'يورجنسن',
    'Chalobah': 'تشالوباه',
    'Gusto': 'جوستو',
    'B.Badiashile': 'بادياشيلي',
    'Hato': 'هاتو',
    'Colwill': 'كولويل',
    'M.Sarr': 'مامادو سار',
    'Estêvão': 'إستيفاو',
    'Gittens': 'جيتنز',
    'Lavia': 'لافيا',
    'Quenda': 'كوينده',
    'Marc Guiu': 'مارك جيو',
    'Emegha': 'إيميغا',
    'Penders': 'بيندرز',
    'Barco': 'باركو',
    'Pinnock': 'بينوك',
    'Onyeka': 'أونييكا',
    'Rushworth': 'راشورث',
    'Kitching': 'كيتشينج',
    'Bidwell': 'بيدويل',
    'Latibeaudiere': 'لاتيبودير',
    'Woolfenden': 'وولفندن',
    'Grimes': 'جرايمز',
    'Sakamoto': 'ساكاموتو',
    'Mason-Clark': 'ميسون-كلارك',
    'Eccles': 'إكليس',
    'Torp': 'تورب',
    'Shepherd': 'شيبرد',
    'Tchaouna': 'تشاونا',
    'Thomas-Asante': 'توماس-أسانتي',
    'Awoniyi': 'أوونيي',
    'Guessand': 'جيساند',
    'Disasi': 'ديساسي',
    'Richards': 'ريتشاردز',
    'Canvot': 'كانفو',
    'Sosa': 'سوسا',
    'Mingueza': 'مينجيزا',
    'Sarr': 'سار',
    'Wharton': 'وارتون',
    'Lerma': 'ليرما',
    'Kamada': 'كامادا',
    'Doucouré': 'دوكوريه',
    'Strand Larsen': 'ستراند لارسن',
    'Nketiah': 'نكيتيا',
    'Uche': 'أوتشي',
    'McNeil': 'ماكنيل',
    'Tomiyasu': 'تومياسو',
    'Chilwell': 'تشيلويل',
    'Timber': 'تيمبر',
    'Osorio': 'أوسوريو',
    'Nørgaard': 'نورجارد',
    'Keane': 'كين',
    "O'Brien": 'أوبراين',
    'Aznou': 'أزنو',
    'Grealish': 'جريليش',
    'Alcaraz': 'ألكاراز',
    'Armstrong': 'أرمسترونج',
    'Dibling': 'ديبلينج',
    'Beto': 'بيتو',
    'Graham': 'جراهام',
    'Maitland-Niles': 'مايتلاند-نايلز',
    'Lecomte': 'ليكومت',
    'McNally': 'ماكنالي',
    'Andersen': 'أندرسن',
    'Tete': 'تيتي',
    'Smith Rowe': 'سميث رو',
    'Kevin': 'كيفين',
    'Bobb': 'بوب',
    'Berge': 'بيرجي',
    'Cairney': 'كيرني',
    'Sessegnon': 'سيسينيون',
    'Palacios': 'بالاسيوس',
    'Larsson': 'لارسون',
    'Iroegbunam': 'إيروغبونام',
    'Butland': 'بتلاند',
    'Cartwright': 'كارترايت',
    'Coyle': 'كويل',
    'Drameh': 'دراميه',
    'Millar': 'ميلار',
    'Slater': 'سلاتر',
    'Matazo': 'ماتازو',
    'Zambrano': 'زامبرانو',
    'Akintola': 'أكينتولا',
    'Morita': 'موريتا',
    'Cho': 'تشو',
    'Walton': 'والتون',
    'Button': 'باتون',
    'Kipré': 'كيبري',
    'Greaves': 'جريفز',
    'Furlong': 'فورلونج',
    'Núñez': 'نونيز',
    'Matusiwa': 'ماتوسيوا',
    'Burns': 'بيرنز',
    'Ogbene': 'أوجبيني',
    'Fatawu': 'فتاو',
    'Hirst': 'هيرست',
    'Philogene': 'فيلوجين',
    'Szmodics': 'سموديتش',
    'Akpom': 'أكبوم',
    'Al-Hamadi': 'الحمادي',
    'Mehmeti': 'ميهميتي',
    'Maeda': 'مايدا',
    'Scherpen': 'شيربن',
    'Perri': 'بيري',
    'Bijol': 'بيجول',
    'Rodon': 'رودون',
    'Gudmundsson': 'جودموندسون',
    'Bornauw': 'بورناو',
    'Aaronson': 'آرونسون',
    'Ampadu': 'أمبادو',
    'Longstaff': 'لونجستاف',
    'Gnonto': 'جنونتو',
    'Harrison': 'هاريسون',
    'Gruev': 'جروييف',
    'Tanaka': 'تاناكا',
    'Nmecha': 'نميتشا',
    'Piroe': 'بيرو',
    'Mateo Joseph': 'ماتيو جوزيف',
    'Cresswell': 'كريسويل',
    'Zetterer': 'زيتيرير',
    'Bahoya': 'باهويا',
    'Woodman': 'وودمان',
    'Bradley': 'برادلي',
    'Leoni': 'ليوني',
    'Tsimikas': 'تسيميكاس',
    'Ramsay': 'رامزي',
    'Ngumoha': 'نجوموها',
    'Chiesa': 'كييزا',
    'Gravenberch': 'جرافنبيرش',
    'C.Jones': 'كيرتس جونز',
    'Endo': 'إندو',
    'Bajcetic': 'باييتشيتش',
    'Ekitiké': 'إيكيتيكي',
    'Elliott': 'إليوت',
    'Barcola': 'باركولا',
    'Bettinelli': 'بيتينيلي',
    "O'Reilly": 'أورايلي',
    'Matheus N.': 'ماتيوس نونيز',
    'Rúben': 'روبن دياز',
    'Aït-Nouri': 'آيت نوري',
    'Khusanov': 'خوسانوف',
    'Reijnders': 'رايندرز',
    'Kovačić': 'كوفاسيتش',
    'Echeverri': 'إتشيفيري',
    'Rulli': 'رولي',
    'Bouaddi': 'بوعدي',
    'Baleba': 'بالييبا',
    'Andrey Santos': 'أندري سانتوس',
    'Darlow': 'دارلو',
    'Bayindir': 'بايندير',
    'Heaton': 'هيتون',
    'Dorgu': 'دورجو',
    'De Ligt': 'دي ليخت',
    'Yoro': 'يورو',
    'Heaven': 'هيفن',
    'Mazraoui': 'مزراوي',
    'Amass': 'أماس',
    'Rashford': 'راشفورد',
    'Mount': 'ماونت',
    'Amad': 'أمد',
    'Ugarte': 'أوجارتي',
    'Lacey': 'ليسي',
    'Šeško': 'شيشكو',
    'Zirkzee': 'زيركزي',
    'Obi': 'أوبي',
    'Pope': 'بوب',
    'Gillespie': 'جيليسبي',
    'Schär': 'شار',
    'Botman': 'بوتمان',
    'Burn': 'بيرن',
    'Livramento': 'ليفرامنتو',
    'Elanga': 'إيلانجا',
    'Joelinton': 'جويلينتون',
    'Willock': 'ويلوك',
    'Touré': 'توريه',
    'Woltemade': 'فولتيمادي',
    'Osula': 'أوسولا',
    'Bamba': 'بامبا',
    'Salia': 'ساليا',
    'Mills': 'ميلز',
    'Thompson': 'تومسون',
    'John': 'جون',
    'Morato': 'موراتو',
    'Milenković': 'ميلينكوفيتش',
    'Jair Cunha': 'جاير كونيا',
    'Savona': 'سافونا',
    'Abbott': 'أبوت',
    'Hudson-Odoi': 'هدسون-أودوي',
    'Ndoye': 'ندوي',
    'Hutchinson': 'هاتشينسون',
    'Bakwa': 'باكوا',
    'Dominguez': 'دومينجيز',
    'I.Sangaré': 'إبراهيم سانجاري',
    'Wood': 'وود',
    'Kalimuendo': 'كاليمويندو',
    'Schlager': 'شلاجر',
    'Diomande': 'ديومانديه',
    'Tosin': 'توسين',
    'Sávio': 'سافيو',
    'Vicario': 'فيكاريو',
    'Austin': 'أوستن',
    'Romero': 'روميرو',
    'Spence': 'سبنس',
    'Udogie': 'أودوجي',
    'Byfield': 'بايفيلد',
    'Souza': 'سوزا',
    'Xavi': 'تشافي سيمونز',
    'Tel': 'تيل',
    'Bentancur': 'بنتانكور',
    'Odobert': 'أودوبير',
    'P.M.Sarr': 'بابي ماتار سار',
    'Gallagher': 'جالاجر',
    'Bergvall': 'بيرجفال',
    'Kulusevski': 'كولوسيفسكي',
    'Gray': 'جراي',
    'Moore': 'مور',
    'Richarlison': 'ريتشارليسون',
    'Mudryk': 'مودريك',
    'Gunter': 'جونتر',
    'Danso': 'دانسو',
    'Ballard': 'بالارد',
    'Alderete': 'ألديريتي',
    'Reinildo': 'رينيلدو',
    "O'Nien": 'أونين',
    'Masuaku': 'ماسواكو',
    'Meunier': 'مونييه',
    'Diarra': 'دياره',
    'Sadiki': 'ساديكي',
    'Adingra': 'أدينجرا',
    'Mundle': 'موندل',
    'Rigg': 'ريج',
    'Isidor': 'إيزيدور',
    'Browne': 'براون',
    'Proctor': 'بروكتور',
    'Ødegaard': 'أوديجارد',
    'Ndiaye': 'ندياي',
    'Hill': 'هيل',
    'Cash': 'كاش',
    'Mitchell': 'ميتشيل',
    'Cunha': 'كونيا',
    'Gordon': 'جوردون',
}.items():
    PLAYER_AR.setdefault(_k, _v)


def card_setpiece(cat, gw, rows):
    """كارت ضربات ثابتة لنوع واحد: كل صف فريق وقصاده اللاعب (ترتيب FPL الرسمي)."""
    img = _canvas(1080, 1080)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), cat, "b", 54, C_GREEN, "mm")
    _t(d, (540, 124), "مين بيضربها في كل فريق · الجولة %d" % gw, "r", 28, C_MUTE, "mm")
    img = _panel(img, (40, 170, 1040, 950), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    n = max(len(rows), 1)
    step = min(37, 740 // n)
    y = 205
    for team, player in rows:
        _t(d, (1010, y), team, "b", _fit(team, "b", 32, 400, 24), C_WHITE, "ra")
        _t(d, (580, y), PLAYER_AR.get(player, player), "r", 32, C_GREEN, "ra")
        y += step
    _footer(d, "الترتيب من FPL الرسمي، وممكن يتغير من المدرب أو بسبب الإصابات")
    return _png(img)


def post_setpiece_cards(bs, gw, teams):
    """3 كروت منفصلة: جزاء / ركنيات / حرة. كل كارت: الفريق وقصاده اللاعب حسب ترتيب FPL."""
    names = {e["id"]: e["web_name"] for e in bs["elements"]}
    tak = _takers(bs)
    for cat, em, idx in SET_PIECE_CATS:
        rows = [(_tn(bs, tid), names.get(cur[idx], "؟"))
                for tid, cur in sorted(tak.items(), key=lambda kv: _tn(bs, kv[0]))
                if tid in teams and cur[idx]]
        if len(rows) < 3:
            continue
        cap = "%s %s في الجولة %d (ترتيب FPL الرسمي)\nℹ️ الترتيب ممكن يتغير من المدرب أو بسبب الإصابات. 📡 المصدر: FPL الرسمي" % (em, cat, gw)
        send_with_card(cap, (lambda cat=cat, gw=gw, rows=rows: card_setpiece(cat, gw, rows)))


def _send_feed_one(now=None):
    now = now or datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    q = state.get("feed_queue")
    if not q:
        return False
    today = cairo_day(now)
    if state.get("feed_day") != today:
        state["feed_day"], state["feed_count"] = today, 0
    if state["feed_count"] >= FEED_PER_DAY:
        return False
    idx = next((i for i, it in enumerate(q) if _due(it)), None)
    if idx is None:
        return False
    item = q.pop(idx)
    if "text" in item:       # عناصر قديمة من نسخة سابقة (كانت نص جاهز): بنتجاهلها عشان ممكن يبقى فيها إنجليزي ولينكات
        save_state()
        return True
    ok = publish_feed_item(item)
    if not ok:
        if _retry_later(item):
            q.append(item)
        save_state()
        return True
    state["feed_count"] += 1
    save_state()
    return True



def backfill_pressers():
    """مرة واحدة عند التشغيل: مؤتمرات النهارده (بتوقيت القاهرة) اللي لسه منزلتش. بتدخل طابور التسريبات وتتنشر كروت ❌⚠️✅ ورا بعض."""
    bs = fpl_cache.get("bs")
    if not bs:
        return False
    today = cairo_day()
    q = state.setdefault("leak_queue", [])
    have = {it.get("link") for it in q}
    n = 0
    for tm in bs["teams"]:
        al = CLUB_ALIASES.get(tm["name"])
        if not al:
            continue
        try:
            items = fetch_feed(_GN % ('"%s"+(press+conference+OR+"team+news"+OR+says)+when:1d' % al[0].replace(" ", "+")))
        except Exception as e:
            log("استرجاع المؤتمرات %s: %s" % (al[0], e))
            continue
        got = 0
        for it in sorted(items, key=lambda x: -(x.get("pub") or 0)):
            if got >= 2 or not it.get("pub") or it["link"] in have:
                continue
            if cairo_day(datetime.fromtimestamp(it["pub"], CAIRO)) != today:
                continue
            if not is_presser(it["title"]) or "universit" in it["title"].lower():
                continue
            src_l = (it.get("src") or "").lower()
            ct = next(((t2["id"], CLUB_ALIASES[t2["name"]][0]) for t2 in bs["teams"] if t2["name"] in CLUB_ALIASES
                       and any(w in src_l for w in (t2["name"].lower(), CLUB_ALIASES[t2["name"]][0].lower()))
                       and len(src_l) < 30), None) or _club_tid(it["title"], bs)
            if not ct or ct[0] != tm["id"]:
                continue
            if any(b in (it.get("src") or "").lower() for b in BLOCK_SRC):
                continue
            if any(w in it["title"].lower() for w in SCOPE_NOWORDS):
                continue
            q.append({"title": it["title"], "link": it["link"], "source": it.get("src") or "", "pub": it["pub"],
                      "author": it.get("author", ""), "tg": False, "transfer": False, "presser": True,
                      "general": False, "src_line": "", "backfill": True, "club_tid": tm["id"], "presser_only": True})
            have.add(it["link"])
            got += 1
            n += 1
        time.sleep(0.4)
    q.sort(key=lambda x: x["pub"])
    save_state()
    log("استرجاع مؤتمرات النهارده: %d مقال دخل الطابور" % n)
    return True


def poll_leaks_all():
    try:
        poll_leaks()
        if not _boot_polled.get("bf") and fpl_cache.get("bs"):
            _boot_polled["bf"] = True
            try:
                backfill_pressers()
            except Exception as e:
                log("استرجاع المؤتمرات: %s" % e)
        post_reports(silent=not _boot_polled["leaks"])
        _boot_polled["leaks"] = True
        send_leaks(limit=15)
    except Exception as e:
        log("مشكلة في التسريبات: %s" % e)
    poll_leak_digest()


# ----------------------- استفتاء الكابتن -----------------------

def _cap_candidates(bs, gw):
    fx = http_get_json(FPL + "fixtures/?event=%d" % gw) or []
    opp = {}
    for f in fx:
        opp.setdefault(f["team_h"], []).append(("", f["team_a"]))
        opp.setdefault(f["team_a"], []).append(("", f["team_h"]))
    cands = []
    for el in bs["elements"]:
        if el["team"] not in opp or el.get("status") != "a":
            continue
        ch = el.get("chance_of_playing_next_round")
        if ch is not None and ch < 75:
            continue
        try:
            ep = float(el.get("ep_next") or 0)
        except ValueError:
            ep = 0
        cands.append((ep, el))
    cands.sort(key=lambda x: -x[0])
    out = []
    for ep, el in cands[:5]:
        vs = " + ".join(_tn(bs, o[1]) for o in opp[el["team"]])
        out.append({"id": el["id"], "label": ("%s (%s) ضد %s" % (el["web_name"], _tn(bs, el["team"]), vs))[:100]})
    return out


def poll_captain():
    try:
        bs = fpl_bootstrap()
        if not bs:
            return
        _, nxt = _fpl_events(bs)
        if not nxt or not nxt.get("deadline_time"):
            return
        gw = nxt["id"]
        dl = datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00"))
        left = (dl - datetime.now(timezone.utc)).total_seconds()
        if not (0 < left <= 24 * 3600) or state.get("cap_posted_gw") == gw:
            return
        cands = _cap_candidates(bs, gw)
        if len(cands) < 2:
            return
        opts = [c["label"] for c in cands] + ["حد تاني"]
        res = tg_call("sendPoll", {"chat_id": bound_chat(), "question": "©️ مين الكابتن في الجولة %d؟" % gw,
                                   "options": opts, "is_anonymous": False, "allows_multiple_answers": False})
        state["cap_posted_gw"] = gw
        if res and res.get("ok"):
            p = res["result"]
            state["cap_poll"] = {"gw": gw, "msg_id": p["message_id"], "poll_id": p["poll"]["id"],
                                 "cands": cands, "votes": {}}
            log("📊 استفتاء الكابتن اتنشر للجولة %d" % gw)
        save_state()
    except Exception as e:
        log("مشكلة في استفتاء الكابتن: %s" % e)


def handle_poll_answer(pa):
    cp = state.get("cap_poll")
    if not cp or pa.get("poll_id") != cp["poll_id"]:
        return
    u = pa.get("user") or {}
    uid = str(u.get("id"))
    ids = pa.get("option_ids") or []
    if ids:
        cp["votes"][uid] = {"opt": ids[0], "name": u.get("first_name") or u.get("username") or "?"}
    else:
        cp["votes"].pop(uid, None)
    save_state()


def captain_result(gw):
    cp = state.get("cap_poll")
    if not cp or cp.get("gw") != gw or cp.get("posted_result"):
        return None
    try:
        tg_call("stopPoll", {"chat_id": bound_chat(), "message_id": cp["msg_id"]})
    except Exception:
        pass
    cp["posted_result"] = True
    live = http_get_json(FPL + "event/%d/live/" % gw)
    pts = {r["id"]: (r.get("stats") or {}).get("total_points", 0) for r in live.get("elements", [])}
    cands = cp["cands"]
    if not cp["votes"]:
        return "©️ استفتاء الكابتن للجولة %d: محدش صوّت." % gw
    lines = ["©️ نتيجة استفتاء الكابتن للجولة %d" % gw]
    tally = {}
    for v in cp["votes"].values():
        tally.setdefault(v["opt"], []).append(v["name"])
    best = None
    for i, c in enumerate(cands):
        p = pts.get(c["id"], 0)
        names = tally.get(i, [])
        lines.append("• %s: %d نقطة (×2 = %d) · أصوات: %d%s" % (c["label"].split(" ضد ")[0], p, p * 2, len(names),
                                                            (" (" + "، ".join(names) + ")") if names else ""))
        if names and (best is None or p > best[0]):
            best = (p, i, names)
    if tally.get(len(cands)):
        lines.append("• حد تاني: %d صوت (%s)" % (len(tally[len(cands)]), "، ".join(tally[len(cands)])))
    if best:
        lines.append("🏅 أحسن اختيار كابتن في الجروب: %s (%s) بـ %d نقطة" % (
            cands[best[1]]["label"].split(" ضد ")[0], "، ".join(best[2]), best[0] * 2))
    return "\n".join(lines)


# ----------------------- ترتيب الدوري الخاص -----------------------

def league_table(gw):
    d = http_get_json(FPL + "leagues-classic/%d/standings/" % LEAGUE_ID)
    st = d.get("standings", {})
    rows = st.get("results") or []
    if not rows:
        return None
    name = (d.get("league") or {}).get("name", "")
    medals = ["🥇", "🥈", "🥉"]
    lines = ["🏆 ترتيب دوري %s بعد الجولة %d" % (name, gw)]
    for r in rows:
        mv = r["last_rank"] - r["rank"] if r.get("last_rank") else 0
        arrow = ("🔼%d" % mv) if mv > 0 else (("🔽%d" % -mv) if mv < 0 else "➖")
        m = medals[r["rank"] - 1] if r["rank"] <= 3 else "%d." % r["rank"]
        lines.append("%s %s (%s): %d نقطة في الجولة · المجموع %d %s" % (
            m, r["entry_name"], r["player_name"].split(" ")[0], r["event_total"], r["total"], arrow))
    best = max(rows, key=lambda r: r["event_total"])
    lines.append("🔥 أحسن جولة: %s بـ %d نقطة" % (best["entry_name"], best["event_total"]))
    _card["fn"] = lambda: card_league(rows, name, gw)
    return "\n".join(lines)


def poll_news_feed():
    try:
        poll_feeds()
        send_feed_item()
    except Exception as e:
        log("مشكلة في الأخبار: %s" % e)


def fixtures_preview(bs, nxt):
    """ماتشات الجولة الجاية بمواعيدها بتوقيت القاهرة، مرة واحدة لكل جولة (من FPL)."""
    gw = nxt["id"]
    fx = http_get_json(FPL + "fixtures/?event=%d" % gw) or []
    rows = []
    for f in fx:
        kt = f.get("kickoff_time")
        if not kt:
            continue
        d = datetime.fromisoformat(kt.replace("Z", "+00:00")).astimezone(CAIRO)
        rows.append((d, f))
    if not rows:
        return None
    rows.sort(key=lambda x: x[0])
    days = ["الإثنين", "التلات", "الأربع", "الخميس", "الجمعة", "السبت", "الحد"]
    lines = ["📅 ماتشات الجولة %d (بتوقيت القاهرة)" % gw]
    for d, f in rows:
        lines.append("• %s %s — %s × %s" % (days[d.weekday()], d.strftime("%H:%M"), _tn(bs, f["team_h"]), _tn(bs, f["team_a"])))
    lines.append("📊 من جدول FPL الرسمي")
    return "\n".join(lines)



# ----------------------- الضربات الثابتة (من FPL الرسمي) -----------------------

def _takers(bs):
    """لكل فريق: مين أول واحد في ترتيب ركلات الجزاء / الركنيات / الضربات الحرة حسب بيانات FPL."""
    out = {}
    for el in bs["elements"]:
        try:
            own = float(el.get("selected_by_percent") or 0)
        except ValueError:
            own = 0
        slots = out.setdefault(el["team"], [None, None, None])
        for i, key in enumerate(("penalties_order", "corners_and_indirect_freekicks_order", "direct_freekicks_order")):
            if el.get(key) == 1 and (slots[i] is None or own > slots[i][0]):
                slots[i] = (own, el["id"])
    return {t: [x[1] if x else None for x in v] for t, v in out.items()}


def setpiece_changes(bs):
    snap = state.setdefault("sp_snap", {})
    first = not state.get("sp_seeded")
    names = {e["id"]: e["web_name"] for e in bs["elements"]}
    labels = ["ركلات الجزاء", "الركنيات", "الضربات الحرة المباشرة"]
    lines = []
    for tid, cur in _takers(bs).items():
        old = snap.get(str(tid))
        snap[str(tid)] = cur
        if first or old is None:
            continue
        for i in range(3):
            if cur[i] and cur[i] != old[i]:
                was = (" (كان %s)" % names.get(old[i])) if old[i] else ""
                lines.append("• %s: %s بقى بيضرب %s%s" % (_tn(bs, tid), names.get(cur[i], "?"), labels[i], was))
    state["sp_seeded"] = True
    if not lines:
        return None
    return "🎯 تغيير في الضربات الثابتة (من FPL الرسمي)\n" + "\n".join(lines[:12])


def setpiece_overview(bs, gw, teams):
    names = {e["id"]: e["web_name"] for e in bs["elements"]}
    lines = ["🎯 مين بيضرب الضربات الثابتة في الجولة %d (من FPL الرسمي)" % gw]
    for tid, cur in sorted(_takers(bs).items(), key=lambda kv: _tn(bs, kv[0])):
        if tid not in teams or not any(cur):
            continue
        parts = []
        for lab, pid in zip(("جزاء", "ركنيات", "حرة"), cur):
            if pid:
                parts.append("%s: %s" % (lab, names.get(pid, "?")))
        lines.append("• %s ← %s" % (_tn(bs, tid), " · ".join(parts)))
    if len(lines) == 1:
        return None
    lines.append("ℹ️ ترتيب FPL نفسه، ممكن يتغير بتغيير المدرب أو الإصابات.")
    return "\n".join(lines)


def _quiet_hours(now=None):
    now = now or datetime.now(CAIRO)
    return QUIET_START <= now.hour < QUIET_END

def poll_fpl_news(force=False):
    if not force and time.time() - state.get("news_last", 0) < NEWS_MINUTES * 60:
        return
    state["news_last"] = time.time()
    try:
        bs = fpl_bootstrap(max_age=NEWS_MINUTES * 60 - 60)
        if not bs:
            return
        cur, nxt = _fpl_events(bs)
        poll_v50_extras(bs, nxt)
        if FPL_PRICES:
            msg = price_changes(bs)
            if msg:
                send(msg)
            today = cairo_day()
            if datetime.now(CAIRO).hour >= PRICE_PREDICT_HOUR and state.get("predict_day") != today:
                state["predict_day"] = today
                msg = price_predict(bs)
                if msg:
                    post_text_or_card(msg)
        try:
            spm = None if _quiet_hours() else setpiece_changes(bs)
            if spm:
                send(spm)
        except Exception as e:
            log("الضربات الثابتة: %s" % e)
        # 1) ملخص بعد الجولة: مرة واحدة لكل جولة، بعد ما النقط تتأكد
        fin = [e for e in bs["events"] if e.get("finished") and e.get("data_checked")]
        if fin and not _quiet_hours():
            last = max(e["id"] for e in fin)
            if state.get("post_gw") is None:
                state["post_gw"] = last          # أول تشغيل: متنشرش جولات قديمة
            elif last > state["post_gw"]:
                ev = next(e for e in fin if e["id"] == last)
                msg = news_after_gw(bs, ev)
                state["post_gw"] = last
                if msg:
                    send(msg)
                if LEAGUE_ID:
                    try:
                        lt = league_table(last)
                        if lt:
                            post_text_or_card(lt)
                    except Exception as e:
                        log("مشكلة في ترتيب الدوري: %s" % e)
                if CAPTAIN_POLL:
                    try:
                        cr = captain_result(last)
                        if cr:
                            send(cr)
                    except Exception as e:
                        log("مشكلة في نتيجة الكابتن: %s" % e)
        # 2) إصابات وفورمة للجولة الجاية
        if nxt:
            gw = nxt["id"]
            teams = _next_gw_teams(gw)
            if teams:
                msg = news_injuries(bs, gw, set(teams))
                if msg:
                    send(msg)
                # الفورمة: مرة في الجولة، قبل الديدلاين بـ 36 ساعة أو أقل
                dl = nxt.get("deadline_time")
                if dl and state.get("fx_gw") != gw:
                    left0 = (datetime.fromisoformat(dl.replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
                    if left0 <= 72 * 3600:
                        state["fx_gw"] = gw
                        fmsg = fixtures_preview(bs, nxt)
                        if fmsg:
                            send(fmsg)
                if TRANSFER_SUGG and dl and state.get("ts_gw") != gw:
                    left2 = (datetime.fromisoformat(dl.replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
                    if left2 <= 40 * 3600:
                        state["ts_gw"] = gw
                        try:
                            post_transfer_suggestions(bs, gw)
                        except Exception as e:
                            log("اقتراحات التبديل: %s" % e)
                if dl and state.get("sp_gw") != gw:
                    left1 = (datetime.fromisoformat(dl.replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
                    if left1 <= 48 * 3600 and not _quiet_hours():
                        state["sp_gw"] = gw
                        try:
                            post_setpiece_cards(bs, gw, set(teams))
                        except Exception as e:
                            log("كروت الضربات الثابتة: %s" % e)
                if dl and state.get("form_gw") != gw:
                    left = (datetime.fromisoformat(dl.replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
                    if left <= 36 * 3600 and not _quiet_hours():
                        state["form_gw"] = gw
                        pass      # بوست الفورمة (آخر ماتشات) اتشال بطلب كريم
        save_state()
    except Exception as e:
        log("مشكلة في أخبار FPL: %s" % e)


# ----------------------- البداية -----------------------

# ----------------------- ربط البوت (بإذن صاحبه بس) -----------------------
# القواعد:
#  - صاحب البوت بيتحدد بكود لمرة واحدة بيتطبع عندك في الشاشة بس، وبيتبعت في رسالة خاصة للبوت.
#  - بعد كده أي أمر ربط لازم يجي من حساب صاحب البوت نفسه، وأي حد تاني بيتتجاهل.
#  - /test في جروب التجربة ← بيبعت رسالة تجربة بس. /go في الجروب الحقيقي ← بيربطه (بعد نجاح التجربة).
#  - لما الجروب الحقيقي يتربط بيتقفل ومفيش أي أمر يغيره. التغيير الوحيد: مسح ملف koora_bot_state.json بإيدك.

setup = {"code": None, "bad": 0}
status = {"started": time.time(), "last_poll": None, "last_reply": 0}


def live_count():
    return sum(1 for v in state.get("matches", {}).values()
               if not v.get("done") and v.get("phase") in ("in1", "in2", "ht"))


def status_text():
    def ago(t):
        if not t:
            return "لسه"
        m = int((time.time() - t) // 60)
        return "من %d دقيقة" % m if m else "من أقل من دقيقة"
    pending = sum(1 for v in state.get("matches", {}).values() if not v.get("done"))
    return ("✅ البوت شغال\n"
            "🕒 آخر فحص للماتشات: %s\n"
            "🔴 ماتشات لايف دلوقتي: %d\n"
            "📅 ماتشات متابعة النهارده: %d") % (ago(status["last_poll"]), live_count(), pending)


def tg_user(msg):
    return (msg.get("from") or {})


def handle_update(u):
    """بيعالج تحديث تليجرام واحد. الربط بس، مفيش أي اختيار تلقائي للجروب."""
    if u.get("poll_answer"):
        handle_poll_answer(u["poll_answer"])
        return
    msg = u.get("message") or {}
    if not msg:
        return
    chat = msg.get("chat") or {}
    uid = tg_user(msg).get("id")
    text = (msg.get("text") or "").strip()
    if not text.startswith("/") or uid is None:
        return
    cmd, _, arg = text.partition(" ")
    cmd = cmd.split("@")[0].lower()
    arg = arg.strip()
    ctype = chat.get("type")
    cid = str(chat.get("id"))

    # /status: أي عضو، في الجروب المربوط بس، وبرد واحد كل 10 ثواني
    if cmd == "/status":
        if bound_chat() and cid == bound_chat() and ctype in ("group", "supergroup"):
            if time.time() - status["last_reply"] >= 10:
                status["last_reply"] = time.time()
                send(status_text(), chat=cid)
        return

    if cmd in ("/help", "/start") and ctype in ("group", "supergroup") and bound_chat() and cid == bound_chat():
        if time.time() - status["last_reply"] >= 10:
            status["last_reply"] = time.time()
            send("🤖 بوت الكورة مع كريم\nبكتب أحداث ماتشات الدوري الإنجليزي لوحدي.\n/status ← أقولك إني شغال وآخر فحص وكام ماتش لايف", chat=cid)
        return

    # 1) تعريف صاحب البوت: رسالة خاصة + الكود
    if cmd == "/start" and ctype == "private":
        if state.get("owner_id"):
            return  # الصاحب اتحدد خلاص، متتغيرش
        if setup["bad"] >= 5 or not setup["code"] or not arg:
            return
        if hmac.compare_digest(arg, setup["code"]):
            state["owner_id"] = uid
            setup["code"] = None
            save_state()
            tg_call("sendMessage", {"chat_id": cid, "text": "تمام ✅ إنت صاحب البوت دلوقتي.\nاعمل جروب تجربة صغير، ضيفني فيه وابعت /test"})
            log("اتحدد صاحب البوت ✅")
        else:
            setup["bad"] += 1
        return

    # باقي الأوامر: من صاحب البوت بس ومن جروب بس
    if not state.get("owner_id") or uid != state["owner_id"]:
        return
    if ctype not in ("group", "supergroup"):
        return
    if state.get("bound"):
        return  # الجروب الحقيقي اتقفل، مفيش تغيير

    if cmd == "/test":
        state["test_chat"] = cid
        state["test_ok"] = False
        res = send("🧪 رسالة تجربة من بوت الكورة مع كريم. لو وصلتلك يبقى كل حاجة تمام، روح للجروب الحقيقي وابعت /go", chat=cid)
        if res and res.get("ok"):
            state["test_ok"] = True
        else:
            log("رسالة التجربة ماوصلتش، اتأكد إن البوت عضو في الجروب وإنه يقدر يبعت رسائل")
        save_state()
    elif cmd == "/go":
        if not state.get("test_ok"):
            tg_call("sendMessage", {"chat_id": cid, "text": "الأول جرّب في جروب التجربة: ابعت /test هناك وتأكد إن الرسالة وصلت."})
            return
        state["chat_id"] = cid
        state["bound"] = True
        save_state()
        log("اتربط الجروب الحقيقي ✅ chat_id = " + cid)
        send("⚽ بوت الكورة مع كريم شغال!\nهنشر أحداث ماتشات الدوري الإنجليزي لحظة بلحظة هنا.", chat=cid)


def get_updates(wait=0):
    """بيسحب تحديثات تليجرام ويعالجها (الأوامر بس)."""
    res = tg_call("getUpdates", {"offset": state.get("offset", 0), "timeout": wait, "allowed_updates": ["message", "poll_answer"]})
    if not (res and res.get("ok")):
        return
    for u in res.get("result", []):
        state["offset"] = u["update_id"] + 1
        try:
            handle_update(u)
        except Exception as e:
            log("خطأ في تحديث: %s" % e)
    if res.get("result"):
        save_state()


# ----------------------- بورت صغير (عشان Render ومراقب UptimeRobot) -----------------------

def start_web():
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class H(BaseHTTPRequestHandler):
        def _ok(self, body=True):
            data = b"koora bot ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if body:
                self.wfile.write(data)

        def do_GET(self):
            self._ok()

        def do_HEAD(self):
            self._ok(False)

        def log_message(self, *a):
            pass
    port = int(os.environ.get("PORT") or 10000)
    srv = HTTPServer(("0.0.0.0", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    log("بورت الويب شغال على %d" % port)


# ----------------------- v50: لاعيب من العنوان، تقارير من أكتر من مصدر، تنبيه إصابة FPL، حقايق فرق -----------------------
_pidx = {"bsid": None, "sur": {}, "full": {}}


def _player_hit(title):
    """لاعيب FPL واحد واضح في العنوان (الاسم الكامل، أو اسم عيلة كابيتال مش مشترك وطوله 5+). غير كده None."""
    bs = fpl_cache.get("bs")
    if not bs:
        return None
    if _pidx["bsid"] != id(bs):
        full, sur = {}, {}
        for el in bs["elements"]:
            fnm = " ".join(_norm(el["first_name"] + " " + el["second_name"]).split())
            full.setdefault(fnm, []).append(el)
            for key in {_norm(el["second_name"]).strip(), _norm(el["web_name"]).strip()}:
                if len(key) >= 5 and " " not in key and key not in STOP_SHORT and key.isalpha():
                    sur.setdefault(key, []).append(el)
        _pidx.update(bsid=id(bs), full=full, sur=sur)
    nt = " " + " ".join(re.sub(r"[^a-z0-9\- ']", " ", _norm(title)).split()) + " "
    orig = re.findall(r"[A-Za-zÀ-ÿ\-']+", title)
    found = {}
    for fnm, els in _pidx["full"].items():
        if len(els) == 1 and " " in fnm and (" " + fnm + " ") in nt:
            found[els[0]["id"]] = els[0]
    for key, els in _pidx["sur"].items():
        if len(els) == 1 and (" " + key + " ") in nt and any(_norm(w) == key and w[:1].isupper() for w in orig):
            found[els[0]["id"]] = els[0]
    return next(iter(found.values())) if len(found) == 1 else None


def _note_report(it, name, now):
    """بيسجّل تقرير مصدر عن إصابة/استبعاد لاعيب FPL، عشان لو مصدرين اتفقوا ننزل 'تقارير بتقول'."""
    if it["pub"] and now - it["pub"] > 24 * 3600:
        return
    t = it["title"].lower()
    typ = "inj" if any(w in t for w in INJ_WORDS) else "bench" if any(w in t for w in BENCH_WORDS) else None
    if not typ or _arabic_ratio(it["title"]) > 0.5:
        return
    el = _player_hit(it["title"])
    if not el:
        return
    rep_ = state.setdefault("reports", [])
    if any(r["pid"] == el["id"] and r["typ"] == typ and r["src"] == name for r in rep_):
        return
    rep_.append({"pid": el["id"], "typ": typ, "src": name, "title": it["title"], "t": it["pub"] or now})
    cut = now - 30 * 3600
    state["reports"] = [r for r in rep_ if r["t"] > cut][-200:]


_boot_polled = {"leaks": False}


def post_reports(silent=False):
    """مصدرين مختلفين (أو أكتر) على نفس اللاعيب ونفس النوع خلال 24 ساعة = تقارير بتقول (مش مؤكدة)."""
    bs = fpl_cache.get("bs")
    if not bs:
        return 0
    now = time.time()
    posted = state.setdefault("reports_posted", {})
    groups = {}
    for r in state.get("reports", []):
        groups.setdefault((r["pid"], r["typ"]), []).append(r)
    n = 0
    for (pid, typ), rs in groups.items():
        srcs = {}
        for r in rs:
            srcs.setdefault(r["src"], r)
        if len(srcs) < 2:
            continue
        if max(r["t"] for r in rs) < now - 3 * 3600:      # قديمة: غالبًا نزلت قبل إعادة التشغيل
            continue
        key = "%s|%s|%s" % (pid, typ, cairo_day())
        if key in posted:
            continue
        el = next((e for e in bs["elements"] if e["id"] == pid), None)
        if not el:
            continue
        nm = PLAYER_AR.get(el["web_name"], el["web_name"])
        team = _tn(bs, el["team"])
        lines = []
        if typ == "inj":
            lines.append("🚨 عاجل · تقارير بتقول: %s (%s) ممكن يغيب بسبب إصابة أو شك بدني" % (nm, team))
        else:
            lines.append("🚨 كل التقارير بتقول إن %s (%s) غالبًا هيبقى على الدكة" % (nm, team))
        shown = list(srcs.values())[:3]
        for r in shown:
            ar = ar_or_none(r["title"])
            lines.append("• %s%s" % (src_ar(r["src"]), (": " + ar) if ar else ""))
        lines.append("❌ مجرد توقعات من %d مصادر، مفيش حاجة رسمية." % len(srcs))
        ch = el.get("chance_of_playing_next_round")
        st = "متاح" if el.get("status") == "a" and not el.get("news") else STATUS_AR.get(el.get("status"), "في شك")
        lines.append("📡 وضعه في FPL الرسمي دلوقتي: %s%s" % (st, (" · احتمال يلعب %d%%" % ch) if ch is not None else ""))
        if el.get("news"):
            lines.append("    «%s»" % el["news"])
        posted[key] = now
        if silent:      # أول فحص بعد تشغيل جديد: بنسجّل بس عشان منكررش اللي نزل قبل إعادة التشغيل
            continue
        send("\n".join(lines))
        n += 1
    for k in [k for k, v in posted.items() if now - v > 3 * 86400]:
        del posted[k]
    if n:
        save_state()
    return n


def fpl_injury_alert(bs):
    """تنبيه إصابة رسمي لما خبر لاعيب يتغير في FPL ونسبة تملكه 3% أو أكتر (أي فريق)، ومعاه احتمال اللعب ونص FPL."""
    seen = state.setdefault("inj3_seen", {})
    first = not state.get("inj3_seeded")
    out = []
    now = time.time()
    for el in bs["elements"]:
        key = "%s|%s|%s" % (el.get("status"), el.get("news_added") or "", el.get("news") or "")
        pid = str(el["id"])
        old = seen.get(pid)
        seen[pid] = key
        if old == key:
            continue
        try:
            own = float(el.get("selected_by_percent") or 0)
        except ValueError:
            own = 0
        if own < 3.0 or not (el.get("news") or "").strip():
            continue
        low = el["news"].lower()
        if "joined" in low or "departed" in low or "transferred" in low:
            continue
        if first:        # أول تشغيل بعد إعادة تشغيل: تسجيل بس من غير نشر
            continue
        out.append((own, el))
    state["inj3_seeded"] = True
    out.sort(key=lambda x: -x[0])
    for own, el in out[:6]:
        ch = el.get("chance_of_playing_next_round")
        lines = ["🚨 تحديث إصابة من FPL الرسمي",
                 "%s (%s) · متملّك في %.1f%% من الفرق" % (PLAYER_AR.get(el["web_name"], el["web_name"]), _tn(bs, el["team"]), own),
                 "الحالة: %s" % STATUS_AR.get(el.get("status"), "في شك")]
        if ch is not None:
            lines.append("احتمال يلعب الجولة الجاية: %d%%" % ch)
        lines.append("نص FPL: «%s»" % el["news"])
        lines.append("ℹ️ ده تقدير FPL نفسه وممكن يتغير بعد المؤتمر الصحفي.")
        send("\n".join(lines))
    if out:
        save_state()
    return len(out)


def team_facts(bs, gw, teams):
    """حقايق عن الفرق من نتايج FPL الرسمية قبل الجولة (مرة لكل جولة): ما استقبلش على ملعبه، سلسلة بدون خسارة، بيسجل في كل ماتش."""
    fx = http_get_json(FPL + "fixtures/") or []
    done = [f for f in fx if f.get("finished") and f.get("team_h_score") is not None and f.get("kickoff_time")]
    done.sort(key=lambda f: f["kickoff_time"])
    next_fx = [f for f in fx if f.get("event") == gw]
    home_next = {f["team_h"] for f in next_fx}
    away_next = {f["team_a"] for f in next_fx}
    facts = []
    for tid in teams:
        hs = [f for f in done if f["team_h"] == tid]
        as_ = [f for f in done if f["team_a"] == tid]
        allm = [f for f in done if tid in (f["team_h"], f["team_a"])]
        nm = _tn(bs, tid)

        def streak(ms, pred):
            n = 0
            for f in reversed(ms):
                if pred(f):
                    n += 1
                else:
                    break
            return n
        if tid in home_next:
            n = streak(hs, lambda f: f["team_a_score"] == 0)
            if n >= 3:
                facts.append((n, "🧱 %s ما استقبلش أي هدف في آخر %d ماتشات على ملعبه" % (nm, n)))
            n = streak(hs, lambda f: f["team_h_score"] >= f["team_a_score"])
            if n >= 5:
                facts.append((n - 2, "🏟️ %s ما خسرش في آخر %d ماتشات على ملعبه" % (nm, n)))
            n = streak(hs, lambda f: f["team_h_score"] == 0)
            if n >= 2:
                facts.append((n + 1, "⚠️ %s ما سجلش على ملعبه في آخر %d ماتشات" % (nm, n)))
        if tid in away_next:
            n = streak(as_, lambda f: f["team_a_score"] >= 1)
            if n >= 4:
                facts.append((n - 1, "✈️ %s سجل في آخر %d ماتشات برا ملعبه" % (nm, n)))
            n = streak(as_, lambda f: f["team_h_score"] >= 2)
            if n >= 3:
                facts.append((n, "⚠️ %s استقبل هدفين أو أكتر في آخر %d ماتشات برا ملعبه" % (nm, n)))
        n = streak(allm, lambda f: (f["team_h"] == tid and f["team_a_score"] == 0) or (f["team_a"] == tid and f["team_h_score"] == 0))
        if n >= 3:
            facts.append((n + 1, "🧤 %s حافظ على نظافة شباكه في آخر %d ماتشات" % (nm, n)))
    if not facts:
        return None
    facts.sort(key=lambda x: -x[0])
    lines = ["📊 حقايق عن الفرق قبل الجولة %d (من نتايج FPL الرسمية)" % gw] + [t for _, t in facts[:6]]
    return "\n".join(lines)


def poll_v50_extras(bs, nxt):
    try:
        fpl_injury_alert(bs)
    except Exception as e:
        log("تنبيه إصابة FPL: %s" % e)
    try:
        if nxt and state.get("tf_gw") is None:
            state["tf_gw"] = nxt["id"]      # أول تشغيل بعد إعادة تشغيل: ما ننشرش حقايق الجولة تاني
            save_state()
        if nxt and not _quiet_hours() and state.get("tf_gw") != nxt["id"]:
            teams = _next_gw_teams(nxt["id"])
            if teams:
                msg = team_facts(bs, nxt["id"], set(teams))
                state["tf_gw"] = nxt["id"]
                if msg:
                    send(msg)
                save_state()
    except Exception as e:
        log("حقايق الفرق: %s" % e)


def main():
    global state
    if CLOUD:
        start_web()
    if not BOT_TOKEN:
        print(__doc__ or "")
        print("❌ لازم تحط توكن البوت الأول في BOT_TOKEN جوه الملف.")
        print("   افتح @BotFather في تليجرام → /newbot → خد التوكن وحطه في أول الملف.")
        sys.exit(1)

    me = tg_call("getMe")
    if not me or not me.get("ok"):
        print("❌ التوكن مش شغال. اتأكد إنك نسخته صح من BotFather.")
        sys.exit(1)
    log("البوت شغال ✅ @" + me["result"].get("username", ""))
    start_cards_thread()

    # رقم جروب صريح من الإعدادات: بيتربط مباشرة، وممنوع يتغير بعد كده
    if CHAT_ID:
        if state.get("bound") and str(state.get("chat_id")) != str(CHAT_ID) and str(state.get("migrated_from")) != str(CHAT_ID):
            print("❌ الجروب المحفوظ مختلف عن CHAT_ID. البوت مش بيغير الجروب. لو عايز تغيره امسح koora_bot_state.json بإيدك.")
            sys.exit(1)
        if not state.get("bound"):
            state["chat_id"] = str(CHAT_ID)
            state["bound"] = True
            save_state()
            send("☁️ البوت اشتغل من السحابة." if CLOUD else "⚽ بوت الكورة مع كريم شغال!\nهنشر أحداث ماتشات الدوري الإنجليزي لحظة بلحظة هنا.")

    if not state.get("owner_id") and not state.get("bound"):
        setup["code"] = "%06d" % secrets.randbelow(10 ** 6)
        print("\n🔑 كود الربط بتاعك:  %s" % setup["code"])
        print("   افتح البوت في رسالة خاصة وابعتله:  /start %s\n" % setup["code"])
    if not bound_chat():
        log("لسه مفيش جروب مربوط. بستنى /test في جروب التجربة و/go في الجروب الحقيقي...")

    last_discover = 0
    _mute["until"] = time.time() + MUTE_MIN * 60
    if FRESH_BOOT:
        log("🔇 تشغيل جديد من غير حالة: الفقرات هتسجّل اللي موجود بس لمدة %d دقايق (الماتشات الحية بتنزل عادي)" % MUTE_MIN)
    while True:
        try:
            _mute["on"] = False
            get_updates()
            if bound_chat():
                now = time.time()
                if now - last_discover > DISCOVER_MINUTES * 60:
                    discover()
                    last_discover = now
                    save_state()
                active = [(k, v) for k, v in state["matches"].items() if not v.get("done")]
                for eid, info in active:
                    poll_match(eid, info)
                _mute["on"] = FRESH_BOOT and time.time() < _mute["until"]
                if FPL_DC_ALERT:
                    poll_fpl_dc()
                if FPL_DEADLINE:
                    poll_deadline()
                try:
                    poll_gw_cards()
                except Exception as e:
                    log("كروت الجولة: %s" % e)
                if FPL_NEWS:
                    poll_fpl_news()
                if CAPTAIN_POLL:
                    poll_captain()
                if FPL_STATS:
                    poll_stat_of_day()
                if LEAKS:
                    poll_leaks_all()
                if NEWS_FEED:
                    poll_news_feed()
                poll_recap()
                poll_keepalive()
                _mute["on"] = False
                status["last_poll"] = time.time()
                if not active:
                    log("مفيش ماتشات متابعة دلوقتي، بستنى...")
            else:
                time.sleep(3)
                continue
        except Exception as e:
            log("خطأ مؤقت: %s" % e)
        # بدل النوم الأعمى: بنستنى أوامر تليجرام (long-poll) عشان /status يرد في ثواني
        end = time.time() + POLL_SECONDS
        while time.time() < end:
            try:
                get_updates(wait=min(15, max(1, int(end - time.time()))))
                if bound_chat():
                    try:
                        _mute["on"] = FRESH_BOOT and time.time() < _mute["until"]
                        poll_matchups()
                    except Exception as e:
                        log("المواجهات: %s" % e)
                    _mute["on"] = False
            except Exception as e:
                log("خطأ مؤقت: %s" % e)
                time.sleep(5)


if __name__ == "__main__":
    main()


def _norm_name(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().strip()


def _h2h_key(el):
    full = _norm_name(el.get("first_name", "") + " " + el.get("second_name", ""))
    if full in H2H_HIST:
        return full
    return H2H_ALIAS.get(_norm_name(el.get("web_name", "")))


def _h2h_line(el, opp, bs):
    k = _h2h_key(el)
    if not k:
        return None
    on = None
    for t in bs["teams"]:
        if t["id"] == opp:
            on = t["name"]
    v = H2H_HIST.get(k, {}).get(on)
    if not v:
        return None
    return "📜 سجله قدام %s في آخر موسمين كاملين: %d ماتش · %d هدف · %d أسيست" % (_tn(bs, opp), v[0], v[1], v[2])


def _flank_line(el, opp, bs):
    on = None
    for t in bs["teams"]:
        if t["id"] == opp:
            on = t["name"]
    cur = 0
    for ev in bs.get("events", []):
        if ev.get("is_current"):
            cur = max(cur, ev.get("id", 0))
    if cur and FLANK_ROUND and cur - FLANK_ROUND > 2:
        return None                      # لقطة الجبهات قديمة — ممنوع نتكلم عنها لحد ما تتحدث
    sname = SOFA_NAMES.get(on)
    ft = FLANK_TEAMS.get(sname) if sname else None
    if not ft:
        return None
    side_xg = ft["xgL"] + ft["xgR"]
    if side_xg < 3.0 or ft.get("m", 0) < 8:
        return None                      # عينة صغيرة أوي
    lsh, rsh = ft["xgL"] / side_xg, ft["xgR"] / side_xg
    if lsh >= 0.62:
        weak, wsh = "L", lsh
    elif rsh >= 0.62:
        weak, wsh = "R", rsh
    else:
        return None                      # مفيش جبهة أضعف بوضوح
    full = _norm_name(el.get("first_name", "") + " " + el.get("second_name", ""))
    web = _norm_name(el.get("web_name", ""))
    pk = full if full in FLANK_PLAYERS else (web if web in FLANK_PLAYERS else FLANK_ALIAS.get(web))
    ps = FLANK_PLAYERS.get(pk) if pk else None
    if not ps:
        return None
    pside = ps["sL"] + ps["sR"]
    pxg = ps["xgL"] + ps["xgR"]
    if pside < 8 or pxg <= 0:
        return None
    psh = (ps["xgL"] if weak == "L" else ps["xgR"]) / pxg
    if psh < 0.65:
        return None                      # اللاعيب مش بيسدد من الناحية دي
    # إحداثيات التسديد من منظور المهاجم: شمال المهاجم = الجبهة اليمنى للخصم
    side_def = "اليمنى" if weak == "L" else "اليسرى"
    side_att = "الشمال" if weak == "L" else "اليمين"
    line = "🧭 %s بيستقبل %d%% من خطورة تسديد الجبهتين من جبهته %s الموسم ده (%d ماتش حتى الجولة %d)، و%s أغلب تسديداته من ناحية %s الهجوم (نفس الناحية)" % (
        _tn(bs, opp), round(wsh * 100), side_def, ft["m"], FLANK_ROUND, el["web_name"], side_att)
    note = "%s: %d%% من خطورة الجبهتين على جبهته %s (حتى جولة %d)" % (_tn(bs, opp), round(wsh * 100), side_def, FLANK_ROUND)
    return line, note



H2H_HIST = {"alex scott": {"Arsenal": [4, 1, 0], "Wolves": [3, 1, 0], "Brighton": [3, 1, 0]}, "hwang hee-chan": {"Everton": [4, 1, 0], "Spurs": [4, 1, 0], "West Ham": [2, 1, 1]}, "joao victor gomes da silva": {"Aston Villa": [3, 1, 1], "Crystal Palace": [4, 1, 0], "Fulham": [4, 2, 1]}, "cole palmer": {"Wolves": [3, 4, 3], "Crystal Palace": [3, 1, 1], "Bournemouth": [4, 2, 0], "West Ham": [3, 1, 1], "Brighton": [2, 4, 0], "Liverpool": [3, 1, 0], "Newcastle": [4, 1, 1], "Aston Villa": [4, 2, 1], "Spurs": [3, 2, 2], "Brentford": [4, 2, 0], "Everton": [4, 1, 0], "Fulham": [3, 1, 0], "Leeds": [2, 1, 1]}, "mitoma kaoru": {"Everton": [4, 1, 0], "Man Utd": [2, 1, 2], "Chelsea": [4, 1, 0], "Spurs": [4, 1, 2], "Liverpool": [4, 1, 0], "Man City": [4, 1, 1], "Bournemouth": [4, 2, 0], "Southampton": [2, 2, 0], "West Ham": [3, 1, 0], "Brentford": [3, 1, 0]}, "chris wood": {"Bournemouth": [3, 1, 0], "Southampton": [2, 1, 1], "Wolves": [2, 2, 0], "Brighton": [2, 4, 0], "Chelsea": [4, 1, 0], "Crystal Palace": [3, 1, 0], "Leicester": [2, 3, 0], "West Ham": [3, 1, 0], "Brentford": [3, 2, 0], "Everton": [2, 1, 1]}, "milos kerkez": {"Newcastle": [4, 1, 1], "Man City": [4, 0, 2], "Brentford": [4, 1, 1], "Brighton": [4, 1, 1], "Wolves": [4, 1, 0]}, "ibrahim sangare": {"Spurs": [2, 1, 2]}, "thomas partey": {"Brentford": [2, 1, 1]}, "harry wilson": {"Brentford": [4, 4, 0], "Crystal Palace": [3, 2, 0], "Wolves": [3, 1, 0], "Spurs": [3, 2, 1], "Brighton": [3, 1, 1], "Liverpool": [3, 1, 0], "Chelsea": [4, 2, 0], "Bournemouth": [3, 1, 0], "Man City": [3, 0, 2], "Burnley": [2, 2, 2]}, "savio 'savinho' moreira de oliveira": {"Arsenal": [2, 0, 2], "Leicester": [2, 1, 2]}, "abdoulaye doucoure": {"Man Utd": [2, 1, 1]}, "alexander isak": {"Southampton": [2, 2, 1], "Spurs": [3, 3, 0], "Wolves": [2, 2, 1], "Brighton": [3, 1, 0], "Chelsea": [4, 1, 1], "Nott'm Forest": [3, 3, 1], "West Ham": [3, 1, 0], "Crystal Palace": [4, 2, 0], "Brentford": [2, 2, 0], "Leicester": [2, 1, 1], "Ipswich": [2, 4, 0], "Man Utd": [3, 1, 1]}, "jordan ayew": {"Southampton": [2, 2, 0]}, "kiernan dewsbury-hall": {"Wolves": [3, 1, 2], "West Ham": [3, 1, 0], "Nott'm Forest": [2, 1, 1], "Fulham": [2, 1, 2], "Newcastle": [2, 1, 1]}, "jefferson lerma solis": {"Brentford": [4, 0, 2]}, "bruno borges fernandes": {"Fulham": [4, 0, 2], "Brighton": [4, 2, 1], "Liverpool": [4, 0, 3], "Crystal Palace": [4, 1, 3], "Spurs": [4, 1, 1], "Aston Villa": [4, 0, 3], "Brentford": [3, 0, 2], "Chelsea": [4, 2, 1], "Leicester": [2, 2, 4], "Ipswich": [2, 0, 2], "Everton": [4, 1, 2], "Arsenal": [4, 1, 1], "Nott'm Forest": [4, 1, 3], "Man City": [4, 1, 1], "Bournemouth": [4, 2, 2], "Wolves": [3, 2, 1], "Burnley": [2, 1, 1]}, "crysencio summerville": {"Fulham": [3, 1, 0], "Spurs": [3, 1, 0], "Nott'm Forest": [3, 0, 2], "Burnley": [2, 1, 1]}, "tomas soucek": {"Crystal Palace": [3, 1, 0], "Fulham": [4, 1, 0], "Brentford": [4, 1, 0], "Man Utd": [4, 2, 0], "Everton": [3, 2, 0], "Newcastle": [4, 2, 0], "Wolves": [4, 1, 0], "Brighton": [4, 1, 0], "Burnley": [2, 1, 1]}, "lisandro martinez": {"Fulham": [3, 1, 0]}, "richarlison de andrade": {"Everton": [4, 1, 1], "Aston Villa": [4, 1, 1], "Arsenal": [3, 1, 0], "Brentford": [3, 1, 0], "Wolves": [3, 1, 1], "Nott'm Forest": [3, 1, 0], "Liverpool": [3, 2, 0]}, "josko gvardiol": {"Chelsea": [3, 1, 0], "Newcastle": [3, 1, 0], "Bournemouth": [3, 1, 0], "Man Utd": [3, 1, 0]}, "moises caicedo corozo": {"West Ham": [4, 1, 1], "Liverpool": [4, 1, 2], "Man Utd": [4, 1, 0], "Spurs": [4, 0, 2], "Brentford": [4, 1, 0]}, "carlos henrique casimiro": {"Fulham": [3, 1, 1], "Brighton": [2, 1, 1], "Aston Villa": [3, 1, 0], "West Ham": [3, 1, 1], "Chelsea": [4, 1, 0], "Newcastle": [3, 1, 0], "Nott'm Forest": [3, 1, 0], "Bournemouth": [3, 1, 0]}, "jacob murphy": {"Spurs": [4, 0, 2], "Fulham": [4, 2, 1], "Everton": [3, 1, 0], "West Ham": [4, 1, 0], "Brentford": [4, 0, 3], "Leicester": [2, 4, 0], "Ipswich": [2, 1, 2], "Nott'm Forest": [3, 1, 0], "Crystal Palace": [3, 1, 1]}, "sean longstaff": {"Bournemouth": [3, 2, 1]}, "vitalii mykolenko": {"Fulham": [4, 1, 1]}, "ryan christie": {"Southampton": [2, 1, 1], "Man Utd": [2, 1, 1], "Crystal Palace": [3, 1, 0]}, "morgan gibbs-white": {"Bournemouth": [4, 1, 0], "Southampton": [2, 1, 1], "Wolves": [4, 1, 0], "Liverpool": [4, 1, 0], "Brighton": [4, 2, 2], "West Ham": [4, 2, 0], "Man City": [4, 1, 1], "Man Utd": [4, 3, 1], "Aston Villa": [4, 1, 1], "Brentford": [4, 0, 2], "Spurs": [4, 1, 1], "Everton": [4, 1, 0], "Crystal Palace": [3, 1, 0], "Burnley": [2, 3, 0], "Sunderland": [2, 1, 1]}, "lucas bergvall": {"West Ham": [2, 1, 1]}, "danny ings": {"Fulham": [2, 1, 1]}, "jean-ricner bellegarde": {"Nott'm Forest": [4, 1, 0], "Aston Villa": [4, 1, 0], "Brentford": [3, 0, 2], "Southampton": [2, 0, 2]}, "mateo kovacic": {"Chelsea": [3, 1, 0], "Ipswich": [2, 1, 1], "Everton": [4, 1, 1]}, "nicolas dominguez": {"West Ham": [3, 1, 0]}, "phil foden": {"Chelsea": [4, 1, 0], "Fulham": [4, 2, 1], "Man Utd": [4, 1, 0], "Aston Villa": [3, 1, 0], "West Ham": [3, 1, 0], "Brentford": [3, 2, 0], "Sunderland": [2, 1, 1], "Crystal Palace": [2, 1, 2]}, "mason mount": {"Brentford": [3, 1, 0]}, "gabriel martinelli silva": {"Aston Villa": [3, 1, 0], "Man City": [4, 1, 2], "Liverpool": [4, 1, 0], "Chelsea": [4, 1, 0], "Crystal Palace": [4, 1, 1], "Brentford": [4, 1, 0]}, "yasin ayari": {"Liverpool": [4, 1, 0], "West Ham": [3, 1, 0], "Fulham": [3, 1, 1], "Spurs": [3, 1, 0], "Burnley": [2, 1, 1]}, "facundo buonanotte": {"Brentford": [3, 1, 0]}, "kai havertz": {"Wolves": [2, 1, 1], "Man City": [3, 2, 1], "Crystal Palace": [2, 1, 1]}, "yoane wissa": {"Crystal Palace": [4, 1, 1], "Southampton": [2, 2, 1], "Man City": [2, 2, 0], "Man Utd": [3, 1, 0], "Ipswich": [2, 1, 1], "Fulham": [3, 1, 1], "Bournemouth": [2, 3, 0], "Everton": [3, 1, 0], "Leicester": [2, 2, 0], "Newcastle": [2, 1, 1], "Nott'm Forest": [3, 1, 0], "Brighton": [3, 1, 2], "Arsenal": [3, 1, 0]}, "ismaila sarr": {"Brentford": [4, 1, 0], "Leicester": [2, 0, 2], "Everton": [4, 1, 1], "Liverpool": [4, 2, 1], "Nott'm Forest": [4, 2, 0], "Spurs": [3, 2, 1], "Aston Villa": [3, 4, 1], "Brighton": [4, 3, 1], "Arsenal": [4, 1, 0]}, "jarrod bowen": {"Aston Villa": [3, 1, 0], "Crystal Palace": [3, 2, 0], "Man City": [3, 0, 2], "Fulham": [3, 0, 2], "Chelsea": [4, 2, 0], "Ipswich": [2, 2, 2], "Spurs": [4, 1, 0], "Man Utd": [4, 2, 2], "Nott'm Forest": [4, 2, 0], "Everton": [4, 1, 3], "Arsenal": [4, 1, 0], "Wolves": [4, 1, 4], "Bournemouth": [4, 1, 0], "Brighton": [4, 2, 3], "Southampton": [2, 2, 0], "Sunderland": [2, 1, 1], "Leeds": [2, 1, 2]}, "mohamed salah": {"Ipswich": [2, 2, 1], "Brentford": [4, 2, 1], "Man Utd": [3, 2, 2], "Bournemouth": [4, 3, 2], "Wolves": [3, 3, 0], "Crystal Palace": [4, 1, 0], "Chelsea": [3, 1, 1], "Arsenal": [3, 1, 0], "Brighton": [3, 1, 1], "Aston Villa": [4, 3, 2], "Southampton": [2, 4, 0], "Man City": [4, 2, 2], "Newcastle": [4, 2, 4], "Fulham": [3, 1, 1], "Spurs": [3, 3, 2], "West Ham": [3, 1, 3], "Everton": [4, 2, 2]}, "ola aina": {"West Ham": [4, 1, 0], "Brentford": [4, 1, 1]}, "taiwo awoniyi": {"Brentford": [3, 1, 0], "Spurs": [3, 1, 0], "Chelsea": [2, 2, 1]}, "leandro trossard": {"Aston Villa": [4, 3, 3], "Spurs": [4, 2, 1], "Leicester": [2, 1, 2], "West Ham": [4, 2, 1], "Fulham": [4, 1, 1], "Everton": [3, 1, 0], "Crystal Palace": [3, 1, 0], "Ipswich": [2, 2, 1], "Sunderland": [2, 1, 1]}, "fabian schar": {"Crystal Palace": [3, 1, 0], "Liverpool": [3, 1, 0], "Aston Villa": [3, 1, 0]}, "nicolas jackson": {"Wolves": [2, 1, 1], "West Ham": [2, 2, 1]}, "jamie vardy": {"Spurs": [2, 2, 0], "Southampton": [2, 2, 0], "Nott'm Forest": [2, 1, 1], "Ipswich": [2, 1, 1], "Brighton": [2, 1, 1]}, "marcus tavernier": {"Nott'm Forest": [4, 2, 2], "Newcastle": [3, 2, 0], "Southampton": [2, 1, 1], "Brighton": [4, 1, 0], "Wolves": [3, 1, 1], "Spurs": [4, 1, 2], "Man Utd": [3, 1, 1]}, "mathias jensen": {"West Ham": [3, 1, 0], "Man Utd": [3, 2, 0], "Newcastle": [2, 0, 2]}, "dango ouattara": {"Nott'm Forest": [3, 3, 0], "Newcastle": [4, 1, 3], "Liverpool": [4, 1, 1], "Southampton": [2, 2, 0], "Aston Villa": [3, 2, 0], "Ipswich": [2, 1, 1], "Crystal Palace": [4, 2, 0], "Fulham": [4, 1, 0], "Burnley": [2, 1, 2]}, "tyler dibling": {"Crystal Palace": [3, 1, 0]}, "bobby de cordova-reid": {"Spurs": [2, 0, 2], "Brighton": [2, 1, 1]}, "mats wieffer": {"Newcastle": [4, 0, 2], "West Ham": [3, 1, 0]}, "tyrick mitchell": {"West Ham": [4, 1, 0]}, "micky van de ven": {"Everton": [3, 2, 1], "West Ham": [3, 1, 0]}, "callum hudson-odoi": {"Liverpool": [4, 1, 0], "Crystal Palace": [3, 1, 0], "West Ham": [4, 1, 0], "Newcastle": [3, 1, 0], "Spurs": [4, 2, 2], "Man City": [3, 1, 1]}, "rodrigo martins gomes": {"Aston Villa": [3, 1, 0], "Leicester": [2, 2, 0]}, "ezri konsa ngoyo": {"Wolves": [4, 1, 0], "Spurs": [3, 1, 0]}, "pedro porro": {"Leicester": [2, 1, 1]}, "erling haaland": {"Chelsea": [4, 2, 1], "Ipswich": [2, 4, 0], "West Ham": [4, 7, 1], "Brentford": [4, 4, 1], "Arsenal": [4, 4, 0], "Newcastle": [4, 0, 2], "Fulham": [4, 3, 2], "Wolves": [3, 2, 0], "Bournemouth": [4, 3, 0], "Brighton": [4, 4, 0], "Spurs": [4, 1, 1], "Liverpool": [3, 2, 1], "Crystal Palace": [2, 3, 0], "Man Utd": [3, 2, 0], "Everton": [3, 3, 0], "Burnley": [2, 3, 1]}, "virgil van dijk": {"Bournemouth": [4, 1, 0], "Chelsea": [4, 1, 0], "Arsenal": [4, 1, 0], "Aston Villa": [4, 2, 0], "West Ham": [4, 2, 0], "Everton": [4, 1, 0]}, "konstantinos mavropanos": {"Man City": [4, 1, 0], "Wolves": [4, 2, 0]}, "william saliba": {"Chelsea": [3, 1, 0], "Man Utd": [4, 1, 0], "Fulham": [4, 1, 0]}, "rodrigo bentancur": {"Aston Villa": [4, 1, 0], "Wolves": [4, 1, 0]}, "dominic solanke-mitchell": {"Brighton": [3, 1, 1], "Aston Villa": [2, 2, 1], "Man City": [3, 2, 1], "Liverpool": [3, 2, 1]}, "chris richards": {"Chelsea": [4, 1, 0], "Man City": [3, 1, 0]}, "rayan ait-nouri": {"Liverpool": [3, 1, 0], "Brentford": [2, 1, 1], "Brighton": [3, 1, 0], "Spurs": [4, 1, 3]}, "james justin": {"Everton": [3, 1, 0], "Arsenal": [3, 2, 0], "Wolves": [4, 1, 0]}, "joshua zirkzee": {"Crystal Palace": [4, 1, 0], "Everton": [3, 2, 0], "Wolves": [3, 1, 0]}, "martin degaard": {"Brighton": [3, 1, 0], "Chelsea": [3, 0, 2], "West Ham": [4, 1, 1], "Spurs": [2, 0, 2], "Bournemouth": [2, 0, 2], "Newcastle": [3, 0, 2]}, "jaden philogene": {"Man Utd": [2, 2, 0]}, "adam wharton": {"Spurs": [3, 0, 2]}, "michael keane": {"Fulham": [4, 2, 0]}, "anthony gordon": {"Spurs": [4, 2, 1], "Wolves": [3, 1, 0], "Man City": [3, 1, 0], "Liverpool": [4, 2, 0], "Aston Villa": [4, 1, 0], "Man Utd": [4, 1, 1], "Chelsea": [3, 1, 2], "Burnley": [2, 1, 1]}, "trent alexander-arnold": {"Newcastle": [2, 0, 2], "Spurs": [2, 0, 2]}, "jrgen strand larsen": {"Chelsea": [3, 1, 0], "Brentford": [4, 1, 1], "Man City": [4, 1, 0], "Crystal Palace": [3, 2, 1], "Southampton": [2, 2, 0], "Bournemouth": [5, 2, 0], "West Ham": [4, 1, 0], "Spurs": [4, 3, 0], "Burnley": [2, 3, 0]}, "jack harrison": {"Wolves": [3, 1, 0]}, "bukayo saka": {"Wolves": [3, 2, 3], "Aston Villa": [3, 0, 3], "Brighton": [3, 1, 2], "Spurs": [3, 0, 2], "Southampton": [2, 1, 2], "Liverpool": [3, 1, 0], "Nott'm Forest": [2, 1, 1], "West Ham": [3, 2, 3], "Fulham": [4, 2, 1], "Brentford": [3, 1, 0]}, "djed spence": {"Southampton": [2, 0, 2]}, "lucas digne": {"Fulham": [4, 0, 2], "Liverpool": [4, 0, 2]}, "matthijs de ligt": {"Spurs": [3, 1, 0]}, "jack hinshelwood": {"Nott'm Forest": [4, 1, 1], "Chelsea": [3, 1, 0], "Spurs": [3, 2, 0], "Newcastle": [3, 1, 0], "Liverpool": [4, 1, 1], "Aston Villa": [3, 0, 2], "Brentford": [3, 1, 2]}, "antoine semenyo": {"Nott'm Forest": [4, 3, 0], "Newcastle": [4, 0, 2], "Everton": [4, 1, 0], "Chelsea": [5, 1, 2], "Liverpool": [4, 2, 0], "Southampton": [2, 1, 1], "Leicester": [2, 2, 0], "Aston Villa": [4, 1, 0], "Man City": [3, 1, 0], "Brentford": [4, 1, 0], "Brighton": [3, 1, 1], "Spurs": [5, 2, 0], "Man Utd": [4, 3, 0], "Crystal Palace": [4, 1, 1], "Fulham": [4, 4, 3], "Wolves": [3, 1, 1], "Leeds": [2, 2, 0]}, "omari giraud-hutchinson": {"Aston Villa": [2, 0, 2]}, "dwight mcneil": {"Aston Villa": [2, 1, 2], "Ipswich": [2, 1, 1], "Wolves": [2, 0, 2], "Nott'm Forest": [3, 0, 2]}, "sasa lukic": {"Newcastle": [3, 1, 0], "Aston Villa": [3, 0, 2]}, "kevin de bruyne": {"Ipswich": [2, 1, 4], "Nott'm Forest": [2, 1, 1], "Crystal Palace": [2, 1, 1]}, "lucas tolentino coelho de lima": {"Aston Villa": [3, 1, 0], "Fulham": [3, 1, 0], "Nott'm Forest": [4, 1, 0], "Newcastle": [3, 1, 0], "Brighton": [4, 1, 1]}, "ibrahima konate": {"Wolves": [4, 1, 0], "Newcastle": [3, 1, 0]}, "idrissa gueye": {"Spurs": [2, 0, 2]}, "dominic calvert-lewin": {"Brighton": [4, 1, 0], "Spurs": [4, 2, 0], "Bournemouth": [4, 1, 1], "Aston Villa": [4, 1, 0], "Crystal Palace": [3, 2, 0], "Newcastle": [4, 1, 1], "Brentford": [3, 1, 0], "Wolves": [3, 2, 2], "Man City": [3, 1, 0], "Nott'm Forest": [3, 1, 0]}, "christian nrgaard": {"Wolves": [2, 1, 1], "Fulham": [3, 0, 2], "Brighton": [3, 1, 0]}, "declan rice": {"Man City": [4, 0, 2], "Bournemouth": [4, 3, 0], "Newcastle": [4, 1, 1], "West Ham": [4, 1, 0], "Man Utd": [4, 1, 2], "Crystal Palace": [3, 1, 2]}, "dejan kulusevski": {"Everton": [2, 1, 1]}, "gabriel dos santos magalhaes": {"Aston Villa": [3, 1, 0], "Spurs": [3, 1, 0], "Man City": [4, 1, 0], "Bournemouth": [3, 1, 1], "Newcastle": [3, 1, 0], "West Ham": [4, 1, 1]}, "cody gakpo": {"Ipswich": [2, 2, 1], "Man Utd": [4, 3, 0], "Bournemouth": [4, 1, 1], "Crystal Palace": [4, 0, 2], "Chelsea": [4, 1, 0], "Arsenal": [4, 1, 0], "Brighton": [3, 1, 0], "Man City": [4, 1, 0], "Newcastle": [4, 0, 2], "Fulham": [4, 2, 1], "Spurs": [3, 1, 0], "Leicester": [2, 1, 1], "West Ham": [4, 3, 1]}, "mohammed kudus": {"Fulham": [3, 1, 0], "Ipswich": [2, 2, 0], "Brighton": [3, 2, 2]}, "vitaly janelt": {"Wolves": [2, 0, 2], "Everton": [3, 0, 2], "Newcastle": [3, 1, 0]}, "adama traore": {"Leicester": [2, 1, 1], "Brentford": [2, 0, 3]}, "alexis mac allister": {"Man Utd": [4, 0, 2], "Nott'm Forest": [4, 1, 0], "Crystal Palace": [3, 0, 2], "Newcastle": [3, 1, 0], "Spurs": [4, 2, 1], "Leicester": [2, 0, 2], "West Ham": [4, 1, 1], "Everton": [4, 1, 0], "Fulham": [3, 1, 0]}, "keane lewis-potter": {"West Ham": [4, 0, 2], "Wolves": [4, 2, 2], "Arsenal": [4, 1, 0]}, "ben johnson": {"Chelsea": [2, 1, 1]}, "emile smith rowe": {"Man Utd": [4, 1, 0], "Leicester": [2, 2, 0], "Newcastle": [4, 1, 0], "Nott'm Forest": [3, 1, 0], "Man City": [4, 1, 0], "Everton": [4, 0, 2], "Crystal Palace": [4, 1, 0]}, "gabriel fernando de jesus": {"Crystal Palace": [2, 3, 1]}, "iliman ndiaye": {"Brighton": [4, 2, 0], "Spurs": [4, 1, 0], "Bournemouth": [4, 1, 0], "Leicester": [2, 2, 0], "Crystal Palace": [3, 1, 0], "Southampton": [2, 2, 0], "Arsenal": [3, 1, 0], "Chelsea": [4, 1, 0], "Man City": [4, 1, 0]}, "archie gray": {"Newcastle": [3, 1, 0], "Crystal Palace": [3, 1, 1]}, "christopher nkunku": {"Southampton": [2, 2, 2]}, "ryan gravenberch": {"Wolves": [4, 1, 0], "Chelsea": [3, 1, 0], "Aston Villa": [4, 1, 0], "Newcastle": [4, 1, 0], "West Ham": [4, 0, 2], "Everton": [4, 1, 1]}, "lewis cook": {"Everton": [3, 1, 0], "Southampton": [2, 0, 2]}, "alex iwobi": {"West Ham": [3, 2, 0], "Man City": [4, 1, 0], "Everton": [4, 1, 0], "Brentford": [4, 1, 1], "Wolves": [4, 1, 0], "Spurs": [4, 1, 1], "Brighton": [4, 2, 1], "Liverpool": [3, 1, 1], "Chelsea": [3, 1, 0], "Sunderland": [2, 1, 1]}, "matt doherty": {"Chelsea": [3, 1, 0]}, "conor bradley": {"Fulham": [2, 0, 2]}, "tom cairney": {"Brentford": [4, 1, 0], "Crystal Palace": [4, 1, 0], "Spurs": [3, 1, 0]}, "jacob ramsey": {"West Ham": [4, 1, 2], "Everton": [4, 1, 0], "Man City": [2, 0, 2]}, "andrew robertson": {"Crystal Palace": [3, 1, 0]}, "youri tielemans": {"West Ham": [4, 0, 2], "Arsenal": [4, 1, 0], "Fulham": [3, 1, 1], "Liverpool": [3, 1, 0], "Nott'm Forest": [4, 0, 2]}, "norberto bercique gomes betuncal": {"Brighton": [4, 1, 0], "Fulham": [4, 2, 0], "Brentford": [4, 2, 0], "Man Utd": [4, 1, 0], "Chelsea": [4, 2, 1], "Liverpool": [4, 2, 0], "Crystal Palace": [3, 2, 0], "Wolves": [3, 1, 0], "Newcastle": [3, 1, 0]}, "diogo dalot teixeira": {"West Ham": [3, 1, 0], "Newcastle": [4, 0, 2]}, "pape matar sarr": {"Everton": [4, 1, 0], "Brentford": [3, 1, 0], "West Ham": [3, 1, 1], "Bournemouth": [3, 1, 0]}, "danny welbeck": {"Everton": [4, 1, 1], "Man Utd": [4, 2, 0], "Nott'm Forest": [4, 2, 0], "Chelsea": [4, 3, 2], "Spurs": [3, 1, 0], "Newcastle": [4, 3, 1], "Wolves": [4, 2, 0], "Liverpool": [4, 2, 2], "Bournemouth": [4, 1, 0], "Crystal Palace": [3, 1, 0], "Brentford": [3, 3, 0], "West Ham": [3, 1, 0]}, "yankuba minteh": {"Man Utd": [4, 1, 2], "Chelsea": [4, 2, 1], "Spurs": [4, 2, 0], "Brentford": [3, 0, 2], "Newcastle": [3, 1, 0], "Wolves": [3, 1, 0], "Leeds": [2, 0, 2]}, "kevin schade": {"Crystal Palace": [4, 1, 0], "Liverpool": [4, 2, 0], "Southampton": [2, 1, 1], "West Ham": [4, 1, 1], "Man Utd": [4, 2, 1], "Bournemouth": [4, 3, 0], "Everton": [4, 0, 2], "Leicester": [2, 3, 1], "Newcastle": [3, 2, 0], "Chelsea": [4, 1, 1], "Nott'm Forest": [4, 1, 0]}, "antonee robinson": {"West Ham": [4, 0, 2], "Wolves": [3, 1, 0], "Liverpool": [4, 0, 2]}, "joao pedro junqueira de jesus": {"Man Utd": [3, 1, 0], "Arsenal": [4, 2, 0], "Nott'm Forest": [4, 1, 0], "Man City": [4, 1, 1], "Bournemouth": [4, 2, 1], "Southampton": [2, 1, 1], "Fulham": [4, 2, 1], "Leicester": [2, 2, 0], "Crystal Palace": [4, 1, 1], "West Ham": [3, 2, 3], "Brentford": [4, 1, 1], "Aston Villa": [4, 4, 3], "Wolves": [2, 1, 2], "Leeds": [2, 1, 1]}, "justin kluivert": {"Nott'm Forest": [4, 1, 1], "Newcastle": [3, 3, 1], "Chelsea": [4, 2, 0], "Arsenal": [3, 1, 1], "Brentford": [3, 1, 0], "Brighton": [3, 1, 0], "Wolves": [3, 3, 0], "Man Utd": [3, 1, 0]}, "alejandro garnacho": {"Brentford": [2, 2, 1], "Leicester": [2, 2, 0]}, "pedro lomba neto": {"Wolves": [4, 1, 1], "West Ham": [4, 2, 0], "Nott'm Forest": [3, 1, 2], "Arsenal": [4, 1, 0], "Fulham": [4, 1, 1], "Sunderland": [2, 0, 2], "Burnley": [2, 1, 1]}, "jurrien timber": {"Spurs": [4, 0, 2], "Chelsea": [4, 1, 0], "Man Utd": [4, 1, 1], "Leeds": [2, 2, 1]}, "anthony elanga": {"Liverpool": [4, 0, 2], "Brighton": [3, 0, 3], "Ipswich": [2, 2, 0], "Man Utd": [3, 1, 0], "Aston Villa": [4, 1, 0], "Brentford": [4, 1, 0], "Spurs": [4, 1, 1], "Everton": [4, 0, 2]}, "marc cucurella saseta": {"Wolves": [4, 1, 1], "West Ham": [4, 1, 1], "Man Utd": [4, 1, 0], "Brentford": [4, 1, 0]}, "cristian romero": {"Newcastle": [2, 2, 0], "West Ham": [3, 1, 1]}, "dan burn": {"Brighton": [4, 1, 0]}, "mikkel damsgaard": {"West Ham": [4, 1, 0], "Wolves": [4, 0, 3], "Man Utd": [4, 0, 2], "Fulham": [4, 1, 0], "Bournemouth": [4, 1, 1], "Leicester": [2, 0, 3], "Aston Villa": [3, 1, 0], "Burnley": [2, 2, 1]}, "luis diaz": {"Brentford": [2, 1, 1], "Man Utd": [2, 2, 0], "Bournemouth": [2, 2, 0], "Wolves": [2, 1, 1], "Arsenal": [2, 1, 1], "Spurs": [2, 3, 0], "West Ham": [2, 2, 0]}, "enzo fernandez": {"Man City": [3, 1, 0], "Crystal Palace": [4, 1, 0], "West Ham": [4, 2, 2], "Brighton": [4, 1, 0], "Liverpool": [4, 2, 0], "Leicester": [2, 1, 2], "Aston Villa": [4, 2, 1], "Spurs": [4, 3, 1], "Brentford": [4, 0, 2], "Fulham": [4, 1, 2], "Bournemouth": [3, 1, 0]}, "jeremy doku": {"Chelsea": [3, 1, 0], "Ipswich": [2, 1, 1], "Fulham": [3, 1, 2], "Wolves": [4, 0, 2], "Liverpool": [3, 1, 0], "Nott'm Forest": [3, 1, 1], "Man Utd": [4, 0, 2], "Everton": [4, 2, 1], "Burnley": [2, 0, 3]}, "kenny tete": {"Spurs": [3, 1, 0]}, "diogo teixeira da silva": {"Wolves": [2, 0, 2]}, "liam delap": {"Fulham": [4, 3, 0], "Aston Villa": [4, 3, 0], "West Ham": [4, 1, 1], "Brentford": [3, 1, 1], "Spurs": [3, 1, 1], "Bournemouth": [4, 1, 0], "Wolves": [4, 1, 0], "Chelsea": [2, 1, 1]}, "marcus rashford": {"Chelsea": [2, 0, 2], "Ipswich": [2, 1, 1]}, "james maddison": {"Man City": [2, 2, 0], "Southampton": [2, 2, 1], "Liverpool": [2, 1, 1]}, "daniel munoz": {"Brentford": [2, 0, 2]}, "bruno guimaraes rodriguez moura": {"Bournemouth": [3, 1, 0], "Spurs": [4, 1, 1], "Wolves": [4, 0, 2], "Fulham": [4, 1, 0], "Man City": [3, 0, 2], "Chelsea": [3, 1, 0], "Nott'm Forest": [4, 1, 1], "West Ham": [4, 1, 1], "Crystal Palace": [3, 1, 0], "Liverpool": [3, 1, 2], "Brentford": [4, 1, 1], "Man Utd": [3, 1, 0], "Leeds": [2, 1, 1], "Burnley": [2, 2, 0]}, "elliot anderson": {"West Ham": [4, 0, 2], "Newcastle": [4, 1, 0], "Man City": [4, 1, 0], "Man Utd": [4, 0, 3], "Spurs": [4, 1, 0]}, "bryan mbeumo": {"Crystal Palace": [4, 2, 0], "Liverpool": [4, 1, 0], "Southampton": [2, 4, 1], "Man City": [4, 1, 0], "Spurs": [4, 3, 0], "West Ham": [4, 1, 1], "Wolves": [3, 3, 0], "Ipswich": [2, 2, 1], "Fulham": [4, 1, 0], "Bournemouth": [4, 0, 2], "Everton": [4, 0, 2], "Leicester": [2, 1, 1], "Newcastle": [3, 2, 1], "Chelsea": [4, 1, 0], "Nott'm Forest": [4, 1, 0], "Brighton": [4, 5, 1], "Arsenal": [4, 2, 0]}, "matty cash": {"Arsenal": [3, 1, 1], "Brentford": [4, 1, 0], "Man City": [4, 1, 0]}, "issa diop": {"Newcastle": [4, 1, 0]}, "joelinton cassio apolinario de lira": {"Nott'm Forest": [3, 1, 0], "Aston Villa": [4, 1, 1], "Man Utd": [4, 1, 1]}, "john mcginn": {"West Ham": [4, 1, 0], "Fulham": [4, 1, 1], "Liverpool": [4, 1, 0], "Nott'm Forest": [4, 2, 1]}, "nathan collins": {"Crystal Palace": [4, 0, 2], "Wolves": [4, 1, 1], "Everton": [4, 1, 1], "Newcastle": [3, 1, 0]}, "marc guehi": {"Chelsea": [4, 1, 0], "Everton": [4, 1, 2], "Wolves": [3, 1, 0], "Fulham": [5, 1, 0], "Aston Villa": [4, 1, 0]}, "jean-philippe mateta": {"Brentford": [4, 1, 0], "West Ham": [4, 3, 0], "Chelsea": [4, 1, 0], "Leicester": [2, 3, 0], "Man Utd": [3, 3, 0], "Everton": [4, 2, 0], "Spurs": [3, 1, 0], "Fulham": [4, 1, 1], "Aston Villa": [4, 2, 1], "Newcastle": [4, 2, 0], "Brighton": [3, 1, 0], "Arsenal": [4, 2, 0], "Bournemouth": [4, 3, 0]}, "son heung-min": {"Everton": [2, 2, 0], "Brentford": [2, 0, 4], "Ipswich": [2, 0, 2], "Southampton": [2, 1, 2]}, "lewis hall": {"Man City": [4, 1, 0], "Nott'm Forest": [3, 0, 2]}, "calvin bassey": {"Nott'm Forest": [3, 1, 0]}, "matheus santos carneiro da cunha": {"Arsenal": [4, 1, 0], "Chelsea": [4, 2, 0], "Nott'm Forest": [3, 1, 0], "Aston Villa": [4, 4, 0], "Liverpool": [4, 2, 0], "Brentford": [3, 1, 0], "Brighton": [3, 2, 0], "Crystal Palace": [3, 0, 2], "Fulham": [4, 3, 1], "Bournemouth": [4, 2, 1], "Leicester": [2, 2, 2], "Man Utd": [2, 1, 2], "Spurs": [4, 1, 0]}, "amadou onana": {"West Ham": [3, 1, 0], "Bournemouth": [4, 1, 0], "Newcastle": [4, 1, 0], "Brighton": [4, 1, 0]}, "morgan rogers": {"West Ham": [4, 2, 1], "Wolves": [4, 0, 2], "Man Utd": [4, 2, 0], "Fulham": [4, 1, 1], "Bournemouth": [4, 1, 1], "Spurs": [4, 2, 1], "Liverpool": [4, 1, 1], "Crystal Palace": [4, 1, 0], "Brentford": [4, 1, 0], "Nott'm Forest": [4, 1, 2], "Man City": [3, 1, 1], "Newcastle": [4, 0, 2], "Brighton": [4, 1, 4], "Leeds": [2, 2, 0]}, "jan paul van hecke": {"Wolves": [4, 1, 0], "Fulham": [4, 1, 0], "Aston Villa": [4, 2, 0]}, "ollie watkins": {"West Ham": [4, 1, 2], "Arsenal": [4, 2, 0], "Everton": [4, 3, 0], "Wolves": [4, 1, 0], "Ipswich": [2, 2, 1], "Fulham": [4, 2, 0], "Bournemouth": [4, 1, 0], "Liverpool": [4, 3, 1], "Crystal Palace": [4, 1, 1], "Chelsea": [4, 2, 0], "Brentford": [3, 2, 1], "Nott'm Forest": [4, 1, 0], "Man City": [4, 2, 0], "Newcastle": [4, 2, 1], "Brighton": [4, 3, 1], "Sunderland": [2, 2, 1]}, "rico lewis": {"Crystal Palace": [3, 1, 0]}, "james tarkowski": {"Crystal Palace": [4, 1, 1], "Liverpool": [4, 1, 0]}, "ryan yates": {"Newcastle": [4, 1, 0], "Man Utd": [3, 0, 2]}, "amad diallo": {"Brighton": [4, 1, 1], "Liverpool": [4, 1, 1], "Southampton": [2, 3, 1], "Everton": [3, 0, 2], "Nott'm Forest": [3, 1, 1], "Man City": [3, 1, 1], "Bournemouth": [3, 1, 0], "Aston Villa": [2, 1, 1]}, "malo gusto": {"Wolves": [4, 1, 0], "Everton": [3, 1, 1]}, "rodrigo muniz carvalho": {"Newcastle": [3, 1, 1], "Wolves": [4, 1, 0], "Spurs": [3, 1, 0], "Brighton": [3, 1, 0], "Arsenal": [3, 1, 0], "Liverpool": [3, 2, 0]}, "dominik szoboszlai": {"Ipswich": [2, 1, 2], "Man Utd": [3, 1, 2], "Bournemouth": [4, 1, 1], "Arsenal": [4, 1, 1], "Brighton": [4, 1, 0], "Aston Villa": [4, 0, 2], "Man City": [4, 2, 1], "Newcastle": [4, 1, 0], "Spurs": [4, 2, 5]}, "neco williams": {"Brighton": [4, 1, 0], "Aston Villa": [4, 1, 1], "Spurs": [4, 0, 2]}, "niclas fullkrug": {"Bournemouth": [3, 1, 0], "Southampton": [2, 0, 2]}, "harvey barnes": {"Spurs": [4, 1, 0], "Wolves": [3, 1, 0], "Fulham": [3, 1, 0], "Man City": [3, 2, 0], "Brighton": [4, 1, 0], "Nott'm Forest": [4, 2, 0], "West Ham": [4, 0, 2], "Crystal Palace": [4, 1, 1], "Brentford": [4, 2, 1], "Man Utd": [4, 2, 0], "Leeds": [2, 2, 0]}, "brennan johnson": {"Man Utd": [4, 1, 2], "Brighton": [4, 1, 0], "Aston Villa": [4, 1, 0], "Ipswich": [2, 2, 0], "Man City": [4, 2, 0], "Southampton": [2, 2, 1], "Wolves": [4, 1, 1]}, "harry maguire": {"Liverpool": [4, 1, 0]}, "eberechi eze": {"West Ham": [4, 0, 2], "Chelsea": [5, 1, 1], "Nott'm Forest": [4, 1, 1], "Spurs": [4, 7, 1], "Newcastle": [4, 1, 0], "Man City": [4, 1, 1], "Brighton": [3, 0, 2], "Wolves": [3, 1, 0]}, "carlos alcaraz duran": {"Newcastle": [3, 1, 0], "Crystal Palace": [3, 1, 1]}, "kobbie mainoo": {"Liverpool": [4, 1, 0]}, "adam armstrong": {"Brentford": [3, 1, 0], "Liverpool": [2, 1, 1]}, "will hughes": {"Man City": [4, 0, 2]}, "raul jimenez": {"Ipswich": [2, 2, 0], "Newcastle": [2, 2, 0], "Nott'm Forest": [2, 1, 1]}, "ashley young": {"Crystal Palace": [2, 0, 2]}, "yves bissouma": {"West Ham": [3, 1, 0]}, "noni madueke": {"Wolves": [3, 4, 0], "Crystal Palace": [3, 1, 0], "Nott'm Forest": [4, 1, 0], "Brentford": [4, 1, 1], "Man City": [3, 1, 0], "Leeds": [2, 1, 1]}, "carlos baleba": {"Chelsea": [4, 1, 1], "Fulham": [4, 1, 0], "West Ham": [3, 1, 0]}, "darwin nunez ribeiro": {"Brentford": [2, 2, 0], "Southampton": [2, 1, 1]}, "aaron wan-bissaka": {"Chelsea": [4, 0, 2], "Newcastle": [4, 1, 1], "Arsenal": [4, 1, 1]}, "nikola milenkovic": {"West Ham": [4, 1, 0], "Newcastle": [4, 1, 0], "Ipswich": [2, 1, 1], "Man Utd": [4, 1, 0], "Aston Villa": [4, 1, 0]}, "riccardo calafiori": {"Man City": [3, 1, 0], "Leeds": [2, 0, 2]}, "joao pedro ferreira silva": {"Brighton": [2, 1, 1], "Ipswich": [2, 1, 1]}, "francisco evanilson de lima barbosa": {"Liverpool": [3, 1, 0], "Arsenal": [4, 2, 2], "Aston Villa": [4, 1, 0], "Man City": [4, 1, 0], "Brentford": [4, 1, 0], "Wolves": [3, 0, 3], "Spurs": [4, 3, 0], "West Ham": [4, 2, 1], "Man Utd": [4, 1, 2], "Fulham": [4, 1, 0], "Sunderland": [2, 1, 1]}, "ilkay gundogan": {"Fulham": [2, 1, 1], "Bournemouth": [2, 0, 2]}, "wilson odobert": {"West Ham": [3, 1, 0]}, "james mcatee": {"Newcastle": [2, 1, 1]}, "jack grealish": {"Brentford": [2, 0, 2], "Wolves": [3, 0, 2], "Crystal Palace": [3, 1, 0]}, "julio enciso": {"Chelsea": [2, 1, 1]}, "georginio rutter": {"Man Utd": [4, 1, 0], "Chelsea": [4, 1, 1], "Spurs": [3, 2, 2], "Newcastle": [3, 0, 2], "Bournemouth": [4, 0, 2], "West Ham": [3, 1, 0]}, "kieran trippier": {"Ipswich": [2, 0, 2]}, "john stones": {"Arsenal": [3, 1, 0]}, "mateus goncalo espanha fernandes": {"Arsenal": [4, 0, 2], "Liverpool": [4, 1, 0], "Aston Villa": [4, 1, 0], "Spurs": [4, 1, 1], "Leeds": [2, 1, 1]}, "ross barkley": {"Man Utd": [3, 1, 0], "Bournemouth": [3, 2, 0]}, "goncalo manuel ganchinho guedes": {"Leicester": [2, 1, 1]}, "bilal el khannouss": {"West Ham": [2, 1, 1]}, "sandro tonali": {"Chelsea": [3, 1, 0], "Brentford": [4, 1, 0], "Man Utd": [4, 1, 0]}, "andre trindade da costa neto": {"Liverpool": [4, 1, 0]}, "curtis jones": {"Chelsea": [4, 1, 1], "Newcastle": [4, 1, 0], "Brentford": [3, 1, 0]}, "lesley ugochukwu": {"Fulham": [4, 1, 0], "West Ham": [4, 1, 1], "Aston Villa": [3, 1, 1]}, "jadon sancho": {"Bournemouth": [4, 0, 2], "West Ham": [3, 0, 2], "Brighton": [3, 0, 2], "Spurs": [3, 1, 0]}, "james garner": {"Brighton": [3, 1, 0], "Nott'm Forest": [3, 1, 1]}, "jake o'brien": {"Brentford": [3, 1, 1], "West Ham": [3, 1, 0], "Man City": [3, 1, 0]}, "felipe rodrigues da silva": {"Man Utd": [3, 1, 0]}, "george hirst": {"Brentford": [2, 1, 1]}, "enes unal": {"West Ham": [3, 2, 0]}, "ethan nwaneri": {"Nott'm Forest": [3, 1, 0]}, "emiliano buendia stati": {"Fulham": [3, 1, 1], "Spurs": [2, 2, 0]}, "maxence lacroix": {"Man Utd": [4, 1, 1], "Man City": [4, 1, 0]}, "eddie nketiah": {"Liverpool": [3, 1, 0], "Wolves": [3, 2, 0]}, "william osula": {"Brighton": [3, 1, 0], "Bournemouth": [3, 1, 0], "Liverpool": [3, 1, 0], "West Ham": [2, 2, 0]}, "brajan gruda": {"Wolves": [3, 1, 0], "Man City": [4, 1, 0], "West Ham": [4, 0, 2]}, "trevoh chalobah": {"Wolves": [4, 1, 1], "Brighton": [4, 1, 0], "West Ham": [3, 1, 0]}, "mikel merino": {"Liverpool": [2, 2, 0]}, "david brooks": {"Brighton": [3, 1, 0], "Chelsea": [3, 1, 0]}, "reece james": {"Newcastle": [4, 1, 0], "Man Utd": [3, 0, 2], "Arsenal": [4, 0, 2], "Bournemouth": [3, 1, 0], "Nott'm Forest": [2, 1, 1]}, "tyler adams": {"Man City": [4, 1, 0], "Nott'm Forest": [3, 0, 3]}, "boubacar kamara": {"Spurs": [3, 1, 0]}, "justin devenny": {"Aston Villa": [3, 1, 0]}, "callum wilson": {"Brighton": [3, 0, 2], "Bournemouth": [2, 2, 0]}, "igor thiago nascimento rodrigues": {"Everton": [3, 5, 0], "Newcastle": [3, 3, 0], "Man Utd": [3, 2, 0], "Wolves": [3, 1, 0], "Sunderland": [2, 3, 0], "West Ham": [2, 2, 0], "Burnley": [2, 3, 0]}, "ryan sessegnon": {"Spurs": [4, 1, 0], "Wolves": [2, 2, 1], "Aston Villa": [3, 1, 0]}, "armando broja": {"Bournemouth": [3, 1, 0]}, "josh king": {"Burnley": [2, 1, 1]}, "lewis miley": {"Crystal Palace": [2, 0, 2]}, "tyrique george": {"Fulham": [3, 1, 0]}, "nico o'reilly": {"Newcastle": [3, 2, 0], "Everton": [3, 1, 1]}, "omar marmoush": {"Newcastle": [3, 3, 1], "Brighton": [2, 1, 2], "Crystal Palace": [3, 2, 0], "Wolves": [3, 1, 0], "Bournemouth": [3, 1, 0]}, "donyell malen": {"Brighton": [2, 2, 0]}, "michael kayode": {"Wolves": [3, 1, 0]}, "mathys tel": {"Man Utd": [3, 1, 0], "Wolves": [3, 1, 0], "Leeds": [2, 2, 0]}, "marshall munetsi": {"Everton": [2, 1, 1]}, "patrick dorgu": {"Man City": [3, 1, 0], "Brighton": [2, 1, 1]}, "mateus mane": {"West Ham": [2, 1, 1]}, "marcos senesi baron": {"Spurs": [2, 0, 2], "Leeds": [2, 0, 2]}, "thierno barry": {"Man City": [2, 2, 0], "Nott'm Forest": [2, 2, 0]}, "brenden aaronson": {"Newcastle": [2, 2, 0], "Man Utd": [2, 1, 1]}, "joao maria lobo alves palhares costa palhinha goncalves": {"Wolves": [2, 2, 0]}, "junior kroupi": {"Wolves": [3, 1, 0], "Spurs": [3, 1, 0], "Leeds": [3, 3, 0], "Crystal Palace": [3, 5, 0], "Nott'm Forest": [3, 2, 0], "Man Utd": [2, 2, 0], "Arsenal": [2, 2, 0]}, "habib diarra": {"Burnley": [2, 1, 1]}, "anton stach": {"Everton": [2, 0, 2], "Aston Villa": [2, 1, 1], "Liverpool": [2, 1, 1]}, "enzo le fee": {"Everton": [2, 1, 2], "Bournemouth": [2, 1, 1]}, "tijjani reijnders": {"Wolves": [2, 1, 1]}, "zian flemming": {"Wolves": [2, 3, 0], "Brentford": [2, 2, 0]}, "daniel ballard": {"Arsenal": [2, 1, 1]}, "viktor gyokeres": {"Leeds": [2, 3, 0], "Fulham": [2, 2, 1], "Everton": [2, 2, 0]}, "hugo ekitike": {"Bournemouth": [2, 1, 1], "Newcastle": [2, 3, 0], "West Ham": [2, 1, 2], "Leeds": [2, 2, 0], "Brighton": [2, 2, 0]}, "matheus nunes": {"Burnley": [2, 1, 1], "Liverpool": [2, 0, 2]}, "benjamin sesko": {"Burnley": [2, 2, 0], "Brentford": [2, 2, 0]}, "jayden bogle": {"Chelsea": [2, 0, 2]}, "florian wirtz": {"Newcastle": [2, 1, 1], "Fulham": [2, 1, 1]}, "lukas nmecha": {"Chelsea": [2, 1, 1]}, "loum tchaouna": {"Leeds": [2, 2, 0]}, "diego gomez amarilla": {"Leeds": [2, 2, 0]}, "wilson isidor": {"Aston Villa": [2, 2, 0]}, "maxim de cuyper": {"Chelsea": [2, 1, 1], "Wolves": [2, 0, 2]}, "estevao almeida de oliveira goncalves": {"Crystal Palace": [2, 1, 1]}, "bernardo mota veiga de carvalho e silva": {"Liverpool": [2, 1, 1]}, "hannibal mejbri": {"Brentford": [2, 0, 2]}, "daniel munoz mejia": {"Bournemouth": [2, 0, 2]}, "rayan cherki": {"Bournemouth": [2, 0, 2], "Sunderland": [2, 0, 2], "Crystal Palace": [2, 0, 2], "Nott'm Forest": [2, 1, 2], "Chelsea": [2, 0, 2]}, "martin zubimendi ibanez": {"Nott'm Forest": [2, 2, 0], "Sunderland": [2, 1, 1]}, "jaidon anthony": {"Sunderland": [2, 1, 1], "Man Utd": [2, 2, 0], "Brentford": [2, 1, 2]}, "igor jesus maciel da cruz": {"Sunderland": [2, 1, 2], "Man City": [2, 0, 2]}, "raul jimenez rodriguez": {"Sunderland": [2, 3, 0]}, "malick thiaw": {"Everton": [2, 2, 0]}, "omari hutchinson": {"Leeds": [2, 0, 3]}, "noah okafor": {"Wolves": [2, 2, 1], "Chelsea": [2, 1, 1], "Man Utd": [2, 2, 0]}, "evann guessand": {"Brighton": [2, 0, 3]}, "nordi mukiele": {"Wolves": [2, 2, 0]}, "alejandro garnacho ferreyra": {"Wolves": [2, 0, 2]}, "savio moreira de oliveira": {"Crystal Palace": [2, 1, 1]}, "ladislav krejci": {"Burnley": [2, 0, 2]}, "nick woltemade": {"Chelsea": [2, 2, 0]}, "xavi simons": {"Brighton": [2, 1, 1]}, "tolu arokodare": {"Liverpool": [2, 0, 2]}, "brian brobbey": {"Chelsea": [2, 0, 2]}, "samuel chukwueze": {"Man City": [2, 2, 0]}}
H2H_ALIAS = {"scott": "alex scott", "hee-chan": "hwang hee-chan", "palmer": "cole palmer", "kaoru": "mitoma kaoru", "wood": "chris wood", "kerkez": "milos kerkez", "sangare": "ibrahim sangare", "partey": "thomas partey", "doucoure": "abdoulaye doucoure", "isak": "alexander isak", "ayew": "jordan ayew", "dewsbury-hall": "kiernan dewsbury-hall", "solis": "jefferson lerma solis", "summerville": "crysencio summerville", "soucek": "tomas soucek", "martinez": "lisandro martinez", "andrade": "richarlison de andrade", "gvardiol": "josko gvardiol", "corozo": "moises caicedo corozo", "casimiro": "carlos henrique casimiro", "murphy": "jacob murphy", "longstaff": "sean longstaff", "mykolenko": "vitalii mykolenko", "christie": "ryan christie", "gibbs-white": "morgan gibbs-white", "bergvall": "lucas bergvall", "ings": "danny ings", "bellegarde": "jean-ricner bellegarde", "kovacic": "mateo kovacic", "dominguez": "nicolas dominguez", "foden": "phil foden", "mount": "mason mount", "ayari": "yasin ayari", "buonanotte": "facundo buonanotte", "havertz": "kai havertz", "wissa": "yoane wissa", "bowen": "jarrod bowen", "salah": "mohamed salah", "aina": "ola aina", "awoniyi": "taiwo awoniyi", "trossard": "leandro trossard", "schar": "fabian schar", "jackson": "nicolas jackson", "vardy": "jamie vardy", "tavernier": "marcus tavernier", "jensen": "mathias jensen", "ouattara": "dango ouattara", "dibling": "tyler dibling", "cordova-reid": "bobby de cordova-reid", "wieffer": "mats wieffer", "mitchell": "tyrick mitchell", "ven": "micky van de ven", "hudson-odoi": "callum hudson-odoi", "gomes": "rodrigo martins gomes", "ngoyo": "ezri konsa ngoyo", "porro": "pedro porro", "haaland": "erling haaland", "dijk": "virgil van dijk", "mavropanos": "konstantinos mavropanos", "saliba": "william saliba", "bentancur": "rodrigo bentancur", "solanke-mitchell": "dominic solanke-mitchell", "richards": "chris richards", "ait-nouri": "rayan ait-nouri", "justin": "james justin", "zirkzee": "joshua zirkzee", "degaard": "martin degaard", "philogene": "jaden philogene", "wharton": "adam wharton", "keane": "michael keane", "gordon": "anthony gordon", "alexander-arnold": "trent alexander-arnold", "larsen": "jrgen strand larsen", "harrison": "jack harrison", "saka": "bukayo saka", "spence": "djed spence", "digne": "lucas digne", "ligt": "matthijs de ligt", "hinshelwood": "jack hinshelwood", "semenyo": "antoine semenyo", "giraud-hutchinson": "omari giraud-hutchinson", "mcneil": "dwight mcneil", "lukic": "sasa lukic", "bruyne": "kevin de bruyne", "lima": "lucas tolentino coelho de lima", "konate": "ibrahima konate", "gueye": "idrissa gueye", "calvert-lewin": "dominic calvert-lewin", "nrgaard": "christian nrgaard", "rice": "declan rice", "kulusevski": "dejan kulusevski", "magalhaes": "gabriel dos santos magalhaes", "gakpo": "cody gakpo", "kudus": "mohammed kudus", "janelt": "vitaly janelt", "traore": "adama traore", "allister": "alexis mac allister", "lewis-potter": "keane lewis-potter", "rowe": "emile smith rowe", "ndiaye": "iliman ndiaye", "gray": "archie gray", "nkunku": "christopher nkunku", "gravenberch": "ryan gravenberch", "cook": "lewis cook", "iwobi": "alex iwobi", "doherty": "matt doherty", "bradley": "conor bradley", "cairney": "tom cairney", "ramsey": "jacob ramsey", "robertson": "andrew robertson", "tielemans": "youri tielemans", "betuncal": "norberto bercique gomes betuncal", "teixeira": "diogo dalot teixeira", "welbeck": "danny welbeck", "minteh": "yankuba minteh", "schade": "kevin schade", "robinson": "antonee robinson", "kluivert": "justin kluivert", "garnacho": "alejandro garnacho", "timber": "jurrien timber", "elanga": "anthony elanga", "saseta": "marc cucurella saseta", "romero": "cristian romero", "burn": "dan burn", "damsgaard": "mikkel damsgaard", "diaz": "luis diaz", "fernandez": "enzo fernandez", "doku": "jeremy doku", "tete": "kenny tete", "delap": "liam delap", "rashford": "marcus rashford", "maddison": "james maddison", "munoz": "daniel munoz", "moura": "bruno guimaraes rodriguez moura", "anderson": "elliot anderson", "mbeumo": "bryan mbeumo", "cash": "matty cash", "diop": "issa diop", "lira": "joelinton cassio apolinario de lira", "mcginn": "john mcginn", "collins": "nathan collins", "guehi": "marc guehi", "mateta": "jean-philippe mateta", "heung-min": "son heung-min", "hall": "lewis hall", "bassey": "calvin bassey", "cunha": "matheus santos carneiro da cunha", "onana": "amadou onana", "rogers": "morgan rogers", "hecke": "jan paul van hecke", "watkins": "ollie watkins", "lewis": "rico lewis", "tarkowski": "james tarkowski", "yates": "ryan yates", "diallo": "amad diallo", "gusto": "malo gusto", "carvalho": "rodrigo muniz carvalho", "szoboszlai": "dominik szoboszlai", "williams": "neco williams", "fullkrug": "niclas fullkrug", "barnes": "harvey barnes", "maguire": "harry maguire", "eze": "eberechi eze", "duran": "carlos alcaraz duran", "mainoo": "kobbie mainoo", "armstrong": "adam armstrong", "hughes": "will hughes", "jimenez": "raul jimenez", "young": "ashley young", "bissouma": "yves bissouma", "madueke": "noni madueke", "baleba": "carlos baleba", "ribeiro": "darwin nunez ribeiro", "wan-bissaka": "aaron wan-bissaka", "milenkovic": "nikola milenkovic", "calafiori": "riccardo calafiori", "barbosa": "francisco evanilson de lima barbosa", "gundogan": "ilkay gundogan", "odobert": "wilson odobert", "mcatee": "james mcatee", "grealish": "jack grealish", "enciso": "julio enciso", "rutter": "georginio rutter", "trippier": "kieran trippier", "stones": "john stones", "barkley": "ross barkley", "guedes": "goncalo manuel ganchinho guedes", "khannouss": "bilal el khannouss", "tonali": "sandro tonali", "jones": "curtis jones", "ugochukwu": "lesley ugochukwu", "sancho": "jadon sancho", "garner": "james garner", "o'brien": "jake o'brien", "hirst": "george hirst", "unal": "enes unal", "nwaneri": "ethan nwaneri", "stati": "emiliano buendia stati", "lacroix": "maxence lacroix", "nketiah": "eddie nketiah", "osula": "william osula", "gruda": "brajan gruda", "chalobah": "trevoh chalobah", "merino": "mikel merino", "brooks": "david brooks", "james": "reece james", "adams": "tyler adams", "kamara": "boubacar kamara", "devenny": "justin devenny", "rodrigues": "igor thiago nascimento rodrigues", "sessegnon": "ryan sessegnon", "broja": "armando broja", "king": "josh king", "miley": "lewis miley", "george": "tyrique george", "o'reilly": "nico o'reilly", "marmoush": "omar marmoush", "malen": "donyell malen", "kayode": "michael kayode", "tel": "mathys tel", "munetsi": "marshall munetsi", "dorgu": "patrick dorgu", "mane": "mateus mane", "baron": "marcos senesi baron", "barry": "thierno barry", "aaronson": "brenden aaronson", "kroupi": "junior kroupi", "diarra": "habib diarra", "stach": "anton stach", "fee": "enzo le fee", "reijnders": "tijjani reijnders", "flemming": "zian flemming", "ballard": "daniel ballard", "gyokeres": "viktor gyokeres", "ekitike": "hugo ekitike", "nunes": "matheus nunes", "sesko": "benjamin sesko", "bogle": "jayden bogle", "wirtz": "florian wirtz", "nmecha": "lukas nmecha", "tchaouna": "loum tchaouna", "amarilla": "diego gomez amarilla", "isidor": "wilson isidor", "cuyper": "maxim de cuyper", "mejbri": "hannibal mejbri", "mejia": "daniel munoz mejia", "cherki": "rayan cherki", "ibanez": "martin zubimendi ibanez", "anthony": "jaidon anthony", "cruz": "igor jesus maciel da cruz", "rodriguez": "raul jimenez rodriguez", "thiaw": "malick thiaw", "hutchinson": "omari hutchinson", "okafor": "noah okafor", "guessand": "evann guessand", "mukiele": "nordi mukiele", "ferreyra": "alejandro garnacho ferreyra", "krejci": "ladislav krejci", "woltemade": "nick woltemade", "simons": "xavi simons", "arokodare": "tolu arokodare", "brobbey": "brian brobbey", "chukwueze": "samuel chukwueze"}
FLANK_TEAMS = {"Coventry City": {"xgL": 2.3418141864240245, "xgC": 14.570071577171994, "xgR": 2.4538495643064455, "gL": 4, "gC": 17, "gR": 3, "sL": 45, "sC": 106, "sR": 47, "m": 12}, "Arsenal": {"xgL": 1.853187368251369, "xgC": 6.650309061670317, "xgR": 1.756473995745177, "gL": 1, "gC": 6, "gR": 2, "sL": 32, "sC": 61, "sR": 41, "m": 12}, "Hull City": {"xgL": 1.978546286001802, "xgC": 13.50512581043093, "xgR": 2.4374452405609213, "gL": 3, "gC": 7, "gR": 3, "sL": 44, "sC": 85, "sR": 47, "m": 12}, "Manchester United": {"xgL": 1.696994042024017, "xgC": 20.24849413343072, "xgR": 2.778160229325299, "gL": 1, "gC": 22, "gR": 4, "sL": 30, "sC": 95, "sR": 33, "m": 12}, "Everton": {"xgL": 2.2702220948413014, "xgC": 13.33093031495812, "xgR": 2.6446571964770618, "gL": 1, "gC": 13, "gR": 1, "sL": 36, "sC": 106, "sR": 47, "m": 12}, "Crystal Palace": {"xgL": 2.3788766087964186, "xgC": 20.875181902199998, "xgR": 2.354223585221912, "gL": 5, "gC": 23, "gR": 1, "sL": 54, "sC": 124, "sR": 34, "m": 12}, "Ipswich Town": {"xgL": 2.453465542756014, "xgC": 19.59779306598155, "xgR": 2.623481579590584, "gL": 3, "gC": 16, "gR": 5, "sL": 36, "sC": 121, "sR": 41, "m": 12}, "Sunderland": {"xgL": 2.5759953651577305, "xgC": 14.77143284123538, "xgR": 1.179364976473152, "gL": 5, "gC": 13, "gR": 1, "sL": 39, "sC": 91, "sR": 31, "m": 12}, "Leeds United": {"xgL": 1.2104360670782683, "xgC": 11.805756746791282, "xgR": 0.884930732659997, "gL": 1, "gC": 8, "gR": 0, "sL": 31, "sC": 95, "sR": 28, "m": 12}, "Nottingham Forest": {"xgL": 1.6421904321759961, "xgC": 12.38111425004899, "xgR": 1.2673101136460914, "gL": 3, "gC": 13, "gR": 1, "sL": 25, "sC": 78, "sR": 25, "m": 12}, "Tottenham Hotspur": {"xgL": 1.642947390675548, "xgC": 9.719290522897223, "xgR": 1.9076257022097733, "gL": 2, "gC": 8, "gR": 1, "sL": 28, "sC": 84, "sR": 31, "m": 12}, "Brentford": {"xgL": 2.4023592928424535, "xgC": 12.567359431762977, "xgR": 2.531707661226396, "gL": 2, "gC": 8, "gR": 1, "sL": 49, "sC": 92, "sR": 43, "m": 12}, "Aston Villa": {"xgL": 2.764493864029648, "xgC": 14.634226148986809, "xgR": 1.9782577706500941, "gL": 1, "gC": 18, "gR": 0, "sL": 46, "sC": 104, "sR": 36, "m": 12}, "Brighton & Hove Albion": {"xgL": 1.551485164090992, "xgC": 13.342394665853673, "xgR": 1.7917987797409292, "gL": 0, "gC": 10, "gR": 0, "sL": 32, "sC": 74, "sR": 25, "m": 12}, "Bournemouth": {"xgL": 1.087724004872145, "xgC": 12.437009315083918, "xgR": 1.3722696732729656, "gL": 3, "gC": 10, "gR": 2, "sL": 25, "sC": 74, "sR": 31, "m": 12}, "Manchester City": {"xgL": 1.2496169502846857, "xgC": 12.144156679549809, "xgR": 2.1320119276642857, "gL": 2, "gC": 12, "gR": 2, "sL": 21, "sC": 71, "sR": 31, "m": 12}, "Newcastle United": {"xgL": 1.83807207364588, "xgC": 15.61244437758175, "xgR": 2.8840907542035072, "gL": 2, "gC": 14, "gR": 2, "sL": 41, "sC": 106, "sR": 58, "m": 12}, "Liverpool FC": {"xgL": 2.0186451179906664, "xgC": 10.093233967277392, "xgR": 2.4128413451835478, "gL": 3, "gC": 7, "gR": 1, "sL": 42, "sC": 79, "sR": 33, "m": 12}, "Chelsea": {"xgL": 1.634590177796775, "xgC": 15.639404052984723, "xgR": 2.22391906566917, "gL": 1, "gC": 18, "gR": 4, "sL": 25, "sC": 92, "sR": 38, "m": 12}, "Fulham": {"xgL": 2.715907595586029, "xgC": 12.803271691353583, "xgR": 2.107175039127465, "gL": 5, "gC": 7, "gR": 3, "sL": 33, "sC": 94, "sR": 36, "m": 12}}
FLANK_PLAYERS = {"Eberechi Eze": {"xgL": 0.085885429754853, "xgC": 0.627903122454885, "xgR": 0, "sL": 3, "sC": 4, "sR": 0}, "Mikel Merino": {"xgL": 0.11021643690765001, "xgC": 0.666512086987495, "xgR": 0.056759357452393, "sL": 3, "sC": 6, "sR": 1}, "Jack Rudoni": {"xgL": 0.280555235221979, "xgC": 1.715474305713168, "xgR": 0.27250068448484, "sL": 4, "sC": 8, "sR": 6}, "Gabriel Magalhães": {"xgL": 0.062227318063378, "xgC": 1.4052987173199702, "xgR": 0, "sL": 2, "sC": 7, "sR": 0}, "Martin Ødegaard": {"xgL": 0, "xgC": 2.0547889173030893, "xgR": 0.33402325212955297, "sL": 0, "sC": 10, "sR": 6}, "Bobby Thomas": {"xgL": 0, "xgC": 0.584024211391807, "xgR": 0.018283594399691, "sL": 0, "sC": 13, "sR": 1}, "Christos Tzolis": {"xgL": 0.151010541245341, "xgC": 0.297885429114107, "xgR": 0, "sL": 5, "sC": 4, "sR": 0}, "Bukayo Saka": {"xgL": 0.056320894509554, "xgC": 3.0965560395658054, "xgR": 0.465629160404206, "sL": 1, "sC": 9, "sR": 7}, "Myles Lewis-Skelly": {"xgL": 0.106513805687427, "xgC": 0.023120583966374, "xgR": 0.099926922470331, "sL": 2, "sC": 1, "sR": 2}, "Declan Rice": {"xgL": 0.060422757640481, "xgC": 0.33196373283863, "xgR": 0.19846821576357, "sL": 3, "sC": 6, "sR": 4}, "Loum Tchaouna": {"xgL": 0.1623053080402298, "xgC": 0.040484275668859995, "xgR": 0.190833315253258, "sL": 2, "sC": 2, "sR": 3}, "Riccardo Calafiori": {"xgL": 0, "xgC": 1.218048322945833, "xgR": 0.042483955621719, "sL": 0, "sC": 9, "sR": 1}, "Ben White": {"xgL": 0, "xgC": 0.17702578008175, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Kai Havertz": {"xgL": 0.328470449894666, "xgC": 2.788837540894745, "xgR": 0.335966505110263, "sL": 3, "sC": 11, "sR": 5}, "Harry Maguire": {"xgL": 0.024038115516305, "xgC": 0.610385753214357, "xgR": 0.180157771334052, "sL": 1, "sC": 7, "sR": 6}, "Benjamin Šeško": {"xgL": 0, "xgC": 0.381842944771048, "xgR": 0, "sL": 0, "sC": 4, "sR": 0}, "Bruno Fernandes": {"xgL": 0.9746582182124219, "xgC": 2.855455224479735, "xgR": 0.707562102936205, "sL": 15, "sC": 12, "sR": 12}, "Kobbie Mainoo": {"xgL": 0.096719151362777, "xgC": 0.389327773824333, "xgR": 0, "sL": 2, "sC": 8, "sR": 0}, "Matheus Cunha": {"xgL": 0.266779030673207, "xgC": 1.2173455823212769, "xgR": 0.2439597658813, "sL": 7, "sC": 10, "sR": 6}, "Bryan Mbeumo": {"xgL": 0.6866233050823249, "xgC": 2.7712389137595927, "xgR": 1.313713360577823, "sL": 4, "sC": 12, "sR": 16}, "Ryan Giles": {"xgL": 0.021029138937593, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Cody Drameh": {"xgL": 0, "xgC": 0, "xgR": 0.047543499618769, "sL": 0, "sC": 0, "sR": 1}, "Noussair Mazraoui": {"xgL": 0, "xgC": 0.22428438067436, "xgR": 0.017329499125481, "sL": 0, "sC": 1, "sR": 1}, "Mohamed Belloumi": {"xgL": 0.176896018907431, "xgC": 1.74314474873245, "xgR": 0.3979564895853389, "sL": 3, "sC": 15, "sR": 10}, "Ayden Heaven": {"xgL": 0, "xgC": 0.121235623955726, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Patrick Dorgu": {"xgL": 0.244624182581903, "xgC": 1.5529704466462109, "xgR": 0, "sL": 3, "sC": 7, "sR": 0}, "Nobel Mendy": {"xgL": 0.056506184861064, "xgC": 0.587741694413122, "xgR": 0, "sL": 3, "sC": 3, "sR": 0}, "Youri Tielemans": {"xgL": 0.025738675147295, "xgC": 0.9337079245597151, "xgR": 0.067942537367344, "sL": 1, "sC": 9, "sR": 3}, "Semi Ajayi": {"xgL": 0.0086958780884743, "xgC": 0.76292511820794, "xgR": 0.0091207921504974, "sL": 1, "sC": 3, "sR": 1}, "Oliver McBurnie": {"xgL": 0.055148998275399, "xgC": 3.358432801479095, "xgR": 0.051920175552368, "sL": 2, "sC": 13, "sR": 1}, "Yéremy Pino": {"xgL": 0.30813194252550696, "xgC": 1.752373717725276, "xgR": 0.050157029181719, "sL": 7, "sC": 9, "sR": 1}, "Carlos Alcaraz": {"xgL": 0.052479447796941, "xgC": 0.138670966029167, "xgR": 0.016562828794122, "sL": 2, "sC": 2, "sR": 1}, "Beto": {"xgL": 0, "xgC": 0.048363693058491, "xgR": 0.037481728941202, "sL": 0, "sC": 1, "sR": 1}, "Jørgen Strand Larsen": {"xgL": 0.034047450870275, "xgC": 2.288246873766182, "xgR": 0.1596859269775442, "sL": 1, "sC": 10, "sR": 5}, "Jaydee Canvot": {"xgL": 0, "xgC": 0, "xgR": 0.047334630042315, "sL": 0, "sC": 1, "sR": 1}, "Tyrique George": {"xgL": 0.516530195251105, "xgC": 0, "xgR": 0.037010721862316, "sL": 15, "sC": 0, "sR": 1}, "Evann Guessand": {"xgL": 0.015321367420256, "xgC": 0.125409327447414, "xgR": 0, "sL": 1, "sC": 2, "sR": 0}, "Iliman Ndiaye": {"xgL": 0.036688107065857, "xgC": 1.1932177282869842, "xgR": 0.6077988492324968, "sL": 2, "sC": 6, "sR": 10}, "Thierno Barry": {"xgL": 0.3219940662384, "xgC": 6.638799954205767, "xgR": 0.60299520939588, "sL": 1, "sC": 32, "sR": 6}, "Kiernan Dewsbury-Hall": {"xgL": 0.5025647114962369, "xgC": 1.3316345298662768, "xgR": 0.17100163269788002, "sL": 9, "sC": 14, "sR": 5}, "Hayden Hackney": {"xgL": 0.0481849750503896, "xgC": 0.088495694100857, "xgR": 0, "sL": 2, "sC": 3, "sR": 0}, "Daniel Muñoz": {"xgL": 0, "xgC": 0.824827764183276, "xgR": 0.233030272647739, "sL": 0, "sC": 5, "sR": 5}, "Jean-Philippe Mateta": {"xgL": 0.039982084184885, "xgC": 2.15385586023331, "xgR": 0, "sL": 1, "sC": 5, "sR": 0}, "James Tarkowski": {"xgL": 0.018617000430822, "xgC": 0.064642681740224, "xgR": 0.095090672373772, "sL": 1, "sC": 2, "sR": 1}, "Eddie Nketiah": {"xgL": 0.282191988080736, "xgC": 1.871863199436665, "xgR": 0, "sL": 2, "sC": 5, "sR": 0}, "Dwight McNeil": {"xgL": 0.11231861263513501, "xgC": 0.359606523066762, "xgR": 0.015860611572862, "sL": 2, "sC": 5, "sR": 1}, "Habib Diarra": {"xgL": 0.026311460882425, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Jack Clarke": {"xgL": 0.167655300348997, "xgC": 1.129755372220282, "xgR": 0, "sL": 3, "sC": 6, "sR": 0}, "Thomas Meunier": {"xgL": 0, "xgC": 0.257674179971214, "xgR": 0.2264460148289765, "sL": 0, "sC": 3, "sR": 5}, "Marcelino Núñez": {"xgL": 0.032735969871283, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Brian Brobbey": {"xgL": 0.42917178571224, "xgC": 3.3799002766609125, "xgR": 0.394233835861086, "sL": 2, "sC": 10, "sR": 5}, "Julio Enciso": {"xgL": 0.456808301620182, "xgC": 1.7354660984128791, "xgR": 0.229269326664507, "sL": 9, "sC": 24, "sR": 8}, "Daizen Maeda": {"xgL": 0.107217822223902, "xgC": 0.6673140972852749, "xgR": 0.43635287508369, "sL": 2, "sC": 2, "sR": 2}, "Trai Hume": {"xgL": 0, "xgC": 0.521690070629127, "xgR": 0.086592499166728, "sL": 0, "sC": 6, "sR": 3}, "Nilson Angulo": {"xgL": 0.211179783567786, "xgC": 0.572505142539734, "xgR": 0, "sL": 4, "sC": 4, "sR": 0}, "Luke O'Nien": {"xgL": 0, "xgC": 0.244382329285145, "xgR": 0.08923451229929899, "sL": 0, "sC": 5, "sR": 2}, "Noah Sadiki": {"xgL": 0.084701150655746, "xgC": 0.29491125047207, "xgR": 0.10117733478546, "sL": 2, "sC": 5, "sR": 1}, "Emersonn": {"xgL": 0.133869562298057, "xgC": 2.710554006509473, "xgR": 0.12528201937675498, "sL": 2, "sC": 15, "sR": 3}, "Morgan Gibbs-White": {"xgL": 0.0951933418400591, "xgC": 3.025903781953452, "xgR": 0.67022810876369, "sL": 3, "sC": 12, "sR": 9}, "Anton Stach": {"xgL": 0.170155772939324, "xgC": 0.8332686945795971, "xgR": 0.495366372168069, "sL": 4, "sC": 7, "sR": 2}, "Dominic Calvert-Lewin": {"xgL": 0.19850199110806288, "xgC": 6.043483730444299, "xgR": 0.03377528861165, "sL": 3, "sC": 23, "sR": 1}, "Igor Jesus": {"xgL": 0, "xgC": 1.76409926079214, "xgR": 0.183970827609303, "sL": 0, "sC": 11, "sR": 4}, "Tarik Muharemović": {"xgL": 0.044855892658234, "xgC": 0.67404786497355, "xgR": 0, "sL": 1, "sC": 8, "sR": 0}, "Chris Wood": {"xgL": 0, "xgC": 1.1433188691735259, "xgR": 0, "sL": 0, "sC": 4, "sR": 0}, "Ola Aina": {"xgL": 0, "xgC": 0, "xgR": 0.063540603034199, "sL": 0, "sC": 0, "sR": 3}, "Ibrahim Sangaré": {"xgL": 0, "xgC": 0, "xgR": 0.02604278549552, "sL": 0, "sC": 0, "sR": 1}, "Brenden Aaronson": {"xgL": 0.011741722933948, "xgC": 0, "xgR": 0.14218898117542, "sL": 1, "sC": 0, "sR": 1}, "Jaka Bijol": {"xgL": 0, "xgC": 0.020058874040842, "xgR": 0.105948593467474, "sL": 0, "sC": 1, "sR": 2}, "Nikola Milenković": {"xgL": 0, "xgC": 0.21019841730594602, "xgR": 0, "sL": 0, "sC": 4, "sR": 0}, "Joe Rodon": {"xgL": 0, "xgC": 0.033263571560383, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Yehor Yarmoliuk": {"xgL": 0.030391773208976, "xgC": 0.121462099254131, "xgR": 0.035136487334967, "sL": 1, "sC": 2, "sR": 1}, "Kevin Schade": {"xgL": 0.480874694883824, "xgC": 2.17206278815865, "xgR": 0.738978516310455, "sL": 3, "sC": 16, "sR": 4}, "Callum Wilson": {"xgL": 0.056035779416561, "xgC": 0.730927444994444, "xgR": 0.033027913421392, "sL": 2, "sC": 5, "sR": 1}, "Dominic Solanke": {"xgL": 0.061910232529044, "xgC": 3.177159415557984, "xgR": 0.057819999754429, "sL": 2, "sC": 19, "sR": 1}, "Kristoffer Ajer": {"xgL": 0.194730248302223, "xgC": 0.90499740839005, "xgR": 0.015217849053442, "sL": 2, "sC": 3, "sR": 1}, "Mathys Tel": {"xgL": 0.35179333761333936, "xgC": 0.290550651028753, "xgR": 0, "sL": 8, "sC": 5, "sR": 0}, "Nathan Collins": {"xgL": 0, "xgC": 0.462440993636843, "xgR": 0.040793005377054, "sL": 0, "sC": 4, "sR": 1}, "Igor Thiago": {"xgL": 0.041122500784695606, "xgC": 4.09773235958218, "xgR": 0.029010433703661, "sL": 2, "sC": 18, "sR": 1}, "Jaidon Anthony": {"xgL": 0.24870087206363695, "xgC": 1.4357966817915542, "xgR": 0.17677453346550498, "sL": 6, "sC": 7, "sR": 4}, "Mikey Moore": {"xgL": 0.015178795903921, "xgC": 0, "xgR": 0.38131961971521, "sL": 1, "sC": 0, "sR": 3}, "Sandro Tonali": {"xgL": 0.12437207624316099, "xgC": 0.8225535349920365, "xgR": 0.053250234574079, "sL": 5, "sC": 8, "sR": 2}, "Vitaly Janelt": {"xgL": 0.06100982055068, "xgC": 0.484643550589682, "xgR": 0, "sL": 1, "sC": 4, "sR": 0}, "Michael Kayode": {"xgL": 0, "xgC": 0.825273709371689, "xgR": 0.186728879809381, "sL": 0, "sC": 7, "sR": 2}, "Mamadou Sangare": {"xgL": 0, "xgC": 0.545514814555644, "xgR": 0, "sL": 0, "sC": 9, "sR": 0}, "Dango Ouattara": {"xgL": 0.152099763974545, "xgC": 1.116375450044871, "xgR": 0.166175046935677, "sL": 3, "sC": 4, "sR": 5}, "Mathias Jensen": {"xgL": 0.144749602302909, "xgC": 0, "xgR": 0.04599005356431, "sL": 4, "sC": 0, "sR": 1}, "Keane Lewis-Potter": {"xgL": 0.29956413619220096, "xgC": 1.822760269045838, "xgR": 0.096393467858434, "sL": 7, "sC": 14, "sR": 2}, "Conor Gallagher": {"xgL": 0.09544284641742701, "xgC": 1.2902195984497569, "xgR": 0.037137739360332, "sL": 3, "sC": 6, "sR": 1}, "Charalampos Kostoulas": {"xgL": 0.0858115414157509, "xgC": 1.8656280264258482, "xgR": 0.926421694457531, "sL": 4, "sC": 15, "sR": 7}, "Costinha": {"xgL": 0, "xgC": 0.573006184771655, "xgR": 0.064699321985245, "sL": 0, "sC": 5, "sR": 1}, "Diego Gómez": {"xgL": 0.16854517348111098, "xgC": 1.4449100270867368, "xgR": 0.828105343505743, "sL": 2, "sC": 12, "sR": 18}, "Ross Barkley": {"xgL": 0.055007593706251, "xgC": 0.6122434884309741, "xgR": 0, "sL": 2, "sC": 11, "sR": 0}, "Georginio Rutter": {"xgL": 0.139401886612177, "xgC": 0.8358556041493989, "xgR": 0.121447116136551, "sL": 4, "sC": 9, "sR": 4}, "Jack Hinshelwood": {"xgL": 0.17663790285587, "xgC": 2.3865040242672024, "xgR": 0, "sL": 1, "sC": 5, "sR": 0}, "Luka Vušković": {"xgL": 0.09390279650688199, "xgC": 1.162838512100288, "xgR": 0.068785129114985, "sL": 2, "sC": 13, "sR": 3}, "Ian Maatsen": {"xgL": 0.344611464999615, "xgC": 0.155872203409675, "xgR": 0, "sL": 10, "sC": 2, "sR": 0}, "Yasin Ayari": {"xgL": 0.196627248078588, "xgC": 2.395598536357273, "xgR": 0.11954161897301699, "sL": 4, "sC": 21, "sR": 3}, "Maxim De Cuyper": {"xgL": 0.5457604117691419, "xgC": 1.7168644051998911, "xgR": 0.39997829310595595, "sL": 5, "sC": 8, "sR": 5}, "Mats Wieffer": {"xgL": 0, "xgC": 0.086417529731989, "xgR": 0.136385748162866, "sL": 0, "sC": 2, "sR": 3}, "John McGinn": {"xgL": 0.059885926544666, "xgC": 3.285612963217485, "xgR": 0.066977933049202, "sL": 1, "sC": 9, "sR": 2}, "Victor Lindelöf": {"xgL": 0, "xgC": 0.49450403079390104, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Emiliano Buendía": {"xgL": 0.574881600216031, "xgC": 1.123280407860872, "xgR": 0.10312335565686301, "sL": 9, "sC": 8, "sR": 2}, "Joško Gvardiol": {"xgL": 0.356782715767614, "xgC": 0.6396823246031991, "xgR": 0, "sL": 3, "sC": 8, "sR": 0}, "Marc Guéhi": {"xgL": 0, "xgC": 0.950129762291904, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Daniel Jebbison": {"xgL": 0, "xgC": 0.096936888992786, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Erling Haaland": {"xgL": 1.271830750629313, "xgC": 6.626951927319142, "xgR": 0.5657364260405322, "sL": 10, "sC": 30, "sR": 6}, "Phil Foden": {"xgL": 0.148177294060588, "xgC": 2.079933166503902, "xgR": 0.160339603200554, "sL": 3, "sC": 6, "sR": 4}, "Antoine Semenyo": {"xgL": 0.20911777485162097, "xgC": 0.084972202777863, "xgR": 0.054223452694714, "sL": 5, "sC": 1, "sR": 2}, "Justin Kluivert": {"xgL": 0.34372816979885495, "xgC": 2.126129381358631, "xgR": 0.158509586006403, "sL": 4, "sC": 11, "sR": 5}, "Marcus Tavernier": {"xgL": 0.29310667514801103, "xgC": 4.125318203121417, "xgR": 0.22684750705957396, "sL": 7, "sC": 12, "sR": 6}, "Rayan": {"xgL": 0.427344664931291, "xgC": 1.3410231154412031, "xgR": 1.55403792485595, "sL": 3, "sC": 13, "sR": 20}, "Nico O'Reilly": {"xgL": 0.123810596764087, "xgC": 1.3994045257568282, "xgR": 0, "sL": 2, "sC": 6, "sR": 0}, "Rico Lewis": {"xgL": 0, "xgC": 0, "xgR": 0.17275212705135, "sL": 0, "sC": 0, "sR": 1}, "Dominik Szoboszlai": {"xgL": 0.193219836801291, "xgC": 1.511645345056057, "xgR": 0.243791545741261, "sL": 5, "sC": 13, "sR": 5}, "Jeremie Frimpong": {"xgL": 0, "xgC": 0, "xgR": 0.056685013696550796, "sL": 0, "sC": 1, "sR": 2}, "Lewis Koumas": {"xgL": 0.17252868600189702, "xgC": 0.24985916912556, "xgR": 0, "sL": 3, "sC": 1, "sR": 0}, "Harvey Barnes": {"xgL": 0.710482152178882, "xgC": 2.571673667097084, "xgR": 0, "sL": 10, "sC": 16, "sR": 0}, "Víctor Muñoz": {"xgL": 0.045042636804283, "xgC": 0.821346946060654, "xgR": 0.445094943046573, "sL": 2, "sC": 3, "sR": 9}, "Yoane Wissa": {"xgL": 0, "xgC": 2.6288341991990793, "xgR": 0.7642797064036091, "sL": 0, "sC": 15, "sR": 6}, "Alexander Isak": {"xgL": 0.41087953187525106, "xgC": 5.783745372667914, "xgR": 0.658761497586966, "sL": 6, "sC": 22, "sR": 6}, "Jacob Ramsey": {"xgL": 0.11236275732517, "xgC": 0.232398621737959, "xgR": 0, "sL": 1, "sC": 4, "sR": 0}, "Anthony Elanga": {"xgL": 0.043147783726454, "xgC": 0.33748242259026, "xgR": 0.5128936488181379, "sL": 1, "sC": 1, "sR": 6}, "Virgil van Dijk": {"xgL": 0.164957173168658, "xgC": 0.510210061445836, "xgR": 0, "sL": 2, "sC": 7, "sR": 0}, "Cody Gakpo": {"xgL": 0.29429743066430203, "xgC": 0.7335804812610089, "xgR": 0.211759857833385, "sL": 6, "sC": 7, "sR": 4}, "Joe Willock": {"xgL": 0.6276475023478271, "xgC": 1.463443830609326, "xgR": 0.094171572476625, "sL": 14, "sC": 7, "sR": 2}, "Ryan Gravenberch": {"xgL": 0, "xgC": 0.107281317934393, "xgR": 0.066783871501684, "sL": 0, "sC": 3, "sR": 2}, "Rio Ngumoha": {"xgL": 0.11621675267815601, "xgC": 0.762276813387866, "xgR": 0.193989710882305, "sL": 4, "sC": 3, "sR": 5}, "Lewis Miley": {"xgL": 0, "xgC": 0.08162435144186, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Florian Wirtz": {"xgL": 0.37342856265604496, "xgC": 2.01824009232224, "xgR": 0.144873240031302, "sL": 6, "sC": 19, "sR": 4}, "William Osula": {"xgL": 0.12164395302534, "xgC": 0.6780007071793049, "xgR": 0, "sL": 1, "sC": 6, "sR": 0}, "Miloš Kerkez": {"xgL": 0.0700250742957, "xgC": 0.11744922399521, "xgR": 0, "sL": 3, "sC": 1, "sR": 0}, "Amar Dedić": {"xgL": 0, "xgC": 0.065931214019656, "xgR": 0.112562665715814, "sL": 0, "sC": 2, "sR": 3}, "Rodrigo Muniz": {"xgL": 0, "xgC": 1.6361819599211271, "xgR": 0.104335860349238, "sL": 0, "sC": 7, "sR": 3}, "Pedro Neto": {"xgL": 0.158850479871037, "xgC": 1.188548646867278, "xgR": 0.50200133211911, "sL": 2, "sC": 8, "sR": 9}, "Gonzalo García": {"xgL": 0.247528379783035, "xgC": 3.6578346155584027, "xgR": 0.160950556397438, "sL": 6, "sC": 15, "sR": 3}, "Ryan Sessegnon": {"xgL": 0.073473826050758, "xgC": 0.12731305509805702, "xgR": 0.100070463493466, "sL": 2, "sC": 3, "sR": 2}, "Antonee Robinson": {"xgL": 0.229630131274466, "xgC": 0.18676060810684803, "xgR": 0, "sL": 3, "sC": 2, "sR": 0}, "Josh King": {"xgL": 0.6867749337106941, "xgC": 1.0334815382957332, "xgR": 0.504433404654272, "sL": 7, "sC": 8, "sR": 10}, "João Pedro": {"xgL": 0.240140914916992, "xgC": 2.107150988653313, "xgR": 0.684503108263011, "sL": 3, "sC": 10, "sR": 4}, "Timothy Castagne": {"xgL": 0, "xgC": 0.618758995085952, "xgR": 0.197231583297253, "sL": 0, "sC": 3, "sR": 3}, "Cole Palmer": {"xgL": 0.28119111899286603, "xgC": 1.9258165359884492, "xgR": 0.356495592743157, "sL": 7, "sC": 12, "sR": 11}, "Morgan Rogers": {"xgL": 0.6764685101807151, "xgC": 2.536046121269476, "xgR": 0.125367496162653, "sL": 14, "sC": 13, "sR": 2}, "Calvin Bassey": {"xgL": 0.126200586557389, "xgC": 0.32047471776604297, "xgR": 0.016764191910625, "sL": 2, "sC": 4, "sR": 1}, "Roméo Lavia": {"xgL": 0, "xgC": 0.838837865740062, "xgR": 0.087194718420505, "sL": 0, "sC": 4, "sR": 2}, "Jorrel Hato": {"xgL": 0.013996063731611, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Reece James": {"xgL": 0.102982422336937, "xgC": 0.11040099710226, "xgR": 0.119661094620824, "sL": 3, "sC": 2, "sR": 3}, "César Palacios": {"xgL": 0.19255294650793, "xgC": 0.82081311382353, "xgR": 0, "sL": 2, "sC": 7, "sR": 0}, "Sander Berge": {"xgL": 0, "xgC": 0.30920022726059, "xgR": 0.177559701725838, "sL": 0, "sC": 5, "sR": 3}, "Levi Colwill": {"xgL": 0.013055366463959, "xgC": 0.18921267241239498, "xgR": 0, "sL": 1, "sC": 3, "sR": 0}, "Ryan McAidoo": {"xgL": 0, "xgC": 0, "xgR": 0.097672313451767, "sL": 0, "sC": 0, "sR": 1}, "Rayan Cherki": {"xgL": 0.101935209706426, "xgC": 1.6604215204715649, "xgR": 0.205695565789938, "sL": 3, "sC": 11, "sR": 5}, "Gianluigi Donnarumma": {"xgL": 0, "xgC": 0, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Elliot Anderson": {"xgL": 0.220400404185056, "xgC": 0.227522039785982, "xgR": 0.076045889407396, "sL": 5, "sC": 5, "sR": 3}, "Anan Khalaili": {"xgL": 0.0053888158872724, "xgC": 1.057044811546802, "xgR": 0.21292964834719996, "sL": 1, "sC": 4, "sR": 7}, "Chris Richards": {"xgL": 0, "xgC": 0.26079155318439, "xgR": 0, "sL": 0, "sC": 6, "sR": 0}, "Tyrick Mitchell": {"xgL": 0.6617035754024929, "xgC": 0.1281705554574723, "xgR": 0, "sL": 3, "sC": 4, "sR": 0}, "Rúben Dias": {"xgL": 0, "xgC": 0.920079614967105, "xgR": 0, "sL": 0, "sC": 7, "sR": 0}, "Daichi Kamada": {"xgL": 0.12819386646151498, "xgC": 0.9764384441077699, "xgR": 0.27274596318602196, "sL": 3, "sC": 5, "sR": 3}, "Liam Delap": {"xgL": 0.36062223836779095, "xgC": 2.1652113944292113, "xgR": 0.284060750156641, "sL": 6, "sC": 18, "sR": 5}, "Kostas Tsimikas": {"xgL": 0, "xgC": 0.041497003287077, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Neco Williams": {"xgL": 0.41054109111427806, "xgC": 0.610799796879292, "xgR": 0, "sL": 9, "sC": 5, "sR": 0}, "Dan Ndoye": {"xgL": 0.577650749124587, "xgC": 1.6340372525155578, "xgR": 0.147365173324942, "sL": 8, "sC": 10, "sR": 3}, "Murillo": {"xgL": 0.188861613161861, "xgC": 1.0195557605475118, "xgR": 0, "sL": 4, "sC": 14, "sR": 0}, "Xaver Schlager": {"xgL": 0.030012093484402, "xgC": 0.3161909868940721, "xgR": 0.112304048612713, "sL": 1, "sC": 9, "sR": 4}, "Alex Scott": {"xgL": 0.025693353265524, "xgC": 0.597743093967443, "xgR": 0.18649092316628, "sL": 1, "sC": 7, "sR": 1}, "Evanilson": {"xgL": 0.254578722640875, "xgC": 4.675193632021556, "xgR": 0.671632640063762, "sL": 4, "sC": 22, "sR": 6}, "António Silva": {"xgL": 0, "xgC": 1.496695566922419, "xgR": 0.018431542441249, "sL": 0, "sC": 7, "sR": 1}, "Jarrad Branthwaite": {"xgL": 0.141065534204245, "xgC": 0.23241814970970098, "xgR": 0, "sL": 3, "sC": 4, "sR": 0}, "Jay DaSilva": {"xgL": 0.28759655356407, "xgC": 0.247254420071842, "xgR": 0, "sL": 1, "sC": 3, "sR": 0}, "Liam Millar": {"xgL": 0, "xgC": 0.57350562512875, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Matt Grimes": {"xgL": 0.021505041047931, "xgC": 0.13226139917969698, "xgR": 0.0061603211797774, "sL": 1, "sC": 3, "sR": 1}, "Tatsuhiro Sakamoto": {"xgL": 0, "xgC": 0.27871677652001503, "xgR": 0.418831749819222, "sL": 0, "sC": 4, "sR": 3}, "Taiwo Awoniyi": {"xgL": 0.091604446992278, "xgC": 2.236033223569387, "xgR": 0.57601648569107, "sL": 2, "sC": 10, "sR": 1}, "Aurèle Amenda": {"xgL": 0, "xgC": 0.015411869622767, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Elliot Stroud": {"xgL": 0.16037549264729, "xgC": 0.024592799134552, "xgR": 0, "sL": 4, "sC": 2, "sR": 0}, "Caleb Yirenkyi": {"xgL": 0, "xgC": 0.153460092842583, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Mohammed Kudus": {"xgL": 0.062944658100605, "xgC": 0.9087307602167091, "xgR": 0.3963728914968712, "sL": 2, "sC": 5, "sR": 9}, "Omar Marmoush": {"xgL": 0.28120258729904896, "xgC": 0.79908806551247, "xgR": 0.029622046276927, "sL": 8, "sC": 11, "sR": 1}, "Nick Woltemade": {"xgL": 0.017866937443614, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Mateus Fernandes": {"xgL": 0.059109242632985004, "xgC": 0.1789328018203386, "xgR": 0.10960458405315801, "sL": 2, "sC": 6, "sR": 3}, "Pedro Porro": {"xgL": 0.069853847846388, "xgC": 0.330755807459349, "xgR": 0.151739196851849, "sL": 2, "sC": 2, "sR": 6}, "Sven Botman": {"xgL": 0.035433083772659, "xgC": 0.138492181897164, "xgR": 0.032128755003214, "sL": 1, "sC": 3, "sR": 1}, "Lewis Hall": {"xgL": 0.265871899202468, "xgC": 0.2432677000761, "xgR": 0.012174108996987, "sL": 5, "sC": 1, "sR": 1}, "Jan Paul van Hecke": {"xgL": 0, "xgC": 1.627902477979664, "xgR": 0.236734259873628, "sL": 0, "sC": 10, "sR": 3}, "Andy Robertson": {"xgL": 0.252093460410834, "xgC": 0.02513375133276, "xgR": 0, "sL": 4, "sC": 1, "sR": 0}, "Pascal Groß": {"xgL": 0.160817671567202, "xgC": 3.050345670509336, "xgR": 0.119661437347531, "sL": 5, "sC": 11, "sR": 4}, "Valentín Barco": {"xgL": 0, "xgC": 0.535768967121838, "xgR": 0.041622437536716, "sL": 0, "sC": 2, "sR": 1}, "Ferdi Kadıoğlu": {"xgL": 0, "xgC": 0.10217076353728799, "xgR": 0.048371551558375, "sL": 0, "sC": 3, "sR": 2}, "Maxence Lacroix": {"xgL": 0, "xgC": 0.404783777892592, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Olivier Boscagli": {"xgL": 0.068171747028828, "xgC": 0.0095803793519735, "xgR": 0.049821767956018, "sL": 1, "sC": 1, "sR": 1}, "Malick Yalcouyé": {"xgL": 0.449730399996045, "xgC": 0.9727306589484239, "xgR": 0.041319787502289, "sL": 2, "sC": 4, "sR": 1}, "Daniel James": {"xgL": 0.109871624037623, "xgC": 0.064448580145836, "xgR": 0.172228228300808, "sL": 2, "sC": 1, "sR": 3}, "Lukas Nmecha": {"xgL": 0.215941321104765, "xgC": 0.369623363018037, "xgR": 0.190311379730701, "sL": 3, "sC": 3, "sR": 2}, "James Justin": {"xgL": 0.030613059177995, "xgC": 0.367455512285231, "xgR": 0.282311506569385, "sL": 1, "sC": 6, "sR": 4}, "Harry Wilson": {"xgL": 0, "xgC": 0.37249270826577807, "xgR": 0.01058054715395, "sL": 0, "sC": 4, "sR": 1}, "Mikkel Damsgaard": {"xgL": 0.11777483485639101, "xgC": 0.15099594742059702, "xgR": 0, "sL": 4, "sC": 3, "sR": 0}, "Noah Okafor": {"xgL": 0.603853155858819, "xgC": 0.742288526147602, "xgR": 0, "sL": 14, "sC": 3, "sR": 0}, "Ethan Ampadu": {"xgL": 0, "xgC": 0.518969965167343, "xgR": 0.026798291131854, "sL": 0, "sC": 8, "sR": 1}, "Romaine Mundle": {"xgL": 0.17255054414272, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Emile Smith Rowe": {"xgL": 0, "xgC": 0.058073490858078, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Shea Charles": {"xgL": 0.024663295596838, "xgC": 0.57273315638304, "xgR": 0.08925826102495199, "sL": 1, "sC": 3, "sR": 3}, "Enzo Le Fée": {"xgL": 0.35425167344511, "xgC": 3.366781572034955, "xgR": 0.2086035311222073, "sL": 5, "sC": 8, "sR": 6}, "Wilson Isidor": {"xgL": 0, "xgC": 2.2742246501147663, "xgR": 0.066365242004395, "sL": 0, "sC": 10, "sR": 2}, "Daniel Ballard": {"xgL": 0, "xgC": 0.311779223382473, "xgR": 0, "sL": 0, "sC": 5, "sR": 0}, "Alex Iwobi": {"xgL": 0.37210003379732404, "xgC": 0.89664930105209, "xgR": 0.08297798037529, "sL": 9, "sC": 5, "sR": 1}, "Chuba Akpom": {"xgL": 0, "xgC": 1.29645450413226, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Diogo Dalot": {"xgL": 0.033902678638697, "xgC": 0.16321855317801298, "xgR": 0.08930810727179, "sL": 1, "sC": 7, "sR": 2}, "Marcus Rashford": {"xgL": 0.37424436351284196, "xgC": 0.3952041063457771, "xgR": 0, "sL": 6, "sC": 7, "sR": 0}, "Jacob Greaves": {"xgL": 0, "xgC": 0.021783711388707, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Lisandro Martínez": {"xgL": 0.080525260418653, "xgC": 0.12994585558772098, "xgR": 0.079712010920048, "sL": 4, "sC": 5, "sR": 1}, "Saša Lukić": {"xgL": 0.016691347584128, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Leif Davis": {"xgL": 0.096712918952107, "xgC": 1.7166562769561948, "xgR": 0, "sL": 2, "sC": 9, "sR": 0}, "Dara O'Shea": {"xgL": 0.074857771396637, "xgC": 0.2319620847702, "xgR": 0, "sL": 1, "sC": 1, "sR": 0}, "Matty Cash": {"xgL": 0, "xgC": 0, "xgR": 0.2091735815629321, "sL": 0, "sC": 0, "sR": 3}, "Kasey McAteer": {"xgL": 0, "xgC": 0.047148272395134, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Zian Flemming": {"xgL": 0.38196541368961, "xgC": 1.5155574009209851, "xgR": 0, "sL": 5, "sC": 6, "sR": 0}, "Abdul Fatawu Issahaku": {"xgL": 0, "xgC": 0.1412004083395, "xgR": 0.12844219896942302, "sL": 0, "sC": 1, "sR": 7}, "Alexis Mac Allister": {"xgL": 0.09829144179821, "xgC": 1.014185322448616, "xgR": 0.11131286993622799, "sL": 3, "sC": 17, "sR": 3}, "Ben Gannon-Doak": {"xgL": 0.098360694944858, "xgC": 0.018977928906679, "xgR": 0, "sL": 2, "sC": 1, "sR": 0}, "Malick Thiaw": {"xgL": 0, "xgC": 0.28495627641678, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Adrien Truffert": {"xgL": 0.124869202263654, "xgC": 0.040608780458569, "xgR": 0.0095439217984676, "sL": 4, "sC": 2, "sR": 1}, "Adam Smith": {"xgL": 0, "xgC": 0.552550655789675, "xgR": 0.030444679781795, "sL": 0, "sC": 2, "sR": 1}, "Jannik Schuster": {"xgL": 0, "xgC": 0.10113506019115, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Granit Xhaka": {"xgL": 0.026638302952051, "xgC": 0.020073693245649, "xgR": 0.104861650615931, "sL": 1, "sC": 1, "sR": 2}, "Promise David": {"xgL": 0, "xgC": 0.41920605301857, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Ao Tanaka": {"xgL": 0.04730511642992501, "xgC": 1.8221495263278378, "xgR": 0, "sL": 2, "sC": 13, "sR": 0}, "Jayden Bogle": {"xgL": 0, "xgC": 1.976092891767623, "xgR": 0.23509358894079818, "sL": 0, "sC": 9, "sR": 9}, "Hugo Larsson": {"xgL": 0, "xgC": 0.279678456485275, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Ben Chilwell": {"xgL": 0.14891842007637, "xgC": 0.11801964789629, "xgR": 0, "sL": 1, "sC": 1, "sR": 0}, "Oscar Bobb": {"xgL": 0.050487566739321, "xgC": 1.2110541807487571, "xgR": 0.867640148848296, "sL": 1, "sC": 5, "sR": 10}, "Quinten Timber": {"xgL": 0.10281540825963101, "xgC": 0.364678686484697, "xgR": 0.023692168295383, "sL": 2, "sC": 6, "sR": 1}, "Ellis Simms": {"xgL": 0, "xgC": 0.394914850592613, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Ethan Pinnock": {"xgL": 0.030402595177293, "xgC": 0.066818004474045, "xgR": 0.10847707092762, "sL": 1, "sC": 3, "sR": 1}, "Enzo Fernández": {"xgL": 0.253830712288615, "xgC": 1.402832008898252, "xgR": 0.18016096390783898, "sL": 3, "sC": 9, "sR": 4}, "James McAtee": {"xgL": 0.07108899392187601, "xgC": 1.222932931035757, "xgR": 0.135504690930247, "sL": 2, "sC": 17, "sR": 3}, "Micky van de Ven": {"xgL": 0.081744126975536, "xgC": 0.6235614661127339, "xgR": 0, "sL": 2, "sC": 3, "sR": 0}, "Sávio": {"xgL": 0.094586024060845, "xgC": 0.42834782227874, "xgR": 0.082256454974412, "sL": 2, "sC": 4, "sR": 3}, "Jair": {"xgL": 0, "xgC": 0.606567122042183, "xgR": 0.038795106112957, "sL": 0, "sC": 4, "sR": 2}, "Rodrigo Bentancur": {"xgL": 0.015953410416842, "xgC": 0.436065785586829, "xgR": 0, "sL": 1, "sC": 2, "sR": 0}, "Mohamed Ali Cho": {"xgL": 0.160586407408118, "xgC": 0.472105752676728, "xgR": 0.27487397193909, "sL": 4, "sC": 2, "sR": 1}, "Tyrone Mings": {"xgL": 0, "xgC": 0.196853145956993, "xgR": 0, "sL": 0, "sC": 4, "sR": 0}, "Regan Slater": {"xgL": 0.112747609615326, "xgC": 0.446893951855593, "xgR": 0, "sL": 3, "sC": 8, "sR": 0}, "Nicolas Jackson": {"xgL": 0.804270321503286, "xgC": 2.9449709802865907, "xgR": 0.26210747193545103, "sL": 9, "sC": 13, "sR": 5}, "George Hemmings": {"xgL": 0.070657208561897, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Ainsley Maitland-Niles": {"xgL": 0, "xgC": 0.05443860962987, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Jack Grealish": {"xgL": 0.108330823481082, "xgC": 0, "xgR": 0, "sL": 4, "sC": 0, "sR": 0}, "Harrison Armstrong": {"xgL": 0.10222409851849, "xgC": 0.7364864572882621, "xgR": 0.062738582491874, "sL": 3, "sC": 6, "sR": 2}, "Luke Shaw": {"xgL": 0, "xgC": 0.033850331790745, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Brennan Johnson": {"xgL": 0.091316013596952, "xgC": 0.9854931384325, "xgR": 0.095377117395401, "sL": 2, "sC": 3, "sR": 2}, "Estêvão": {"xgL": 0, "xgC": 0.11058286204934101, "xgR": 0.3131149299442771, "sL": 0, "sC": 2, "sR": 9}, "Martín Zubimendi": {"xgL": 0, "xgC": 0.20472852885723097, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Malo Gusto": {"xgL": 0, "xgC": 0.039614748209715, "xgR": 0.100967552512884, "sL": 0, "sC": 1, "sR": 2}, "Alysson": {"xgL": 0.053797896951437, "xgC": 0.632144412025805, "xgR": 0.342688549309969, "sL": 1, "sC": 5, "sR": 5}, "Ibrahim Mbaye": {"xgL": 0.22065826691687201, "xgC": 0.14475345611572, "xgR": 0, "sL": 5, "sC": 1, "sR": 0}, "Ousmane Diomande": {"xgL": 0.10612601786852, "xgC": 0.12437673285603601, "xgR": 0, "sL": 1, "sC": 2, "sR": 0}, "Tyler Adams": {"xgL": 0, "xgC": 0.16244188882410301, "xgR": 0.028679588809609, "sL": 0, "sC": 3, "sR": 1}, "Aaron Hickey": {"xgL": 0, "xgC": 0, "xgR": 0.076088625937701, "sL": 0, "sC": 0, "sR": 2}, "John Egan": {"xgL": 0.086840901523829, "xgC": 0.190734330564737, "xgR": 0.060809306800365, "sL": 2, "sC": 3, "sR": 1}, "Sorba Thomas": {"xgL": 0.113681592978537, "xgC": 0.207308422774078, "xgR": 0, "sL": 3, "sC": 3, "sR": 0}, "Brooke Norton-Cuffy": {"xgL": 0, "xgC": 0, "xgR": 0.087510962039232, "sL": 0, "sC": 0, "sR": 2}, "Lewie Coyle": {"xgL": 0, "xgC": 0, "xgR": 0.24877775833010501, "sL": 0, "sC": 0, "sR": 3}, "Jaden Philogene-Bidace": {"xgL": 0.097748110070825, "xgC": 0.13875420764088597, "xgR": 0, "sL": 3, "sC": 3, "sR": 0}, "Adam Wharton": {"xgL": 0.0060843955725431, "xgC": 0.43113307841122, "xgR": 0.034720007330179, "sL": 1, "sC": 6, "sR": 1}, "Kevin": {"xgL": 0, "xgC": 0.14692504703999, "xgR": 0.067075969651341, "sL": 0, "sC": 1, "sR": 2}, "Bradley Barcola": {"xgL": 0.28154093027115, "xgC": 1.7710281163454091, "xgR": 0.14137296378612502, "sL": 5, "sC": 10, "sR": 2}, "Lucas Bergvall": {"xgL": 0, "xgC": 0.112705778330565, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Archie Gray": {"xgL": 0, "xgC": 0.386872820556167, "xgR": 0.1407724916935, "sL": 0, "sC": 5, "sR": 1}, "James Garner": {"xgL": 0.082618083804846, "xgC": 0.405772507190701, "xgR": 0.104956405237317, "sL": 2, "sC": 6, "sR": 3}, "Nordi Mukiele": {"xgL": 0, "xgC": 0.7522814050316879, "xgR": 0.086926789954305, "sL": 0, "sC": 6, "sR": 3}, "Bruno Guimarães": {"xgL": 0.055333491414785, "xgC": 0.633609360083934, "xgR": 0.12271903268992901, "sL": 1, "sC": 5, "sR": 3}, "Brandon Thomas-Asante": {"xgL": 0.098067495971919, "xgC": 0.944235775619744, "xgR": 0.32101979851723, "sL": 2, "sC": 8, "sR": 5}, "Ibrahim Osman": {"xgL": 0.047917617484927, "xgC": 0, "xgR": 0, "sL": 2, "sC": 0, "sR": 0}, "Lewis Dunk": {"xgL": 0, "xgC": 0.04577761888504, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Ephron Mason-Clark": {"xgL": 0, "xgC": 0.49863104522227997, "xgR": 0.02250288054347, "sL": 0, "sC": 3, "sR": 1}, "Frank Onyeka": {"xgL": 0, "xgC": 0.105801992118359, "xgR": 0.033423613756895, "sL": 0, "sC": 2, "sR": 1}, "Bazoumana Touré": {"xgL": 0, "xgC": 0.28456944227219, "xgR": 0.091903194785118, "sL": 0, "sC": 1, "sR": 2}, "Nico Elvedi": {"xgL": 0, "xgC": 0.611483354121447, "xgR": 0.052004620432854, "sL": 0, "sC": 5, "sR": 1}, "Fabio Carvalho": {"xgL": 0, "xgC": 1.18028461933135, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Geovany Quenda": {"xgL": 0.03749055787921, "xgC": 0.087314657866955, "xgR": 0, "sL": 1, "sC": 2, "sR": 0}, "Pep Chavarría": {"xgL": 0.039720986038446, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "James Maddison": {"xgL": 0.1349488627165553, "xgC": 0.746194478124376, "xgR": 0.09554310142993899, "sL": 4, "sC": 5, "sR": 2}, "Johan Manzambi": {"xgL": 0.36216828227043096, "xgC": 1.51434807665645, "xgR": 0.11911124922335099, "sL": 8, "sC": 14, "sR": 3}, "Boubacar Kamara": {"xgL": 0, "xgC": 0.238579824566843, "xgR": 0.135309472680091, "sL": 0, "sC": 2, "sR": 3}, "Matteo Ruggeri": {"xgL": 0.017276456579566, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Matt O'Riley": {"xgL": 0, "xgC": 0.27974408864975, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Pascal Struijk": {"xgL": 0, "xgC": 0.30820886790753, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Chema Andrés": {"xgL": 0, "xgC": 0.24387258291245, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Ezri Konsa": {"xgL": 0, "xgC": 0.640240266919134, "xgR": 0, "sL": 0, "sC": 4, "sR": 0}, "Issa Diop": {"xgL": 0.039261482656002, "xgC": 0.060633949935436, "xgR": 0.02354341186583, "sL": 1, "sC": 1, "sR": 1}, "Tyler Dibling": {"xgL": 0, "xgC": 0, "xgR": 0.208631701767444, "sL": 0, "sC": 0, "sR": 4}, "Abdoul Ouattara": {"xgL": 0, "xgC": 0, "xgR": 0.286698648706078, "sL": 0, "sC": 0, "sR": 5}, "Vitaliy Mykolenko": {"xgL": 0.06391397677362, "xgC": 0.13598011434078, "xgR": 0, "sL": 2, "sC": 1, "sR": 0}, "Tim Iroegbunam": {"xgL": 0, "xgC": 0.21956549771130002, "xgR": 0.29487641528249303, "sL": 0, "sC": 4, "sR": 2}, "Joe Gelhardt": {"xgL": 0.53593641519547, "xgC": 0.31910511851311, "xgR": 0.384019434452065, "sL": 1, "sC": 1, "sR": 7}, "Lucas Gourna-Douath": {"xgL": 0, "xgC": 0.033852510154247, "xgR": 0.10648167878389, "sL": 0, "sC": 1, "sR": 1}, "Lucas Herrington": {"xgL": 0, "xgC": 0.023261222988367, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Matías Fernández-Pardo": {"xgL": 0, "xgC": 0.5682169198989819, "xgR": 0.048000153154135, "sL": 0, "sC": 2, "sR": 1}, "Jacob Murphy": {"xgL": 0, "xgC": 0.22165514528751, "xgR": 0.10550882667303099, "sL": 0, "sC": 1, "sR": 5}, "Ryan Christie": {"xgL": 0.204652532935143, "xgC": 0.788325017318133, "xgR": 0.07678767666220701, "sL": 5, "sC": 6, "sR": 2}, "Jefferson Lerma": {"xgL": 0.021774087101221, "xgC": 0.9912740439176579, "xgR": 0, "sL": 1, "sC": 6, "sR": 0}, "Malick Fofana": {"xgL": 0.058719730004668, "xgC": 0.35438424348831, "xgR": 0, "sL": 2, "sC": 2, "sR": 0}, "Jérémy Doku": {"xgL": 0.492868557572367, "xgC": 0.437376469373705, "xgR": 0, "sL": 10, "sC": 3, "sR": 0}, "Kevin Danso": {"xgL": 0, "xgC": 0.300042640417817, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Dayann Methalie": {"xgL": 0.026889834553003, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Mason Mount": {"xgL": 0.018541734665632, "xgC": 0.803441660478704, "xgR": 0.124893914908171, "sL": 1, "sC": 5, "sR": 2}, "Noni Madueke": {"xgL": 0.079548865556717, "xgC": 0.7986633218824949, "xgR": 0.49792773649096506, "sL": 3, "sC": 6, "sR": 13}, "Gabriel Gudmundsson": {"xgL": 0.147092411294579, "xgC": 0.026311008259654, "xgR": 0, "sL": 4, "sC": 1, "sR": 0}, "El Hadji Malick Diouf": {"xgL": 0.11245342902839199, "xgC": 0, "xgR": 0, "sL": 2, "sC": 0, "sR": 0}, "Álvaro Rodriguez": {"xgL": 0.318626457825307, "xgC": 0.14496999979019, "xgR": 0, "sL": 2, "sC": 1, "sR": 0}, "Jordan Henderson": {"xgL": 0, "xgC": 0.43800102360547094, "xgR": 0.046000774949789, "sL": 0, "sC": 5, "sR": 1}, "Moisés Caicedo": {"xgL": 0, "xgC": 0.01446923520416, "xgR": 0.040563508868217, "sL": 0, "sC": 1, "sR": 1}, "Sindre Walle Egeli": {"xgL": 0, "xgC": 0, "xgR": 0.099028244614601, "sL": 0, "sC": 0, "sR": 1}, "David Affengruber": {"xgL": 0, "xgC": 0.639704655855896, "xgR": 0, "sL": 0, "sC": 5, "sR": 0}, "Jaouen Hadjam": {"xgL": 0.14568774402142, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Carlos Baleba": {"xgL": 0.0076602324843407, "xgC": 0.094680516049266, "xgR": 0.027175573632121, "sL": 1, "sC": 3, "sR": 1}, "Joshua Zirkzee": {"xgL": 0.12061329185963, "xgC": 0.504454009234909, "xgR": 0.12714520841837, "sL": 1, "sC": 6, "sR": 2}, "Amad Diallo": {"xgL": 0.046169351786375, "xgC": 0.520277874544263, "xgR": 0.834694838151342, "sL": 1, "sC": 3, "sR": 9}, "Michael Keane": {"xgL": 0, "xgC": 0.0078758494928479, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Ayyoub Bouaddi": {"xgL": 0, "xgC": 0.053459098562598, "xgR": 0.015734385699034, "sL": 0, "sC": 2, "sR": 1}, "Jérémy Jacquet": {"xgL": 0, "xgC": 0.5679058544337771, "xgR": 0.029714349657297, "sL": 0, "sC": 4, "sR": 1}, "Stephen Mfuni": {"xgL": 0.052003294229507, "xgC": 0.39437693916260896, "xgR": 0.027040909975767, "sL": 1, "sC": 5, "sR": 1}, "Sidiki Cherif": {"xgL": 0.019058158621192, "xgC": 0.457226073369384, "xgR": 0.088202215731144, "sL": 1, "sC": 4, "sR": 2}, "Merlin Röhl": {"xgL": 0, "xgC": 0, "xgR": 0.082545943558216, "sL": 0, "sC": 0, "sR": 2}, "Trey Nyoni": {"xgL": 0.065848983824253, "xgC": 0.088222470134496, "xgR": 0, "sL": 1, "sC": 3, "sR": 0}, "Tom Cairney": {"xgL": 0, "xgC": 0.034682936966419, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Nico González": {"xgL": 0, "xgC": 0.051743384450674, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Leon Goretzka": {"xgL": 0, "xgC": 0.5358310583978929, "xgR": 0.11220825463533399, "sL": 0, "sC": 6, "sR": 2}, "Amine Adli": {"xgL": 0, "xgC": 0.59570921957493, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Lewis Cook": {"xgL": 0, "xgC": 0.084353432059288, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "James Hill": {"xgL": 0, "xgC": 0.34835621714592, "xgR": 0.053978348150849995, "sL": 0, "sC": 1, "sR": 3}, "Viktor Gyökeres": {"xgL": 0.046284113079309, "xgC": 0.822020918130881, "xgR": 0, "sL": 2, "sC": 3, "sR": 0}, "Ben Davies": {"xgL": 0, "xgC": 0.036264091730118, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Callum Hudson Odoi": {"xgL": 0.11402371525764, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Abdukodir Khusanov": {"xgL": 0, "xgC": 0, "xgR": 0.084140725433826, "sL": 0, "sC": 0, "sR": 2}, "Milan van Ewijk": {"xgL": 0, "xgC": 0.013232855126262, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Dejan Kulusevski": {"xgL": 0, "xgC": 0, "xgR": 0.043413057923317, "sL": 0, "sC": 0, "sR": 2}, "Mike Penders": {"xgL": 0, "xgC": 0, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Axel Disasi": {"xgL": 0, "xgC": 0.5954611003398831, "xgR": 0, "sL": 0, "sC": 5, "sR": 0}, "Darío Osorio": {"xgL": 0.022367333993316, "xgC": 0.094038374722004, "xgR": 0.154924251139164, "sL": 1, "sC": 1, "sR": 3}, "Joelinton": {"xgL": 0, "xgC": 0.124705370515585, "xgR": 0.038889835588634, "sL": 0, "sC": 2, "sR": 2}, "Dan Burn": {"xgL": 0, "xgC": 0.29528815299272404, "xgR": 0, "sL": 0, "sC": 4, "sR": 0}, "Sepp van den Berg": {"xgL": 0, "xgC": 0.16370533779263702, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Ronald Araújo": {"xgL": 0, "xgC": 1.0277992533519824, "xgR": 0.058262087404728, "sL": 0, "sC": 5, "sR": 1}, "Shea Lacey": {"xgL": 0, "xgC": 0.02029843442142, "xgR": 0.1035112217068677, "sL": 0, "sC": 1, "sR": 3}, "Leny Yoro": {"xgL": 0, "xgC": 0.18419156596064798, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Andrey Santos": {"xgL": 0.037958584725857, "xgC": 0.15209840238094, "xgR": 0, "sL": 1, "sC": 1, "sR": 0}, "Sean Longstaff": {"xgL": 0, "xgC": 1.081396995112301, "xgR": 0, "sL": 0, "sC": 7, "sR": 0}, "Timur Tuterov": {"xgL": 0, "xgC": 0.015357919968665, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Chemsdine Talbi": {"xgL": 0.165510788559914, "xgC": 0.11678939498961001, "xgR": 0.124530974775555, "sL": 4, "sC": 2, "sR": 2}, "Chris Rigg": {"xgL": 0, "xgC": 0.24835573881864503, "xgR": 0.085568763315677, "sL": 0, "sC": 3, "sR": 3}, "Josh Acheampong": {"xgL": 0.018584320321679, "xgC": 0, "xgR": 0.07809333503246299, "sL": 1, "sC": 0, "sR": 2}, "Wesley Fofana": {"xgL": 0, "xgC": 0.192328732460738, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Jean-Mattéo Bahoya": {"xgL": 0, "xgC": 0.024571944028139, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Arnaud Kalimuendo": {"xgL": 0.031976845115423, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Ryan Yates": {"xgL": 0.022022556513548, "xgC": 0.2803236246109, "xgR": 0, "sL": 1, "sC": 1, "sR": 0}, "Reinildo Mandava": {"xgL": 0, "xgC": 0.029346590861678, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Yann Gboho": {"xgL": 0.015882330015302, "xgC": 0.38108139857650003, "xgR": 0.052807588130235, "sL": 1, "sC": 5, "sR": 2}, "Omar Alderete": {"xgL": 0.023392923176289, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Victor Torp": {"xgL": 0.01830898784101, "xgC": 0.234447825700047, "xgR": 0.032694760710001, "sL": 1, "sC": 3, "sR": 1}, "Florentino Luís": {"xgL": 0, "xgC": 0.033322729170322, "xgR": 0.21949148178101, "sL": 0, "sC": 1, "sR": 1}, "Allan": {"xgL": 0, "xgC": 0.023828716948628, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Matheus Nunes": {"xgL": 0, "xgC": 0, "xgR": 0.14576342701912, "sL": 0, "sC": 0, "sR": 1}, "Alejandro Garnacho": {"xgL": 0, "xgC": 0.090886622667313, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Pau Torres": {"xgL": 0, "xgC": 0.796729344874618, "xgR": 0, "sL": 0, "sC": 6, "sR": 0}, "Zion Suzuki": {"xgL": 0, "xgC": 0, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Jurriën Timber": {"xgL": 0, "xgC": 0.53698430210352, "xgR": 0.024195745587349, "sL": 0, "sC": 3, "sR": 1}, "Fabian Schär": {"xgL": 0.060809306800365, "xgC": 0, "xgR": 0.059706525877117, "sL": 1, "sC": 0, "sR": 3}, "Jake O'Brien": {"xgL": 0.019321214407682, "xgC": 0.19872342050074998, "xgR": 0, "sL": 1, "sC": 2, "sR": 0}, "Sean Steur": {"xgL": 0, "xgC": 0.055288184434175, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Danny Welbeck": {"xgL": 0, "xgC": 0.210585061460734, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Taylor Harwood-Bellis": {"xgL": 0, "xgC": 0.17356503009796198, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Jules Ahoka": {"xgL": 0, "xgC": 0.343116843141611, "xgR": 0, "sL": 0, "sC": 2, "sR": 0}, "Emmanuel Emegha": {"xgL": 0.055665392428637, "xgC": 0.8230359405279171, "xgR": 0, "sL": 1, "sC": 2, "sR": 0}, "Luca Williams-Barnett": {"xgL": 0, "xgC": 0.8115902543067899, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "Exequiel Palacios": {"xgL": 0.01656112074852, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}, "Jens Hjertø-Dahl": {"xgL": 0, "xgC": 0.12915939092636, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Matt Crooks": {"xgL": 0.080349735915661, "xgC": 0, "xgR": 0.032069578766823, "sL": 1, "sC": 0, "sR": 1}, "Matthijs de Ligt": {"xgL": 0, "xgC": 0.01635435782373, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Gustavo Hamer": {"xgL": 0, "xgC": 0.063650820404291, "xgR": 0, "sL": 0, "sC": 3, "sR": 0}, "João Gomes": {"xgL": 0, "xgC": 0.30948823690414, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Yankuba Minteh": {"xgL": 0, "xgC": 0.05792661011219, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Michael Svoboda": {"xgL": 0, "xgC": 0.013983638957143, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Zavier Gozo": {"xgL": 0, "xgC": 0.43957027792931, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Eli Junior Kroupi": {"xgL": 0, "xgC": 0.60207468271255, "xgR": 0, "sL": 0, "sC": 1, "sR": 0}, "Piero Hincapié": {"xgL": 0.020230641588569, "xgC": 0, "xgR": 0, "sL": 1, "sC": 0, "sR": 0}}
FLANK_ALIAS = {"eze": "Eberechi Eze", "merino": "Mikel Merino", "rudoni": "Jack Rudoni", "magalhaes": "Gabriel Magalhães", "degaard": "Martin Ødegaard", "tzolis": "Christos Tzolis", "saka": "Bukayo Saka", "lewis-skelly": "Myles Lewis-Skelly", "rice": "Declan Rice", "tchaouna": "Loum Tchaouna", "calafiori": "Riccardo Calafiori", "white": "Ben White", "havertz": "Kai Havertz", "maguire": "Harry Maguire", "sesko": "Benjamin Šeško", "mainoo": "Kobbie Mainoo", "cunha": "Matheus Cunha", "mbeumo": "Bryan Mbeumo", "giles": "Ryan Giles", "drameh": "Cody Drameh", "mazraoui": "Noussair Mazraoui", "belloumi": "Mohamed Belloumi", "heaven": "Ayden Heaven", "dorgu": "Patrick Dorgu", "mendy": "Nobel Mendy", "tielemans": "Youri Tielemans", "ajayi": "Semi Ajayi", "mcburnie": "Oliver McBurnie", "pino": "Yéremy Pino", "alcaraz": "Carlos Alcaraz", "beto": "Beto", "larsen": "Jørgen Strand Larsen", "canvot": "Jaydee Canvot", "george": "Tyrique George", "guessand": "Evann Guessand", "ndiaye": "Iliman Ndiaye", "barry": "Thierno Barry", "dewsbury-hall": "Kiernan Dewsbury-Hall", "hackney": "Hayden Hackney", "mateta": "Jean-Philippe Mateta", "tarkowski": "James Tarkowski", "nketiah": "Eddie Nketiah", "mcneil": "Dwight McNeil", "diarra": "Habib Diarra", "clarke": "Jack Clarke", "meunier": "Thomas Meunier", "nunez": "Marcelino Núñez", "brobbey": "Brian Brobbey", "enciso": "Julio Enciso", "maeda": "Daizen Maeda", "hume": "Trai Hume", "angulo": "Nilson Angulo", "o'nien": "Luke O'Nien", "sadiki": "Noah Sadiki", "emersonn": "Emersonn", "gibbs-white": "Morgan Gibbs-White", "stach": "Anton Stach", "calvert-lewin": "Dominic Calvert-Lewin", "jesus": "Igor Jesus", "muharemovic": "Tarik Muharemović", "wood": "Chris Wood", "aina": "Ola Aina", "aaronson": "Brenden Aaronson", "bijol": "Jaka Bijol", "milenkovic": "Nikola Milenković", "rodon": "Joe Rodon", "yarmoliuk": "Yehor Yarmoliuk", "schade": "Kevin Schade", "solanke": "Dominic Solanke", "ajer": "Kristoffer Ajer", "tel": "Mathys Tel", "collins": "Nathan Collins", "thiago": "Igor Thiago", "anthony": "Jaidon Anthony", "moore": "Mikey Moore", "tonali": "Sandro Tonali", "janelt": "Vitaly Janelt", "kayode": "Michael Kayode", "jensen": "Mathias Jensen", "lewis-potter": "Keane Lewis-Potter", "gallagher": "Conor Gallagher", "kostoulas": "Charalampos Kostoulas", "costinha": "Costinha", "gomez": "Diego Gómez", "barkley": "Ross Barkley", "rutter": "Georginio Rutter", "hinshelwood": "Jack Hinshelwood", "vuskovic": "Luka Vušković", "maatsen": "Ian Maatsen", "ayari": "Yasin Ayari", "cuyper": "Maxim De Cuyper", "wieffer": "Mats Wieffer", "mcginn": "John McGinn", "lindelof": "Victor Lindelöf", "buendia": "Emiliano Buendía", "gvardiol": "Joško Gvardiol", "guehi": "Marc Guéhi", "jebbison": "Daniel Jebbison", "haaland": "Erling Haaland", "foden": "Phil Foden", "semenyo": "Antoine Semenyo", "kluivert": "Justin Kluivert", "tavernier": "Marcus Tavernier", "rayan": "Rayan", "o'reilly": "Nico O'Reilly", "lewis": "Rico Lewis", "szoboszlai": "Dominik Szoboszlai", "frimpong": "Jeremie Frimpong", "koumas": "Lewis Koumas", "barnes": "Harvey Barnes", "wissa": "Yoane Wissa", "isak": "Alexander Isak", "ramsey": "Jacob Ramsey", "elanga": "Anthony Elanga", "dijk": "Virgil van Dijk", "gakpo": "Cody Gakpo", "willock": "Joe Willock", "gravenberch": "Ryan Gravenberch", "ngumoha": "Rio Ngumoha", "miley": "Lewis Miley", "wirtz": "Florian Wirtz", "osula": "William Osula", "kerkez": "Miloš Kerkez", "dedic": "Amar Dedić", "muniz": "Rodrigo Muniz", "neto": "Pedro Neto", "garcia": "Gonzalo García", "sessegnon": "Ryan Sessegnon", "robinson": "Antonee Robinson", "king": "Josh King", "pedro": "João Pedro", "castagne": "Timothy Castagne", "palmer": "Cole Palmer", "rogers": "Morgan Rogers", "bassey": "Calvin Bassey", "lavia": "Roméo Lavia", "hato": "Jorrel Hato", "berge": "Sander Berge", "colwill": "Levi Colwill", "mcaidoo": "Ryan McAidoo", "cherki": "Rayan Cherki", "donnarumma": "Gianluigi Donnarumma", "anderson": "Elliot Anderson", "khalaili": "Anan Khalaili", "richards": "Chris Richards", "mitchell": "Tyrick Mitchell", "dias": "Rúben Dias", "kamada": "Daichi Kamada", "delap": "Liam Delap", "tsimikas": "Kostas Tsimikas", "williams": "Neco Williams", "ndoye": "Dan Ndoye", "murillo": "Murillo", "schlager": "Xaver Schlager", "scott": "Alex Scott", "evanilson": "Evanilson", "silva": "António Silva", "branthwaite": "Jarrad Branthwaite", "dasilva": "Jay DaSilva", "millar": "Liam Millar", "grimes": "Matt Grimes", "sakamoto": "Tatsuhiro Sakamoto", "awoniyi": "Taiwo Awoniyi", "amenda": "Aurèle Amenda", "stroud": "Elliot Stroud", "yirenkyi": "Caleb Yirenkyi", "kudus": "Mohammed Kudus", "marmoush": "Omar Marmoush", "woltemade": "Nick Woltemade", "porro": "Pedro Porro", "botman": "Sven Botman", "hall": "Lewis Hall", "hecke": "Jan Paul van Hecke", "robertson": "Andy Robertson", "gro": "Pascal Groß", "barco": "Valentín Barco", "kadoglu": "Ferdi Kadıoğlu", "lacroix": "Maxence Lacroix", "boscagli": "Olivier Boscagli", "yalcouye": "Malick Yalcouyé", "nmecha": "Lukas Nmecha", "justin": "James Justin", "damsgaard": "Mikkel Damsgaard", "okafor": "Noah Okafor", "ampadu": "Ethan Ampadu", "mundle": "Romaine Mundle", "rowe": "Emile Smith Rowe", "charles": "Shea Charles", "fee": "Enzo Le Fée", "isidor": "Wilson Isidor", "ballard": "Daniel Ballard", "iwobi": "Alex Iwobi", "akpom": "Chuba Akpom", "dalot": "Diogo Dalot", "rashford": "Marcus Rashford", "greaves": "Jacob Greaves", "martinez": "Lisandro Martínez", "lukic": "Saša Lukić", "davis": "Leif Davis", "o'shea": "Dara O'Shea", "cash": "Matty Cash", "mcateer": "Kasey McAteer", "flemming": "Zian Flemming", "issahaku": "Abdul Fatawu Issahaku", "allister": "Alexis Mac Allister", "gannon-doak": "Ben Gannon-Doak", "thiaw": "Malick Thiaw", "truffert": "Adrien Truffert", "smith": "Adam Smith", "schuster": "Jannik Schuster", "xhaka": "Granit Xhaka", "david": "Promise David", "tanaka": "Ao Tanaka", "bogle": "Jayden Bogle", "larsson": "Hugo Larsson", "chilwell": "Ben Chilwell", "bobb": "Oscar Bobb", "simms": "Ellis Simms", "pinnock": "Ethan Pinnock", "fernandez": "Enzo Fernández", "mcatee": "James McAtee", "ven": "Micky van de Ven", "savio": "Sávio", "jair": "Jair", "bentancur": "Rodrigo Bentancur", "cho": "Mohamed Ali Cho", "mings": "Tyrone Mings", "slater": "Regan Slater", "jackson": "Nicolas Jackson", "hemmings": "George Hemmings", "maitland-niles": "Ainsley Maitland-Niles", "grealish": "Jack Grealish", "armstrong": "Harrison Armstrong", "shaw": "Luke Shaw", "johnson": "Brennan Johnson", "estevao": "Estêvão", "zubimendi": "Martín Zubimendi", "gusto": "Malo Gusto", "alysson": "Alysson", "mbaye": "Ibrahim Mbaye", "diomande": "Ousmane Diomande", "adams": "Tyler Adams", "hickey": "Aaron Hickey", "egan": "John Egan", "norton-cuffy": "Brooke Norton-Cuffy", "coyle": "Lewie Coyle", "philogene-bidace": "Jaden Philogene-Bidace", "wharton": "Adam Wharton", "kevin": "Kevin", "barcola": "Bradley Barcola", "bergvall": "Lucas Bergvall", "gray": "Archie Gray", "garner": "James Garner", "mukiele": "Nordi Mukiele", "guimaraes": "Bruno Guimarães", "thomas-asante": "Brandon Thomas-Asante", "osman": "Ibrahim Osman", "dunk": "Lewis Dunk", "mason-clark": "Ephron Mason-Clark", "onyeka": "Frank Onyeka", "toure": "Bazoumana Touré", "elvedi": "Nico Elvedi", "carvalho": "Fabio Carvalho", "quenda": "Geovany Quenda", "chavarria": "Pep Chavarría", "maddison": "James Maddison", "manzambi": "Johan Manzambi", "kamara": "Boubacar Kamara", "ruggeri": "Matteo Ruggeri", "o'riley": "Matt O'Riley", "struijk": "Pascal Struijk", "andres": "Chema Andrés", "konsa": "Ezri Konsa", "diop": "Issa Diop", "dibling": "Tyler Dibling", "mykolenko": "Vitaliy Mykolenko", "iroegbunam": "Tim Iroegbunam", "gelhardt": "Joe Gelhardt", "gourna-douath": "Lucas Gourna-Douath", "herrington": "Lucas Herrington", "fernandez-pardo": "Matías Fernández-Pardo", "murphy": "Jacob Murphy", "christie": "Ryan Christie", "lerma": "Jefferson Lerma", "doku": "Jérémy Doku", "danso": "Kevin Danso", "methalie": "Dayann Methalie", "mount": "Mason Mount", "madueke": "Noni Madueke", "gudmundsson": "Gabriel Gudmundsson", "diouf": "El Hadji Malick Diouf", "rodriguez": "Álvaro Rodriguez", "henderson": "Jordan Henderson", "caicedo": "Moisés Caicedo", "egeli": "Sindre Walle Egeli", "affengruber": "David Affengruber", "hadjam": "Jaouen Hadjam", "baleba": "Carlos Baleba", "zirkzee": "Joshua Zirkzee", "diallo": "Amad Diallo", "keane": "Michael Keane", "bouaddi": "Ayyoub Bouaddi", "jacquet": "Jérémy Jacquet", "mfuni": "Stephen Mfuni", "cherif": "Sidiki Cherif", "rohl": "Merlin Röhl", "nyoni": "Trey Nyoni", "cairney": "Tom Cairney", "gonzalez": "Nico González", "goretzka": "Leon Goretzka", "adli": "Amine Adli", "cook": "Lewis Cook", "hill": "James Hill", "gyokeres": "Viktor Gyökeres", "davies": "Ben Davies", "odoi": "Callum Hudson Odoi", "khusanov": "Abdukodir Khusanov", "ewijk": "Milan van Ewijk", "kulusevski": "Dejan Kulusevski", "penders": "Mike Penders", "disasi": "Axel Disasi", "osorio": "Darío Osorio", "joelinton": "Joelinton", "burn": "Dan Burn", "berg": "Sepp van den Berg", "araujo": "Ronald Araújo", "lacey": "Shea Lacey", "yoro": "Leny Yoro", "santos": "Andrey Santos", "longstaff": "Sean Longstaff", "tuterov": "Timur Tuterov", "talbi": "Chemsdine Talbi", "rigg": "Chris Rigg", "acheampong": "Josh Acheampong", "bahoya": "Jean-Mattéo Bahoya", "kalimuendo": "Arnaud Kalimuendo", "yates": "Ryan Yates", "mandava": "Reinildo Mandava", "gboho": "Yann Gboho", "alderete": "Omar Alderete", "torp": "Victor Torp", "luis": "Florentino Luís", "allan": "Allan", "nunes": "Matheus Nunes", "garnacho": "Alejandro Garnacho", "torres": "Pau Torres", "suzuki": "Zion Suzuki", "schar": "Fabian Schär", "o'brien": "Jake O'Brien", "steur": "Sean Steur", "welbeck": "Danny Welbeck", "harwood-bellis": "Taylor Harwood-Bellis", "ahoka": "Jules Ahoka", "emegha": "Emmanuel Emegha", "williams-barnett": "Luca Williams-Barnett", "hjert-dahl": "Jens Hjertø-Dahl", "crooks": "Matt Crooks", "ligt": "Matthijs de Ligt", "hamer": "Gustavo Hamer", "gomes": "João Gomes", "minteh": "Yankuba Minteh", "svoboda": "Michael Svoboda", "gozo": "Zavier Gozo", "kroupi": "Eli Junior Kroupi", "hincapie": "Piero Hincapié"}
FLANK_ROUND = 12
SOFA_NAMES = {"Arsenal": "Arsenal", "Aston Villa": "Aston Villa", "Bournemouth": "AFC Bournemouth", "Brentford": "Brentford", "Brighton": "Brighton & Hove Albion", "Chelsea": "Chelsea", "Coventry City": "Coventry City", "Crystal Palace": "Crystal Palace", "Everton": "Everton", "Fulham": "Fulham", "Hull City": "Hull City", "Ipswich Town": "Ipswich Town", "Leeds": "Leeds United", "Liverpool": "Liverpool FC", "Man City": "Manchester City", "Man Utd": "Manchester United", "Newcastle": "Newcastle United", "Nott'm Forest": "Nottingham Forest", "Sunderland": "Sunderland", "Spurs": "Tottenham Hotspur"}
