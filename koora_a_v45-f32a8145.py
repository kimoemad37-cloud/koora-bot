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
STATS_PER_DAY = 9999     # حد أقصى في اليوم (كبّره أو صغّره)
STATS_HOURS = (8.0, 23.5)  # من 8 الصبح لـ 11:30 بالليل بتوقيت القاهرة
STATS_EVERY_MIN = 30     # أقل فاصل بين إحصائية والتانية (دقيقة)
STATS_GAP_MIN = 2       # أقل فاصل بعد أي بوست تاني بالجروب (دقيقة)
STATS_NO_REPEAT_DAYS = 7 # نفس صاحب المركز الأول مش بيتكرر قبل أسبوع
STATS_AVOID_MATCHES = False  # True = ماتنزلش إحصائيات وقت الماتشات
NEWS_FEED = True         # أخبار وإشاعات انتقالات ولاعيبة وفرق من RSS (سكاي سبورتس وBBC)
FEED_MINUTES = 10        # كل قد إيه يفحص الأخبار
FEED_GAP_MIN = 1        # أقل فاصل بين خبر والتاني (دقيقة)
FEED_MAX_AGE_H = 14       # مش بينشر خبر أقدم من كده (ساعة)
FEED_PER_DAY = 9999        # حد أقصى أخبار في اليوم
TRANSLATE = True         # ترجمة العناوين للعربي (آلية ومجانية). لو وقعت البوت ينزل الخبر بالإنجليزي بس
TRANSLATE_DAILY_CHARS = 60000  # حد يومي أمان (MyMemory المجاني ~5000 حرف في اليوم)
LEAKS = True             # فقرة التسريبات: أخبار تشكيلة وإصابات من الصحف وقناة فابريزيو، وملخص قبل الديدلاين بساعتين
LEAK_MINUTES = 5         # كل قد إيه يفحص التسريبات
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


def tg_call(method, payload=None):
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
    if res and res.get("ok"):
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
            send("⏰ باقي ساعتين على ديدلاين الجولة %d!\nآخر ميعاد لتظبيط الفريق: %s (توقيت القاهرة). ظبط تشكيلتك والكابتن دلوقتي." % (gw, when))
            save_state()
        elif left <= 24 * 3600 and not sent.get("%d-24" % gw):
            sent["%d-24" % gw] = True
            send("⏳ باقي أقل من 24 ساعة على ديدلاين الجولة %d.\nآخر ميعاد: %s (توقيت القاهرة). شوف الإصابات واعمل تغييراتك." % (gw, when))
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
            tag = "مؤكد تقريبًا" if like >= 5 else "محتمل"
            out.append("%s %s (%s) %.1f · %s · تقدم %+.0f%% ← متوقع %+.0f%%" % (
                sign, el["web_name"], _tn(bs, el["team"]), el["now_cost"] / 10, tag,
                cur, pred if sign == "▲" else -pred))
        return out
    if rise:
        lines.append("📈 هيغلوا:")
        lines += fmt("▲", rise)
    if fall:
        lines.append("📉 هيرخصوا:")
        lines += fmt("▼", fall)
    lines.append("ℹ️ ده تقدير FPL نفسه (إرشاد مش ضمان). 100% = التغيير بيحصل. بيتحدث كل 15 دقيقة تقريبًا.")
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
            send(text)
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
        {"client": "gtx", "sl": "en", "tl": "ar", "dt": "t", "q": text})
    d = http_get_json(url, tries=1)
    return "".join(x[0] for x in d[0] if x and x[0])


def translate_ar(text):
    """بيرجع ترجمة عربي، أو None لو مفيش ترجمة موثوقة (وقتها الخبر ينزل بالإنجليزي بس)."""
    if not TRANSLATE or not text:
        return None
    cache = state.setdefault("tr_cache", {})
    if text in cache:
        return cache[text] or None
    today = cairo_day()
    if state.get("tr_day") != today:
        state["tr_day"], state["tr_chars"] = today, 0
    if state["tr_chars"] + len(text) > TRANSLATE_DAILY_CHARS or len(text.encode("utf-8")) > 480:
        return None
    result = None
    for fn in (_tr_mymemory, _tr_google):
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
    cache[text] = result or ""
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
            "spurs", "tottenham", "sunderland", "premier league", "pl "]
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


def _is_pl(title, desc=""):
    t = (title + " " + desc).lower()
    if any(w in t for w in ("women", "wsl", "u21", "u18", "u23")):
        return False
    return any(w in t for w in PL_WORDS)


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
        pub = None
        try:
            from email.utils import parsedate_to_datetime
            pub = parsedate_to_datetime(it.findtext("pubDate")).timestamp()
        except Exception:
            pass
        if title and link:
            out.append({"title": title, "link": link, "guid": guid, "pub": pub,
                        "desc": (it.findtext("description") or "")[:300]})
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
            if not _is_pl(it["title"], it["desc"]):
                continue
            if "/watch/video" in it["link"]:
                continue
            queue.append({"title": it["title"], "link": it["link"], "source": name,
                          "kind": _classify(it["title"], transfer), "pub": it["pub"] or now})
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
        ar = translate_ar(r["title"]) or r["title"]
        lines.append("%s %s" % ("🔁" if r["tr"] else "🕵️", ar[:150]))
    lines.append("📡 مصادر خارجية (ثانوي، مش FPL). الروابط في البوستات اللي فاتت.")
    send("\n".join(lines))
    state["recap_last"] = t
    save_state()


KEEPALIVE_MIN = 50        # لو الجروب ساكت أكتر من كده بينزل حاجة جديدة (من 9 الصبح لـ 2 بعد نص الليل بتوقيت القاهرة)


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


def poll_keepalive():
    now = datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    if 2.0 <= h < 9.0:
        return
    t = time.time()
    if t - state.get("last_post", 0) < KEEPALIVE_MIN * 60:
        return
    if not state.get("keepalive_armed"):
        state["keepalive_armed"] = True          # أول تشغيل بعد ريستارت: ماننزلش حاجة فورًا
        state["last_post"] = t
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
    now = now or datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    q = state.get("feed_queue")
    if not q or not (STATS_HOURS[0] <= h < STATS_HOURS[1]):
        return
    t = now.timestamp()
    today = cairo_day(now)
    if state.get("feed_day") != today:
        state["feed_day"], state["feed_count"] = today, 0
    if state["feed_count"] >= FEED_PER_DAY:
        return
    if t - state.get("last_post", 0) < FEED_GAP_MIN * 60:
        return
    item = q.pop(0)
    state["feed_count"] += 1
    if "text" in item:       # عناصر قديمة من نسخة سابقة
        send(item["text"])
    else:
        tr = item["kind"] in ("rumour", "done")
        send_item(feed_text(item, item["source"], item["kind"]), item["title"], tr)
        note_recent(item["title"], item["link"], item["source"], tr)
    save_state()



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
LEAK_TG = [("فابريزيو رومانو (قناته الرسمية على تليجرام)", "FabrizioRomanoTG")]
LEAK_WORDS = ["team news", "predicted", "line-up", "lineup", "line up", "starting xi", "starts", "to start", "start for",
              "start against", "injur", "doubt", "ruled out", "rule out", "fitness", "fit to", "return", "suspend",
              "bench", "dropped", "drop ", "press conference", "late test", "scan", "back in training", "available",
              "unavailable", "miss ", "misses", "sidelined", "knock", "confirmed team", "expected to", "set to play",
              "will play", "boost", "blow", "recall", "rotation", "rested", "rest ", "captain", "selection",
              "squad", "out for", "weeks", "dilemma", "double blow", "fpl", "fantasy", "gameweek", "deadline"]


TRANSFER_WORDS = ["transfer", "signing", "sign ", "signs", "signed", "bid", "loan", "fee", "deal", "here we go",
                  "medical", "agreed", "agrees", "contract", "release clause", "linked", "target", "swoop",
                  "move for", "january", "summer window", "joins", "join ", "joined", "£", "€", "m move", "approach",
                  "talks", "negotiat", "offer", "interest", "wantaway", "exit", "depart", "leave ", "leaves",
                  "permanent", "buy option", "buyout", "free agent", "extend", "new deal"]
TRANSFER_DONE = ["here we go", "done deal", "official", "confirmed", "completed", "completes", "signs", "signed",
                 "joins", "unveiled", "agreed", "medical"]


def is_transfer(title, desc=""):
    t = (title + " " + desc).lower()
    return any(w in t for w in TRANSFER_WORDS)


def transfer_status(title):
    t = title.lower()
    return "done" if any(w in t for w in TRANSFER_DONE) else "rumour"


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
    first = not state.get("leak_seeded")
    sources = [(n, u, "rss") for n, u in LEAK_FEEDS] + [(n, c, "tg") for n, c in LEAK_TG]
    for name, ref, kind in sources:
        try:
            items = fetch_feed(ref) if kind == "rss" else fetch_tg_channel(ref)
        except Exception as e:
            log("مصدر التسريبات %s: %s" % (name, e))
            continue
        for it in items:
            k = _item_key(it)
            if it["guid"] in seen or k in seen:
                continue
            seen[it["guid"]] = now
            seen[k] = now
            if first:
                continue
            if it["pub"] and now - it["pub"] > LEAK_MAX_AGE_H * 3600:
                continue
            if "/watch/video" in it["link"] or "/video/" in it["link"]:
                continue
            if not _is_pl(it["title"], it["desc"]):
                continue
            tr = kind == "tg" or is_transfer(it["title"], it["desc"])
            if kind == "rss" and not tr and not _leak_match(it["title"], it["desc"]):
                continue
            if k in fseen or it["guid"] in fseen:      # الخبر العادي نزل قبل كده
                continue
            fseen[it["guid"]] = now
            fseen[k] = now
            q.append({"title": it["title"], "link": it["link"], "source": name, "pub": it["pub"] or now,
                      "tg": kind == "tg", "transfer": tr})
    state["leak_seeded"] = True
    for kk in [kk for kk, v in seen.items() if now - v > 7 * 86400]:
        del seen[kk]
    q.sort(key=lambda x: x["pub"])
    del q[:-120]
    save_state()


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
    head = "🕵️ تسريب" if not item.get("tg") else "🕵️ من فابريزيو"
    if ar:
        return "%s (مش مؤكد)\n%s\n🌐 ترجمة آلية، وممكن تغلط في الأسماء\n🇬🇧 الأصل: %s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (
            head, ar, item["title"], item["link"], item["source"])
    return "%s (مش مؤكد)\n%s\n🔗 %s\n📡 مصدر خارجي (ثانوي، مش FPL): %s" % (head, item["title"], item["link"], item["source"])


def send_leaks(limit=3):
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
        lines.append("📰 مصادر خارجية (ثانوي، مش من FPL) · آخر تسريبات الصحف (عناوينها بالإنجليزي، مش مؤكدة):")
        for r in recent[-8:]:
            lines.append("• %s\n  🔗 %s (%s)" % (r["title"][:140], r["link"], r["source"]))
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


def poll_leaks_all():
    try:
        poll_leaks()
        send_leaks()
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


def poll_fpl_news(force=False):
    if not force and time.time() - state.get("news_last", 0) < NEWS_MINUTES * 60:
        return
    state["news_last"] = time.time()
    try:
        bs = fpl_bootstrap(max_age=NEWS_MINUTES * 60 - 60)
        if not bs:
            return
        cur, nxt = _fpl_events(bs)
        if FPL_PRICES:
            msg = price_changes(bs)
            if msg:
                send(msg)
            today = cairo_day()
            if datetime.now(CAIRO).hour >= PRICE_PREDICT_HOUR and state.get("predict_day") != today:
                state["predict_day"] = today
                msg = price_predict(bs)
                if msg:
                    send(msg)
        try:
            spm = setpiece_changes(bs)
            if spm:
                send(spm)
        except Exception as e:
            log("الضربات الثابتة: %s" % e)
        # 1) ملخص بعد الجولة: مرة واحدة لكل جولة، بعد ما النقط تتأكد
        fin = [e for e in bs["events"] if e.get("finished") and e.get("data_checked")]
        if fin:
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
                            send(lt)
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
                if dl and state.get("sp_gw") != gw:
                    left1 = (datetime.fromisoformat(dl.replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
                    if left1 <= 48 * 3600:
                        state["sp_gw"] = gw
                        sp = setpiece_overview(bs, gw, set(teams))
                        if sp:
                            send(sp)
                if dl and state.get("form_gw") != gw:
                    left = (datetime.fromisoformat(dl.replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds()
                    if left <= 36 * 3600:
                        state["form_gw"] = gw
                        fm = news_form(bs, gw, set(teams))
                        if fm:
                            send(fm)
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
    while True:
        try:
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
                if FPL_DC_ALERT:
                    poll_fpl_dc()
                if FPL_DEADLINE:
                    poll_deadline()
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
            except Exception as e:
                log("خطأ مؤقت: %s" % e)
                time.sleep(5)


if __name__ == "__main__":
    main()
