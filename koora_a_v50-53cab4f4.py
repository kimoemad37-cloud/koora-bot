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
import copy as _copy
import hashlib
import hmac
import json
import os
import secrets
import sys
import time
import threading
import gc
import socket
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

MATCH_POLL_SEC = 8       # متابعة أحداث الماتش (ESPN) كل 8 ثواني في لوب مستقل
FAST_POLL_SEC = 5        # المسار السريع (365Scores) للأهداف والكروت كل 5 ثواني
POLL_SECONDS = 60        # كل قد إيه يشيك على الماتشات الشغالة
DISCOVER_MINUTES = 10    # كل قد إيه يدور على ماتشات جديدة النهارده
LINEUP_ALERT = False     # يبعت تنبيه أول ما التشكيلة الرسمية تنزل
FPL_NEWS = True          # أخبار الفانتازي: إصابات قبل الجولة، فورمة اللاعيبة، وأحسن لاعيبة بعد كل جولة
NEWS_MINUTES = 15        # كل قد إيه يفحص أخبار FPL (الملف بيتحمل مضغوط ~180KB)
FORM_TOP = 15            # أد إيه لاعيب (الأكتر تملّكًا) يفحص فورمتهم قبل الجولة
FPL_DEADLINE = True      # تذكير قبل ديدلاين الجولة بـ 24 ساعة وبساعتين
PRICE_FROM_CHANNEL = True    # ارتفاع/انخفاض الأسعار بينزل بس لما القناة تنزله (قرار كريم)؛ البوت مابيبعتش رسالته من FPL
PC_SCHED_FROM_CHANNEL = True   # جدول المؤتمرات بينزل بس لما القناة تنزله (قرار كريم)
AVG_FROM_CHANNEL = True      # الأفريدج بينزل بس لما القناة تنزله (قرار كريم)؛ مفيش بوست من داتا الموقع
FPL_PRICES = True        # أسعار: اللي اتغير فعلًا بس
PRICE_PREDICT = False    # كريم 11 ديسمبر: ممنوع أي توقع ارتفاع/انخفاض، اللي اتغير فعلًا بس
PRICE_PREDICT_HOUR = 22  # الساعة كام بتوقيت القاهرة ينزل توقع الأسعار (مرة في اليوم)
FPL_STATS = False         # إحصائيات لاعيبة وفرق من FPL في أي وقت (بالفاصل اللي تحته)
STATS_PER_DAY = 3        # حد أقصى إحصائيات في اليوم (اتقلل بطلب كريم)
QUIET_START, QUIET_END = 2, 9   # وقت الهدوء: الإحصائيات بس اللي بتقف 2-9 الصبح بتوقيت القاهرة
STATS_HOURS = (9.0, 23.5)  # وقت الهدوء 2-9: الإحصائيات بتبدأ من 9 الصبح لـ 11:30 بالليل بتوقيت القاهرة
STATS_EVERY_MIN = 180     # أقل فاصل بين إحصائية والتانية (دقيقة) (اتزود من 30 بطلب كريم)
STATS_GAP_MIN = 2       # أقل فاصل بعد أي بوست تاني بالجروب (دقيقة)
STATS_NO_REPEAT_DAYS = 7 # نفس صاحب المركز الأول مش بيتكرر قبل أسبوع
STATS_AVOID_MATCHES = False  # True = ماتنزلش إحصائيات وقت الماتشات
NEWS_FEED = True         # أخبار وإشاعات انتقالات ولاعيبة وفرق من RSS (سكاي سبورتس وBBC)
FEED_MINUTES = 10        # كل قد إيه يفحص الأخبار
FEED_GAP_MIN = 10       # أقل فاصل بين خبر والتاني (دقيقة)
FEED_MAX_AGE_H = 4       # مش بينشر خبر أقدم من كده (ساعة)
FEED_PER_DAY = 6          # حد أقصى أخبار في اليوم (كريم 6 ديسمبر: أخبار قليلة وكاملة بس)
FEED_PER_HOUR = 2         # وأقصى خبرين في الساعة
TRANSLATE = True         # ترجمة العناوين للعربي (آلية ومجانية). لو وقعت البوت ينزل الخبر بالإنجليزي بس
TRANSLATE_DAILY_CHARS = 60000  # حد يومي أمان (MyMemory المجاني ~5000 حرف في اليوم)
LEAKS = True             # فقرة التسريبات: أخبار تشكيلة وإصابات من الصحف وقناة فابريزيو، وملخص قبل الديدلاين بساعتين
PREDXI = True            # كارت التشكيلات المتوقعة المجمع قبل الديدلاين (قرار كريم 4 ديسمبر)
PREDXI_OPEN_H, PREDXI_CLOSE_H = 3.5, 1.25   # النافذة قبل الديدلاين بالساعات
PREDXI_MAX_POSTS = 2     # لكل ماتش: أول نسخة + تحديث واحد لو الأخبار غيّرت التوقع
PREDXI_GAP_MIN = 8       # أقل فاصل بين ألبومات المتوقعة بالدقايق
PREDXI_CHECK_MIN = 20    # كل قد إيه نعيد حساب التوقعات
SCORER_GW = True           # كارت المرشحين للتسجيل (تقدير xG) قبل الديدلاين مرة واحدة كل جولة (قرار كريم 4 ديسمبر)
FIRST_POLL_MAX_MIN = 45
LEAK_MINUTES = 3         # كل قد إيه يفحص التسريبات
LEAK_GAP_SEC = 20        # أقل فاصل بين تسريب والتاني (ثانية)
LEAK_MAX_AGE_H = 4      # مش بينشر تسريب أقدم من كده
CAPTAIN_POLL = True      # استفتاء الكابتن قبل الديدلاين بـ 24 ساعة، والنتيجة بعد الجولة
LEAGUE_ID = 1288465      # دوري "تالته ثانوي" على FPL: ترتيب بعد كل جولة (0 = اقفله)
FPL_DC_ALERT = True      # يبعت تنبيه لما لاعب يكمّل مساهماته الدفاعية في الفانتازي (+2 نقطة)

# حدود المساهمات الدفاعية في FPL (موسم 2026/27، من الموقع الرسمي):
# مدافع: 10 (تشتيت+بلوك+اعتراض+تدخلات) · وسط/هجوم: 12 (+استخلاصات) · الحارس: مفيش

# ====================== من هنا ورا متعدلش حاجة ======================

ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/{}"
# v50-bj: ESPN من أكتر من ناقل — لو الدومين الأساسي محجوب من السيرفر بنجرب التاني وبعدين ريلاي مجاني
ESPN_BASES = ["https://site.api.espn.com/apis/site/v2/sports/soccer/",
              "https://site.web.api.espn.com/apis/site/v2/sports/soccer/"]
_EP = {"good": None, "bad": {}, "relay": 0.0, "logged": False}
TG = "https://api.telegram.org/bot{}/{}"
STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "koora_bot_state.json")
STATE_FILE_PATH = STATE_FILE
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      "Accept": "application/json,text/plain,*/*", "Accept-Encoding": "gzip"}


def log(msg):
    print("[%s] %s" % (datetime.now(CAIRO).strftime("%H:%M:%S"), msg), flush=True)


def _espn_get(path, tries=1):
    """بيرجع (json, اسم الناقل) لأول ناقل شغال: الدومين الأساسي ← الدومين التاني ← ريلاي مجاني (r.jina.ai)."""
    now = time.time()
    good = _EP.get("good")
    order = ([good] if good in ESPN_BASES else []) + [b for b in ESPN_BASES if b != good]
    for base in order:
        if _EP["bad"].get(base, 0) > now - 600:      # فشل قريب: نتخطاه ١٠ دقايق
            continue
        try:
            d = http_get_json(base + path, tries=tries)
            if d:
                if _EP.get("good") != base:
                    _EP["good"] = base
                    _EP["logged"] = False
                _EP["bad"].pop(base, None)
                return d, base
        except Exception:
            _EP["bad"][base] = now
    # ريلاي مجاني (بيستخدمه لو السيرفر محجوب من ESPN خالص)
    if now - _EP.get("relay", 0) > 20:
        _EP["relay"] = now
        try:
            u = "https://r.jina.ai/" + ESPN_BASES[0] + path
            req = urllib.request.Request(u, headers={"User-Agent": UA["User-Agent"]})
            with urllib.request.urlopen(req, timeout=45) as r:
                t = r.read().decode("utf-8", "replace")
            i = t.find('{"')
            if i >= 0:
                d = json.loads(t[i:])
                if d:
                    if _EP.get("good") != "relay":
                        _EP["good"] = "relay"
                        _EP["logged"] = False
                    return d, "relay"
        except Exception as e:
            log("ريلاي ESPN: %s" % e)
    return None, None


def _espn_log_src(base):
    if not _EP.get("logged"):
        _EP["logged"] = True
        log("📡 مصدر ESPN الشغال: %s" % (base if isinstance(base, str) else "?"))
def http_get_json(url, tries=3):
    for i in range(tries):
        _beat()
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


# ---------- منع التكرار الشامل: أي بوست يتبعت مرة واحدة بس (حتى بعد ريستارت) ----------
_fp_lock = threading.Lock()
FP_TTL = 7 * 86400


def _fp_norm(t):
    return re.sub(r"[\s\u200e\u200f]+", " ", str(t or "")).strip()


def _fp_seen(fp):
    """True لو البوست ده اتبعت قبل كده. لو جديد بيتسجل فورًا."""
    now = time.time()
    with _fp_lock:
        d = state.setdefault("sent_fp", {})
        if len(d) > 4000:
            for k in [k for k, v in d.items() if now - v > FP_TTL]:
                d.pop(k, None)
        if fp in d and now - d[fp] < FP_TTL:
            return True
        d[fp] = now
    return False


def _fp_forget(fp):
    with _fp_lock:
        state.get("sent_fp", {}).pop(fp, None)


def _fp_for(method, payload):
    p = payload or {}
    if method == "sendMessage":
        return "t:" + hashlib.sha1(_fp_norm(p.get("text")).encode("utf-8")).hexdigest()
    if method in ("sendPhoto", "sendVideo", "sendDocument", "sendAnimation"):
        ph = p.get("photo") or p.get("video") or p.get("document") or p.get("animation")
        if isinstance(ph, (bytes, bytearray)):
            return "c:" + hashlib.sha1(_fp_norm(p.get("caption")).encode("utf-8")).hexdigest()
        return "u:" + hashlib.sha1((str(ph) + "|" + _fp_norm(p.get("caption"))).encode("utf-8")).hexdigest()
    if method == "sendPoll":
        return "p:" + hashlib.sha1(_fp_norm(p.get("question")).encode("utf-8")).hexdigest()
    return None


# نسخة احتياطية خارجية للحالة (اختياري): GitHub Gist عن طريق متغيرات بيئة GIST_ID + GITHUB_TOKEN
_remote_last = [0.0]


def _remote_headers():
    return {"Authorization": "Bearer " + os.environ.get("GITHUB_TOKEN", ""), "Accept": "application/vnd.github+json",
            "User-Agent": "koora-bot", "Content-Type": "application/json"}


def remote_restore():
    gid, tok = os.environ.get("GIST_ID"), os.environ.get("GITHUB_TOKEN")
    if not (gid and tok):
        return None
    try:
        req = urllib.request.Request("https://api.github.com/gists/" + gid, headers=_remote_headers())
        with urllib.request.urlopen(req, timeout=20) as r:
            g = json.loads(r.read().decode("utf-8"))
        f = g["files"]["state.json.gz.b64"]
        raw = f.get("content") if not f.get("truncated") else urllib.request.urlopen(
            urllib.request.Request(f["raw_url"], headers=_remote_headers()), timeout=20).read().decode()
        import base64
        return json.loads(gzip.decompress(base64.b64decode(raw)).decode("utf-8"))
    except Exception as e:
        print("remote_restore: %s" % e)
        return None


def remote_backup(force=False):
    gid, tok = os.environ.get("GIST_ID"), os.environ.get("GITHUB_TOKEN")
    if not (gid and tok) or not BOT_TOKEN:
        return
    if not force and time.time() - _remote_last[0] < 90:
        return
    _remote_last[0] = time.time()
    try:
        import base64
        # الجيست السري مش خاص: ممنوع أي رقم جروب/مستخدم/ربط. بنحفظ بس حالة منع التكرار (CHAT_ID بييجي من متغيرات البيئة)
        _NOGIST = ("tr_cache", "chat_id", "owner_id", "test_chat", "test_ok", "bound", "migrated_from", "cap_poll")
        keep = {k: v for k, v in state.items() if k not in _NOGIST}
        raw = base64.b64encode(gzip.compress(json.dumps(keep, ensure_ascii=False).encode("utf-8"))).decode()
        body = json.dumps({"files": {"state.json.gz.b64": {"content": raw}}}).encode("utf-8")
        req = urllib.request.Request("https://api.github.com/gists/" + gid, data=body, headers=_remote_headers(), method="PATCH")
        urllib.request.urlopen(req, timeout=25).read()
        if state.get("sent_fp"):
            state.pop("no_hist", None)                # أول نسخة ناجحة والتاريخ فيه بصمات فعلية: التاريخ بقى معروف
    except Exception as e:
        print("remote_backup: %s" % e)


def _channel_seed_fps():
    """لو الجيست فشل: بنسترجع سجل منع التكرار من القناة نفسها (آخر رسايلها) بدل ما البوت يبقى أعمى ويعيد نشر القديم.
    بيرجع {بصمة: وقت}. أي رسالة نزلت قبل كده على القناة بتتسجّل، فأي بوست بنفس النص/الكابشن ما بينزلش تاني."""
    import html as _h
    if not BOT_TOKEN:
        return {}
    user = (os.environ.get("CHAT_ID") or "").strip()
    if not user.startswith("@"):
        try:
            req = urllib.request.Request(TG.format(BOT_TOKEN, "getChat"),
                                         data=json.dumps({"chat_id": user or CHAT_ID}).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                d = json.loads(r.read().decode("utf-8"))
            user = "@" + str((d.get("result") or {}).get("username") or "")
        except Exception as e:
            print("channel_seed getChat: %s" % e)
            return {}
    if len(user) < 3:
        return {}
    try:
        req = urllib.request.Request("https://t.me/s/" + user.lstrip("@"), headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            raw = r.read()
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        page = raw.decode("utf-8", "replace")
    except Exception as e:
        print("channel_seed fetch: %s" % e)
        return {}
    out, now = {}, time.time()
    for b in re.split(r'<div class="tgme_widget_message_wrap', page)[1:]:
        m = re.search(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, re.S)
        if not m:
            continue
        body = _h.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", m.group(1)))).strip()
        if not body:
            continue
        t = _fp_norm(body)
        h_ = hashlib.sha1(t.encode("utf-8")).hexdigest()
        out["t:" + h_] = now
        out["c:" + h_] = now
    return out


if not os.path.exists(STATE_FILE_PATH):
    _rs = remote_restore()
    if _rs:
        try:
            with open(STATE_FILE_PATH, "w", encoding="utf-8") as _f:
                json.dump(_rs, _f, ensure_ascii=False)
            print("تم استرجاع الحالة من النسخة الاحتياطية الخارجية ✅ (%d مفتاح)" % len(_rs))
        except Exception as _e:
            print("restore write: %s" % _e)
    else:
        # الجيست مش متوصل (GIST_ID/GITHUB_TOKEN ناقصين أو غلط): التاريخ مجهول، والشك = سكوت
        # فمنزرع علامة تمنع إعادة نشر اللقطات القديمة (أخبار الكاتش أب + كروت الملخصات). الحالة الجديدة بتتبني من دلوقتي.
        try:
            _pre = json.load(open(STATE_FILE_PATH, "r", encoding="utf-8")) if os.path.exists(STATE_FILE_PATH) else {}
        except Exception:
            _pre = {}
        _seed = _channel_seed_fps()
        if len(_seed) >= 3:
            _pre["sent_fp"] = dict(_pre.get("sent_fp") or {}, **_seed)
            print("تم استرجاع منع التكرار من القناة ✅ (%d بصمة)" % len(_seed))
        else:
            _pre["no_hist"] = True
            _pre["no_hist_until"] = time.time() + 3 * 3600     # 3 ساعات سكوت كامل للفقرات غير الحية وبعدها العادي
        _pre["catchup_done"] = True
        try:
            with open(STATE_FILE_PATH, "w", encoding="utf-8") as _f:
                json.dump(_pre, _f, ensure_ascii=False)
        except Exception as _e:
            print("no_hist write: %s" % _e)
        print("⚠️ استرجاع الجيست فشل (GIST_ID/GITHUB_TOKEN ناقصين أو غلط؟) — وضع عدم التكرار: من غير إعادة نشر القديم")

# بعد تشغيل جديد من غير ملف حالة (Render المجاني بيمسحه): كل الفقرات غير الماتشات الحية بتسجّل اللي موجود بس وما بتنشرش
# حاجة قديمة. الكتم بيشتغل أول MUTE_MIN دقيقة بس، وبعدها كل حاجة بتنزل عادي.
FRESH_BOOT = not os.path.exists(STATE_FILE_PATH) if "STATE_FILE_PATH" in globals() else False
MUTE_MIN = 6
PRESSER_SEED_MIN = 12
class _ThreadMute:
    """كتم لكل لوب لوحده (الأخبار ممكن تتكتم في أول 6 دقايق، والمؤتمرات لأ)."""
    def __init__(self):
        self.tl = threading.local()
        self.until = 0.0

    def __getitem__(self, k):
        return self.until if k == "until" else getattr(self.tl, "on", False)

    def __setitem__(self, k, v):
        if k == "until":
            self.until = v
        else:
            self.tl.on = v


_mute = _ThreadMute()
_tl_name = threading.local()
_hb = {}


def _beat():
    n = getattr(_tl_name, "name", None)
    if n:
        _hb[n] = time.time()


def _muted_send(method):
    return _mute["on"] and method in ("sendMessage", "sendPhoto", "sendDocument", "sendPoll", "sendMediaGroup", "sendVideo", "sendAnimation")



def tg_call(method, payload=None):
    _nofp = False
    if isinstance(payload, dict) and "_nofp" in payload:   # رسائل اللايف (أحداث الماتش) ليها منع تكرار خاص بيها، مش بصمة النص لمدة 7 أيام
        payload = dict(payload)
        _nofp = bool(payload.pop("_nofp"))
    _fp = None if _nofp else _fp_for(method, payload) if method in ("sendMessage", "sendPhoto", "sendVideo", "sendDocument", "sendAnimation", "sendPoll") else None
    if _fp and not _mute["on"]:
        if _fp_seen(_fp):
            log("♻️ تكرار متجاب (%s): %s" % (method, str((payload or {}).get("text") or (payload or {}).get("caption") or "")[:50].replace("\n", " ")))
            return None if method == "sendPoll" else {"ok": True, "result": {"message_id": 0}}
    else:
        _fp = None
    res = _tg_call_raw(method, payload)
    if _fp and not (res and (res.get("ok") if isinstance(res, dict) else True)):
        _fp_forget(_fp)
    return res


def _tg_call_raw(method, payload=None):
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


_SEND_LOCK = threading.RLock()


def send(text, chat=None, live=False):
    """الإرسال للجروب المربوط بس. لو مفيش جروب مربوط مش بيبعت أي حاجة."""
    target = chat if chat is not None else bound_chat()
    if not target:
        log("مفيش جروب مربوط، مش هبعت: " + text.split("\n")[0][:40])
        return None
    with _SEND_LOCK:          # كل الإرسال بيعدّي من هنا واحدة ورا واحدة (لوبات كتير بتبعت في نفس الوقت)
        pl_ = {"chat_id": target, "text": text, "disable_web_page_preview": True}
        if live:
            pl_["_nofp"] = True
        res = tg_call("sendMessage", pl_)
        if res and res.get("ok") and not _mute["on"]:
            log("📨 " + text.split("\n")[0][:80])
            if target == bound_chat():
                state["last_post"] = time.time()
        time.sleep(1.1)  # حد تليجرام: رسالة في الثانية للجروب
    return res


_chtype = {}


def is_channel():
    """قناة تليجرام (مش جروب)؟ بنسأل getChat مرة ونحفظ الرد. في القنوات الاستفتاء لازم يكون مجهول ومفيش poll_answer."""
    cid = bound_chat()
    if not cid:
        return False
    if cid not in _chtype:
        r = _tg_call_raw("getChat", {"chat_id": cid})
        if r and r.get("ok"):
            _chtype[cid] = (r["result"].get("type") == "channel")
        else:
            return False
    return _chtype[cid]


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


_save_lock = threading.Lock()


def save_state():
    with _save_lock:
        for _try in range(3):
            try:
                data = json.dumps(state, ensure_ascii=False)
                with open(STATE_FILE, "w", encoding="utf-8") as f:
                    f.write(data)
                remote_backup()
                return
            except RuntimeError:
                time.sleep(0.2)          # لوب تاني بيعدّل الحالة وقت الحفظ: نعيد
            except Exception as e:
                log("مش قادر أحفظ الحالة: %s" % e)
                return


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


def fmt_subs(evs, comp):
    """تبديلات نفس اللحظة: رسالة لكل فريق، 'تبديل X' ثم الداخلين 🟢 فوق والخارجين 🔴 تحت (من غير دقيقة ولا فوتر)."""
    home, away = sides_of(comp)
    tn = [(str(home.get("team", {}).get("id") or ""), team_disp(home.get("team", {}))),
          (str(away.get("team", {}).get("id") or ""), team_disp(away.get("team", {})))]
    groups, order = {}, []
    for ev in evs:
        ps = [p for p in (ev.get("participants") or []) if (p.get("athlete") or {}).get("displayName")]
        if not ps:
            continue
        tid = str((ps[0].get("team") or {}).get("id") or "")
        club = next((n for i, n in tn if i and i == tid), "")
        if not club:
            club = _tk_team(ev.get("text") or "", [(home.get("team", {}).get("displayName", ""), tn[0][1]), (away.get("team", {}).get("displayName", ""), tn[1][1])])
        g = groups.setdefault(club, ([], []))
        if club not in order:
            order.append(club)
        g[0].append(_pl_ar(ps[0]["athlete"]["displayName"]))
        if len(ps) > 1:
            g[1].append(_pl_ar(ps[1]["athlete"]["displayName"]))
    out = []
    for club in order:
        ins, outs = groups[club]
        out.append("\n".join(["تبديل %s" % club if club else "تبديل"] + ["🟢 %s" % x for x in ins] + ["🔴 %s" % x for x in outs]))
    return out


_GOAL_HEADS = ["🚨⚽ جووووووووووووول!!! ⚽🚨", "🔥🔥 جوووووووووووووووول!!! 🔥🔥", "⚽🎉 جووووووووووووول يا جدعاااان!!! 🎉⚽",
               "🤩⚽ جووووووووووووووووول!!! ⚽🤩", "💥⚽ جوووووووووووول!!! ⚽💥", "🙌🔥 جووووووووووووول رهيييييب!!! 🔥🙌"]


def _goal_photo_code(name):
    """كود صورة المسجّل من FPL (بالاسم الكامل أو اللقب)، أو None."""
    import unicodedata
    bs = fpl_cache.get("bs")
    if not bs or not name:
        return None
    nz = lambda x: "".join(c for c in unicodedata.normalize("NFKD", x or "") if not unicodedata.combining(c)).lower().strip()
    n = nz(name)
    hit = [e for e in bs["elements"] if nz((e.get("first_name") or "") + " " + (e.get("second_name") or "")) == n]
    if not hit:
        hit = [e for e in bs["elements"] if nz(e.get("web_name")) == n.split(" ")[-1] and n.split(" ")[-1]]
    return str(hit[0]["code"]) if len(hit) == 1 else None


def send_goal(msg, scorer_en):
    """رسالة الهدف: بصورة المسجّل لو اتعرف بالظبط، وإلا نص عادي."""
    code = _goal_photo_code(scorer_en)
    if code and not _mute["on"]:
        try:
            r = send_photo(code, msg)
            if r and r.get("ok"):
                return r
        except Exception as e:
            log("صورة الهدف: %s" % e)
    return send(msg, live=True)


def fmt_event(ev, comp):
    """يحوّل حدث ESPN لرسالة عربية. يرجع None لو الحدث مش للنشر."""
    t = ((ev.get("type") or {}).get("type") or "").lower()
    minute = ((ev.get("clock") or {}).get("displayValue") or "").strip()
    m = " (%s)" % minute if minute else ""
    ps = [((p.get("athlete") or {}).get("displayName") or "") for p in (ev.get("participants") or [])]
    ps = [p for p in ps if p]
    who = ps[0] if ps else ""

    if t == "own-goal":
        who_ar = _pl_ar(who) if who else ""
        return "😱 جون عكسي! 😬\n%s يسجل في مرماه بالغلط" % who_ar
    if t.startswith("var"):
        low = (ev.get("text") or "").lower()
        if "no goal" in low or "disallowed" in low:
            return "الهدف ملغي ❌"
        if ("decision" in low and "goal" in low) or "confirmed" in low:
            return "الهدف يحتسب رسميا ✅✅✅"
        return "VAR"
    if t.startswith("penalty") and ("missed" in t or "saved" in t):
        return "❌ %s ضيّع ضربة جزاء%s\n%s" % (_pl_ar(who) if who else who, m, scoreline(comp))
    if t.startswith("goal") or t.startswith("penalty---scored") or t == "penalty---scored":
        # النادي صاحب الهدف وجنبه (هوم/أواي): من نص الحدث "X (Team)" أو من فريق المشاركين
        home, away = sides_of(comp)
        teams = [(home.get("team", {}).get("displayName", ""), team_disp(home.get("team", {}))),
                 (away.get("team", {}).get("displayName", ""), team_disp(away.get("team", {})))]
        side = None
        evtxt = ev.get("text") or ""
        pmt = re.search(r"\(([^)]+)\)", evtxt)
        club = _tk_team("(%s)" % pmt.group(1), teams) if pmt else ""
        tid = ""
        for p in (ev.get("participants") or []):
            tid = str((p.get("team") or {}).get("id") or "")
            if tid:
                break
        if tid:
            if tid == str(home.get("team", {}).get("id") or ""):
                side = 0
            elif tid == str(away.get("team", {}).get("id") or ""):
                side = 1
        if not club and side is not None:
            club = teams[side][1]
        if side is None and club:
            side = 0 if club == teams[0][1] else 1
        scorer = _pl_ar(who) if who else ""
        assist = ""
        if len(ps) > 1:
            assist = ps[1]
        else:
            am = re.search(r"[Aa]ssisted by ([^.]+)", evtxt)
            if am:
                assist = am.group(1).strip()
        # ترتيب الهدف للفريق في الماتش (الاول/التاني...) من النتيجة الحالية
        if side is not None:
            opp = teams[1 - side][1]
            try:
                nscore = int((home if side == 0 else away).get("score") or 0)
            except (TypeError, ValueError):
                nscore = 0
            ordw = {1: "الاول", 2: "التاني", 3: "التالت", 4: "الرابع", 5: "الخامس", 6: "السادس"}.get(nscore, "رقم %d" % nscore)
            _hv = _GOAL_HEADS[(nscore + len(club) + len(who) + (_tk_min(minute) or 0)) % len(_GOAL_HEADS)]
            head = "%s\n%s ضد %s · الهدف %s" % (_hv, club, opp, ordw)
        else:
            head = "🚨⚽ جووووووووووووول! ⚽🚨"
        extra = ""
        if "penalty" in t:
            extra = " (جزاء)"
        elif "free-kick" in t:
            extra = " (ضربة حرة)"
        lines = [head, "", "⚽ | %s%s%s" % (scorer, extra, (" · %s" % minute) if minute else "")]
        if assist:
            lines.append("🅰️ | %s" % _pl_ar(assist))
        lines += ["", "📊 " + scoreline(comp)]
        return "\n".join(lines)
    if t == "yellow-card":
        return "🟨 %s" % (_pl_ar(who) if who else who)
    if t == "second-yellow-card":
        return "🟥 كارت أحمر (إنذار تاني)\nيطيحكمه %s" % (_pl_ar(who) if who else who)
    if t == "red-card":
        return "🟥 كارت أحمر\nيطيحكمه %s" % (_pl_ar(who) if who else who)
    if t == "substitution":
        off = ps[1] if len(ps) > 1 else ""
        return "دخول %s%s" % (_pl_ar(who) if who else who, (" خروج " + _pl_ar(off)) if off else "")
    # kickoff / halftime / delays / end-of-match بتتغطى من رسائل الحالة
    return None


# ======================= v50-bi: لايف من FPL نفسه (بديل لما ESPN يتقطع من السيرفر) =======================
_FL = {"t": 0, "all": []}


def _espn_alive():
    """ESPN بيرد فعلًا؟ لو أي ماتش اتسحب منه في آخر 5 دقايق يبقى هو المصدر والبديل مقفول (منع التكرار)."""
    now = time.time()
    for v in (state.get("matches") or {}).values():
        if not v.get("done") and v.get("espn_t") and now - v["espn_t"] < 300:
            return True
    return False


def _fl_ko(f):
    try:
        return datetime.fromisoformat((f.get("kickoff_time") or "").replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def _fl_rows(f, ident, side):
    for s_ in (f.get("stats") or []):
        if s_.get("identifier") == ident:
            return list(s_.get(side) or [])
    return []


def _fl_live_fixtures():
    """ماتشات النافذة الحالية من FPL نفسه (نفس المصدر اللي بينزّل الكروت)."""
    now = time.time()
    if not _FL["all"] or now - _FL["t"] > 600:
        d = http_get_json(FPL + "fixtures/", tries=1) or []
        if d:
            _FL["all"], _FL["t"] = d, now
    gws = []
    for f in _FL["all"]:
        k = _fl_ko(f)
        if k is None or not (now - 4 * 3600 <= k <= now + 2 * 3600):
            continue
        ev = f.get("event")
        if ev and ev not in gws:
            gws.append(ev)
    out = []
    for gw in gws:
        d = _cached(("fl_live", gw), 20, lambda gw=gw: http_get_json(FPL + "fixtures/?event=%d" % gw, tries=1) or [])
        for f in (d or []):
            k = _fl_ko(f)
            if k is None or not (now - 4 * 3600 <= k <= now + 2 * 3600):
                continue
            out.append(f)
    return out


def _fl_name(elems, eid):
    el = elems.get(eid) or {}
    try:
        return _name_ar(el) if el.get("web_name") else "؟"
    except Exception:
        return el.get("web_name") or "؟"


def _fl_tick(f, bs, elems):
    """ماتش واحد من فيد FPL: بداية/نهاية + أهداف + كروت. أول مرة بيشوفه بيسجّل بصمت (منع التكرار)."""
    key = str(f.get("id"))
    fl = state.setdefault("fl_ev", {})
    h, a = f.get("team_h_score"), f.get("team_a_score")
    started = bool(f.get("started"))
    fin = bool(f.get("finished_provisional") or f.get("finished"))
    phase = "post" if fin else ("in" if started else "pre")
    hn, an = _tn(bs, f.get("team_h")), _tn(bs, f.get("team_a"))
    st = fl.get(key)
    if st is None:
        st = fl[key] = {"seed": False, "phase": phase, "sc": [0, 0], "g": {}, "og": {}, "y": {}, "r": {}}
    if not st.get("seed"):
        st["seed"] = True
        st["phase"] = phase
        st["sc"] = [int(h or 0), int(a or 0)]
        for tag, ident in (("g", "goals_scored"), ("og", "own_goals"), ("y", "yellow_cards"), ("r", "red_cards")):
            d = {}
            for side in ("h", "a"):
                for row in _fl_rows(f, ident, side):
                    d["%s|%s" % (side, row.get("element"))] = int(row.get("value") or 0)
            st[tag] = d
        save_state()
        return
    if phase != st.get("phase"):
        if phase == "in" and st.get("phase") == "pre":
            send("🟢 بداية المباراة\n%s × %s" % (hn, an))
        elif phase == "post" and st.get("phase") in ("in", "pre"):
            send("🏁 نهاية المباراة\n%s %s - %s %s" % (hn, int(h or 0), int(a or 0), an))
        st["phase"] = phase
    sc = list(st.get("sc") or [0, 0])
    events = []
    for i, side in enumerate(("h", "a")):
        for row in _fl_rows(f, "goals_scored", side):
            k = "%s|%s" % (side, row.get("element"))
            n, prev = int(row.get("value") or 0), int(st["g"].get(k, 0))
            if n > prev:
                st["g"][k] = n
                events += [("goal", i, row.get("element"))] * (n - prev)
        for row in _fl_rows(f, "own_goals", side):
            k = "%s|%s" % (side, row.get("element"))
            n, prev = int(row.get("value") or 0), int(st["og"].get(k, 0))
            if n > prev:
                st["og"][k] = n
                events += [("own", i, row.get("element"))] * (n - prev)
    for kind, i, eid in events:
        side_score = (1 - i) if kind == "own" else i          # الجون العكسي بيتحسب للخصم
        sc[side_score] += 1
        nm = _fl_name(elems, eid)
        if kind == "own":
            send("😱 جون عكسي! 😬\n%s يسجل في مرماه بالغلط\n\n📊 %s %d - %d %s" % (nm, hn, sc[0], sc[1], an), live=True)
        else:
            head = _GOAL_HEADS[(len(nm) + sc[0] + sc[1]) % len(_GOAL_HEADS)]
            send("\n".join([head, "", "⚽ | %s" % nm, "", "📊 %s %d - %d %s" % (hn, sc[0], sc[1], an)]), live=True)
    if h is not None and a is not None:
        sc = [int(h), int(a)]
    st["sc"] = sc
    for tag, ident in (("y", "yellow_cards"), ("r", "red_cards")):
        for side in ("h", "a"):
            for row in _fl_rows(f, ident, side):
                k = "%s|%s" % (side, row.get("element"))
                n, prev = int(row.get("value") or 0), int(st[tag].get(k, 0))
                if n <= prev:
                    continue
                st[tag][k] = n
                nm = _fl_name(elems, row.get("element"))
                for _ in range(n - prev):
                    send(("🟨 %s" % nm) if tag == "y" else ("🟥 كارت أحمر\nيطيحكمه %s" % nm), live=True)
    save_state()


# ---- 365Scores: أهداف + كروت + تبديلات + دقايق + استراحة (بديل كامل لو ESPN محجوب) ----
_S365_DAY = {"t": 0, "games": []}


def _s365_day_games():
    now = time.time()
    if now - _S365_DAY["t"] < 300 and _S365_DAY["games"]:
        return _S365_DAY["games"]
    gs = []
    for back in (0, 1):                      # النهارده وأمبارح: ماتش بدأ قبل نص الليل وخلص بعده
        d0 = (datetime.now(CAIRO) - timedelta(days=back)).strftime("%d/%m/%Y")
        u = S365 + "games/?appTypeId=5&langId=1&timezoneName=Africa/Cairo&userCountryId=21&sports=1&startDate=%s&endDate=%s" % (d0, d0)
        try:
            d = http_get_json(u, tries=1) or {}
        except Exception as e:
            log("365 قايمة اليوم: %s" % e)
            d = {}
        gs += (d.get("games") or [])
    if gs:
        _S365_DAY["games"], _S365_DAY["t"] = gs, now
    return _S365_DAY["games"]


def _nm_key(x):
    x = re.sub(r"[^a-z ]", " ", (x or "").lower())
    return " ".join(x.split())


_S365_ALIAS = {"spurs": "tottenham", "man city": "manchester city", "man utd": "manchester united",
               "nott m forest": "nottingham forest", "newcastle": "newcastle", "wolves": "wolverhampton",
               "coventry city": "coventry", "hull city": "hull", "leeds": "leeds", "brighton": "brighton"}


def _s365_team_match(a365, afpl):
    a = _S365_ALIAS.get(_nm_key(afpl), _nm_key(afpl))
    b = _nm_key(a365)
    if not a or not b:
        return False
    return a == b or a in b or b in a


def _s365_find(home_en, away_en):
    """بيلاقي ماتش 365 لنفس الفريقين: مطابقة اسم مباشرة، وإلا تشابه أسماء عالي (ومش بنخمّن لو التشابه ضعيف)."""
    games = _s365_day_games()
    for g in games:
        h = ((g.get("homeCompetitor") or {}).get("name") or "")
        a = ((g.get("awayCompetitor") or {}).get("name") or "")
        if (_s365_team_match(h, home_en) and _s365_team_match(a, away_en)) or (_s365_team_match(h, away_en) and _s365_team_match(a, home_en)):
            return g
    import difflib
    want, want_flip = _nm_key(home_en) + "|" + _nm_key(away_en), _nm_key(away_en) + "|" + _nm_key(home_en)
    best, best_sc = None, 0.0
    for g in games:
        got = _nm_key((g.get("homeCompetitor") or {}).get("name")) + "|" + _nm_key((g.get("awayCompetitor") or {}).get("name"))
        sc = max(difflib.SequenceMatcher(None, got, want).ratio(), difflib.SequenceMatcher(None, got, want_flip).ratio())
        if sc > best_sc:
            best, best_sc = g, sc
    return best if best_sc >= 0.82 else None


def _s365_game(gid):
    u = S365 + "game/?appTypeId=5&langId=1&timezoneName=Africa/Cairo&userCountryId=21&gameId=%s&matchupId=&topBookmaker=14" % gid
    try:
        d = http_get_json(u, tries=1) or {}
    except Exception:
        return None
    return d.get("game")


def _s365_phase(g):
    t = ((g.get("statusText") or "") + " " + (g.get("shortStatusText") or "")).lower()
    if "ended" in t or "after penalties" in t or "after extra time" in t or "postponed" in t or "cancel" in t or "abandon" in t:
        return "post"
    if "half time" in t or "halftime" in t or "half-time" in t:
        return "ht"
    if "1st half" in t or "2nd half" in t or "live" in t or "extra time" in t or "penalt" in t:
        return "in"
    return "pre"


def _s365_tick(f, bs, elems, g):
    """ماتش واحد من 365: بداية/استراحة/نهاية + أهداف + كروت + تبديلات (بالدقيقة). أول مرة بيسجّل بصمت."""
    key = str(f.get("id"))
    store = state.setdefault("s365_ev", {})
    hc, ac = g.get("homeCompetitor") or {}, g.get("awayCompetitor") or {}
    fh = next((t["name"] for t in bs["teams"] if t["id"] == f.get("team_h")), "")
    fa = next((t["name"] for t in bs["teams"] if t["id"] == f.get("team_a")), "")
    flip = bool(fh and fa and _s365_team_match(hc.get("name", ""), fa) and not _s365_team_match(hc.get("name", ""), fh))
    hn, an = _tn(bs, f.get("team_h")), _tn(bs, f.get("team_a"))
    try:
        sc = [int(float(hc.get("score") or 0)), int(float(ac.get("score") or 0))]
    except (TypeError, ValueError):
        sc = [0, 0]
    if flip:
        sc = [sc[1], sc[0]]
    cid_side = {hc.get("id"): (1 if flip else 0), ac.get("id"): (0 if flip else 1)}
    members = {m.get("id"): m.get("name", "") for m in (g.get("members") or []) if isinstance(m, dict)}
    evs = sorted((g.get("events") or []), key=lambda x: (x.get("order") or 0))
    phase = _s365_phase(g)
    st = store.get(key)
    if st is None:
        st = store[key] = {"seed": False, "phase": phase, "seen": [], "sc": sc}
    if not st.get("seed"):
        st["seed"] = True
        st["phase"] = phase
        st["sc"] = sc
        st["seen"] = ["%s|%s|%s" % (e.get("order"), (e.get("eventType") or {}).get("name"), e.get("playerId")) for e in evs]
        save_state()
        return
    prev = st.get("phase")
    if phase != prev:
        if phase == "in" and prev == "pre":
            send("🟢 بداية المباراة\n%s × %s" % (hn, an))
        elif phase == "ht":
            send("نهاية الشوط الأول\n%s %d - %d %s" % (hn, sc[0], sc[1], an))
        elif phase == "in" and prev == "ht":
            send("بداية الشوط الثاني")
        elif phase == "post":
            send("🏁 نهاية المباراة\n%s %d - %d %s" % (hn, sc[0], sc[1], an))
            st["ft_t"] = time.time()
        st["phase"] = phase
    run = list(st.get("sc") or sc)
    subs_ = {}
    for e in evs:
        k = "%s|%s|%s" % (e.get("order"), (e.get("eventType") or {}).get("name"), e.get("playerId"))
        if k in st["seen"]:
            continue
        st["seen"].append(k)
        nmv = ((e.get("eventType") or {}).get("name") or "").lower()
        side = cid_side.get(e.get("competitorId"))
        if side is None:
            continue
        dv = (e.get("gameTimeDisplay") or "").strip()
        who_en = members.get(e.get("playerId"), "")
        who = _pl_ar(who_en) if who_en else "؟"
        ex = e.get("extraPlayers") or []
        if "goal" in nmv and "disallow" not in nmv:
            own = "own" in nmv
            sd = (1 - side) if own else side
            run[sd] += 1
            club, opp = (hn, an) if side == 0 else (an, hn)
            extra = " (جزاء)" if "pen" in nmv else ""
            if own:
                send("😱 جون عكسي! 😬\n%s يسجل في مرماه بالغلط%s\n\n📊 %s %d - %d %s" % (who, (" · " + dv) if dv else "", hn, run[0], run[1], an), live=True)
            else:
                nfor = run[sd]
                ordw = {1: "الاول", 2: "التاني", 3: "التالت", 4: "الرابع", 5: "الخامس", 6: "السادس"}.get(nfor, "رقم %d" % nfor)
                head = _GOAL_HEADS[(len(who) + run[0] + run[1]) % len(_GOAL_HEADS)]
                send("\n".join([head, "%s ضد %s · الهدف %s" % (club, opp, ordw), "",
                                 "⚽ | %s%s%s" % (who, extra, (" · " + dv) if dv else ""), "",
                                 "📊 %s %d - %d %s" % (hn, run[0], run[1], an)]), live=True)
            continue
        if "substitution" in nmv:
            out_en = members.get(ex[0], "") if ex else ""
            club = hn if side == 0 else an
            subs_[club] = subs_.get(club, ([], []))
            subs_[club][0].append(who or "؟")
            subs_[club][1].append(_pl_ar(out_en) if out_en else "؟")
            continue
        if "yellow" in nmv and "red" in nmv:
            send("🟥 كارت أحمر (إنذار تاني)\nيطيحكمه %s" % who, live=True)
        elif "red" in nmv:
            send("🟥 كارت أحمر\nيطيحكمه %s" % who, live=True)
        elif "yellow" in nmv:
            send("🟨 %s" % who, live=True)
    for club, (ins_, outs_) in subs_.items():        # تبديلات اللحظة الواحدة: رسالة لكل فريق زي ESPN
        send("\n".join(["تبديل %s" % club] + ["🟢 %s" % x for x in ins_] + ["🔴 %s" % x for x in outs_]), live=True)
    st["sc"] = sc
    save_state()


def poll_fallback_live():
    """بديل اللايف لما ESPN يقع: 365Scores الأول (أهداف/كروت/تبديلات/دقايق/استراحة)، ولو مش متاح فيد FPL (أهداف وكروت)."""
    if _espn_alive():
        return
    bs = fpl_cache.get("bs") or fpl_bootstrap()
    if not bs:
        return
    elems = {e["id"]: e for e in (bs.get("elements") or [])}
    now = time.time()
    gids = state.setdefault("s365_gid", {})
    for f in _fl_live_fixtures():
        try:
            ko = _fl_ko(f)
            live_now = bool(f.get("started") or f.get("finished_provisional"))
            if not live_now and not (ko and now >= ko - 300):
                _fl_tick(f, bs, elems)          # لسه بدري: تسجيل بصمت من الفيد الرخيص، مفيش سحب لماتش 365
                continue
            key = str(f.get("id"))
            _st_ = (state.get("s365_ev") or {}).get(key) or {}
            if f.get("finished_provisional") and _st_.get("phase") == "post" and now - _st_.get("ft_t", 0) > 900:
                continue                        # الماتش خلص من ربع ساعة: مفيش داعي نسحب تاني
            gid = gids.get(key)
            if not gid:
                fh = next((t["name"] for t in bs["teams"] if t["id"] == f.get("team_h")), "")
                fa = next((t["name"] for t in bs["teams"] if t["id"] == f.get("team_a")), "")
                g0 = _s365_find(fh, fa) if (fh and fa) else None
                gid = (g0 or {}).get("id")
                if gid:
                    gids[key] = gid
            g2 = _s365_game(gid) if gid else None
            if g2:
                _s365_tick(f, bs, elems, g2)
            else:
                _fl_tick(f, bs, elems)
        except Exception as e:
            log("بديل اللايف %s: %s" % (f.get("id"), e))
    for nm_, lim in (("fl_ev", 40), ("s365_ev", 40)):
        d_ = state.get(nm_) or {}
        if len(d_) > lim:
            for k_ in list(d_.keys())[:-lim]:
                d_.pop(k_, None)


# ----------------------- اكتشاف ماتشات النهارده -----------------------

def discover():
    """يدور في الدوريات المختارة عن ماتشات النهارده (بتوقيت القاهرة)."""
    today = cairo_day()
    found = 0
    for slug in LEAGUES:
        try:
            d, _src = _espn_get("%s/scoreboard?dates=%s" % (slug, today.replace("-", "")))
        except Exception as e:
            log("مشكلة في جلب %s: %s" % (slug, e))
            continue
        if not d:
            log("مشكلة في جلب %s: مفيش رد من ESPN ولا من الريلاي" % slug)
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



# ----------------------- متابعة الماتش لايف: رسالة كل ~دقيقتين (نص عربي، من ESPN) -----------------------
TICK_SEC = 420         # رسالة الحالة (استحواذ/ضغط/هدوء) كل 18 دقيقة تقريبًا لكل ماتش؛ اللحظات بتنزل فورًا برسائل لوحدها
TICK_GLOBAL_GAP = 4     # أقل فاصل بين أي رسالتين متابعة (ثواني) لحماية حد تليجرام
_tick_last = {"t": 0}
_PL_AR_CACHE = {}


def _pl_ar(name):
    """اسم لاعب من تعليق ESPN -> عربي: لو لاعب فانتازي معروف ناخد اسمه من القاموس، وإلا نطق تقريبي."""
    import unicodedata
    if name in _PL_AR_CACHE:
        return _PL_AR_CACHE[name]
    norm = lambda x: "".join(c for c in unicodedata.normalize("NFKD", x or "") if not unicodedata.combining(c)).lower().strip()
    res = None
    bs = fpl_cache.get("bs")
    if bs:
        n = norm(name)
        hit = [e for e in bs["elements"] if norm((e.get("first_name") or "") + " " + (e.get("second_name") or "")) == n]
        if not hit:
            last = n.split(" ")[-1]
            hit = [e for e in bs["elements"] if norm(e["web_name"]) in (n, last)]
            if len(hit) > 1:
                hit = []
        if hit:
            res = _name_ar(hit[0])
    res = res or name                 # مش لاعيب فانتازي معروف: يفضل باسمه الإنجليزي زي ما هو (ممنوع تخمين)
    _PL_AR_CACHE[name] = res
    return res


def _tk_min(txt):
    m = re.match(r"\s*(\d+)(?:'?\s*\+\s*(\d+))?", txt or "")
    return (int(m.group(1)) + (int(m.group(2)) if m.group(2) else 0)) if m else None


def _tk_team(text, teams):
    """teams = [(اسم ESPN، اسم عربي)]; بيرجع الاسم العربي للفريق المذكور بين قوسين أو بعد 'Corner,' / 'Offside,'."""
    for en, ar in teams:
        if en and en.lower() in text.lower():
            return ar
    return ""


def _tk_line(kind, text, teams, score=None):
    pm = re.search(r"(?:\.\s+|^)([A-Z][^.()]*?)\s*\(([^)]+)\)", text)
    team = _tk_team(text, teams)
    who = _pl_ar(pm.group(1).split(". ")[-1].strip()) if pm else ""
    lowt = (text or "").lower()
    am = re.search(r"[Aa]ssisted by ([^.]+)", text or "")
    assist = _pl_ar(am.group(1).strip()) if am else ""
    # الفار: بوستات قصيرة لوحدها ("VAR" وقت المراجعة، تأكيد/إلغاء بعدها)
    if "no goal" in lowt or "disallowed" in lowt:
        return "الهدف ملغي ❌"
    if "confirmed following var" in lowt or "var decision: goal" in lowt:
        return "الهدف يحتسب رسميا ✅✅✅"
    if kind.upper().startswith("VAR") or "var check" in lowt or "var review" in lowt:
        return "VAR"
    if kind == "Goal" or kind.startswith("Own Goal"):
        return None                                 # الأهداف بتتنشر من قناة الأحداث الرئيسية
    if "penalty" in lowt and not any(w in lowt for w in ("goal!", "saved", "misses", "missed", "scored", "converts", "shootout")) \
            and any(w in lowt for w in ("awarded", "conceded", "wins a penalty", "penalty ", "draws a foul in the penalty")):
        bene = ""
        if "conceded" in lowt and len(teams) == 2:
            conc = _tk_team(text, teams)
            bene = next((ar for en, ar in teams if ar and ar != conc), "")
        else:
            bene = team
        return ("ضربة جزاء لـ%s 🚨" % bene) if bene else "ضربة جزاء 🚨"
    if kind in ("Shot Off Target", "Shot On Target", "Shot Blocked", "Shot Hit Woodwork"):
        if not who:
            return None
        lines = ["هجمة %s" % team if team else "هجمة خطيرة"]
        big = any(w in lowt for w in ("centre of the box", "center of the box", "six yard", "very close range", "header from the centre"))
        if kind in ("Shot Off Target", "Shot Blocked") and not big:
            return None            # v56: فرص كبيرة بس (على المرمى / القائم / من جوه الصندوق من قريب)
        if big and score and team and kind != "Shot Blocked":
            try:
                side = 0 if teams[0][1] == team else 1
                diff = int(score[side]) - int(score[1 - side])
                ph = {-1: "يضيع التعادل", 0: "يضيع التقدم", 1: "يضيع الهدف الثاني"}.get(diff, "يضيع تقليص الفارق" if diff < -1 else "يضيع هدف جديد")
                lines.insert(0, "%s %s ل%s" % (who, ph, team))
            except (ValueError, TypeError, IndexError):
                pass
        if kind == "Shot On Target" and "saved" in lowt:
            lines.append("كان هيجيبها %s" % who)
            if assist:
                lines.append("كانت أسيست %s" % assist)
            lines.append("الحارس ينقذها")
        elif kind == "Shot Blocked":
            lines.append("كان هيجيبها %s" % who)
            if assist:
                lines.append("كانت أسيست %s" % assist)
            lines.append("الدفاع يتصدى لها")
        elif kind == "Shot Hit Woodwork":
            lines.append("كان هيجيبها %s" % who)
            if assist:
                lines.append("كانت أسيست %s" % assist)
            lines.append("ارتطمت بالقائم")
        else:
            lines.append("كان هيجيبها %s" % who)
            if assist:
                lines.append("كانت أسيست %s" % assist)
            if "over the bar" in lowt or "high and wide" in lowt or "too high" in lowt or "just a bit too high" in lowt or "high" in lowt:
                lines.append("مرت فوق العارضة")
            elif "crossbar" in lowt or "bar" in lowt.split("woodwork")[0] and "hits the bar" in lowt:
                lines.append("ارتطمت بالعارضة")
            elif "post" in lowt:
                lines.append("ارتطمت بالقائم")
            elif "wide" in lowt or "misses" in lowt or "close" in lowt:
                lines.append("عدت من جنب المرمى")
        return "\n".join(lines)
    return None            # v56: من غير ركنيات ولا تسلل ولا لمسات يد: الأحداث المهمة بس


def _tk_shot_dup(info, kind, ln, mn):
    """تسديدة واحدة = رسالة واحدة: نفس اللاعب + نفس نوع التسديدة + الدقيقة (هامش LIVE_EVT_WIN) مهما كان المسار أو صياغة النص."""
    if not str(kind or "").startswith("Shot"):
        return False
    who = ""
    m = re.search(r"كان هيجيبها ([^\n]+)", ln or "")
    if m:
        who = m.group(1).strip()
    if not who:
        m = re.search(r"^([^\n]+?)\s+يضيع", ln or "")
        if m:
            who = m.group(1).strip()
    return _live_evt_dup(info, "shot:" + str(kind), who, mn)


import queue as _queue
_TKQ = _queue.Queue()
_TK_WORKER = {"t": None}
TK_STALE_SEC = 150       # رسالة متابعة اتأخرت أكتر من كده في الطابور بتتشال (أحسن من إنها تنزل متأخرة)
TK_MIN_GAP = 3.0         # حد تليجرام للجروب حوالي 20 رسالة في الدقيقة


def _tk_worker():
    last = 0.0
    while True:
        t0, msg = _TKQ.get()
        if time.time() - t0 > TK_STALE_SEC:
            log("متابعة لايف: رسالة قديمة اتشالت من الطابور")
            continue
        dt = time.time() - last
        if dt < TK_MIN_GAP:
            time.sleep(TK_MIN_GAP - dt)
        last = time.time()
        for m_ in (msg if isinstance(msg, list) else [msg]):
            try:
                send(m_, live=True)
            except Exception as e:
                log("متابعة لايف (إرسال): %s" % e)


def _tk_send(msg):
    """رسائل المتابعة بتدخل طابور وخيط إرسال لوحده: ماتحجزش متابعة باقي الماتشات، والأهداف والكروت والإنذارات بتتبعت فورًا من غير ما تستنى فيه (القفل العالمي بس)."""
    if _TK_WORKER["t"] is None or not _TK_WORKER["t"].is_alive():
        _TK_WORKER["t"] = threading.Thread(target=_tk_worker, daemon=True)
        _TK_WORKER["t"].start()
    _TKQ.put((time.time(), msg))


def ticker(eid, info, s, comp, home, away, phase):
    """كل لحظة (فرصة/تسديدة/ركنية/تسلل...) رسالة قصيرة لوحدها فور ظهورها، بالترتيب الزمني. الأخطاء بتتجمّع. ورسالة حالة (استحواذ/ضغط/هدوء) لوحدها كل TICK_SEC."""
    if phase not in ("in1", "in2"):
        return
    tk = info.setdefault("tk", {"n": 0, "t": 0, "snap": [], "fouls": 0})
    if tk.get("boot") != _BOOT_T:
        # بل (6 ديسمبر): نسخة الجيست بتبقى متأخرة لحد 90 ثانية، فأي إعادة تشغيل كانت بترجّع آخر حدث "جديد" فينزل تاني.
        # بعد أي تشغيل جديد بنرمي الحارس القديم ونزرع من الأحداث الحالية: مفيش إعادة نشر، والجديد بس هو اللي بينزل.
        tk = {"n": 0, "t": 0, "snap": [], "fouls": 0, "boot": _BOOT_T}
        info["tk"] = tk
    com = s.get("commentary") or []
    key = lambda c: "%s|%s" % ((c.get("sequence") or c.get("id") or ""), (c.get("text") or "")[:60])
    if not tk.get("init"):
        tk["init"] = True
        tk["seen"] = [key(c) for c in com][-400:]
        tk["t"] = time.time() - TICK_SEC + 30            # أول رسالة حالة بعد حوالي 30 ثانية من المتابعة
        return
    now = time.time()
    seen = set(tk["seen"])
    teams = [(home.get("team", {}).get("displayName", ""), team_disp(home.get("team", {}))), (away.get("team", {}).get("displayName", ""), team_disp(away.get("team", {})))]
    cur = _tk_min(((comp.get("status") or {}).get("displayClock") or ""))
    newc = []
    for c in com:                                        # ESPN بيرجّع الأحدث الأول
        k_ = key(c)
        if k_ in seen:
            continue
        seen.add(k_)
        kind = ((c.get("play") or {}).get("type") or {}).get("text") or ""
        dv = (((c.get("time") or {}).get("displayValue")) or "").strip()
        mn = _tk_min(dv)
        if kind == "Foul" and "penalty" not in (c.get("text") or "").lower():
            tk["fouls"] = tk.get("fouls", 0) + 1
            ftx = c.get("text") or ""
            continue
        ln = _tk_line(kind, c.get("text") or "", teams, (home.get("score"), away.get("score")))
        if ln:
            if _tk_shot_dup(info, kind, ln, mn):
                continue
            newc.append((mn if mn is not None else (cur or 0), dv or ("%d'" % (mn or cur or 0)), kind, ln))
    tk["seen"] = list(seen)[-400:]
    # بالترتيب الزمني، ولو نزل backlog كبير (ريستارت مثلًا) نبعت آخر 6 لحظات بس
    newc.sort(key=lambda x: x[0])
    if len(newc) > 6:
        newc = newc[-6:]
    hist = tk.setdefault("hist", [])
    for mn, dv, kind, ln in newc:
        side = 0 if (teams[0][1] and teams[0][1] in ln) else 1 if (teams[1][1] and teams[1][1] in ln) else -1
        hist.append([mn, kind, side])
        if "الهدف ملغي" in ln:
            if time.time() - info.get("cancel_t", 0) < 150:
                continue
            info["cancel_t"] = time.time()
        if ln.startswith("ضربة جزاء"):
            if _live_evt_dup(info, "pen", ln.split("لـ")[-1], mn):
                continue
        elif ln.strip() == "VAR":
            if _live_evt_dup(info, "var", "", mn):
                continue
        elif ("الهدف ملغي" in ln) or ("الهدف يحتسب" in ln):
            if _live_evt_dup(info, "vargoal", "", mn):
                continue
        parts = [x for x in ln.split("\n") if x.strip()]
        parts[0] = "%s · %s" % (dv, parts[0])
        _tk_send(parts if len(parts) > 1 else parts[0])         # كل سطر رسالة لوحده، ورا بعض بفاصل ~1 ثانية
    tk["hist"] = hist = hist[-60:]
    # "ضغط من X": 3 تسديدات/ركنيات أو أكتر لفريق في آخر 5 دقايق وأكتر من التاني بـ2، مرة كل 8 دقايق لكل فريق
    if cur is not None and newc:
        prs = tk.setdefault("pr", {})
        r5 = [h for h in hist if 0 <= cur - h[0] <= 5 and h[1] != "Offside"]
        c5 = [sum(1 for h in r5 if h[2] == i) for i in (0, 1)]
        for i in (0, 1):
            if c5[i] >= 3 and c5[i] - c5[1 - i] >= 2 and cur - prs.get(str(i), -99) >= 8 and teams[i][1]:
                prs[str(i)] = cur
                pass               # v56: من غير رسائل "ضغط من"
    # رسالة الحالة كل TICK_SEC
    if now - tk["t"] < TICK_SEC:
        return
    stats = {}
    for tb in (s.get("boxscore") or {}).get("teams", []):
        stats[tb.get("homeAway") or ""] = {x["name"]: x.get("displayValue") for x in tb.get("statistics", [])}
    def fv(side, name):
        try:
            return float((stats.get(side) or {}).get(name) or 0)
        except ValueError:
            return 0.0
    ph, pa = fv("home", "possessionPct"), fv("away", "possessionPct")
    tp = (fv("home", "totalPasses"), fv("away", "totalPasses"))
    snap = tk.setdefault("snap", [])
    snap.append([now, tp[0], tp[1]])
    tk["snap"] = snap = [x for x in snap if now - x[0] < 900]
    old = next((x for x in snap if now - x[0] >= 360), None)
    recent = None
    if old and (tp[0] - old[1] + tp[1] - old[2]) >= 20:
        d0, d1 = tp[0] - old[1], tp[1] - old[2]
        recent = (round(100.0 * d0 / (d0 + d1)), round(100.0 * d1 / (d0 + d1)))
    hn, an = teams[0][1], teams[1][1]
    hs, as_ = home.get("score", "-"), away.get("score", "-")
    head = "⏱ %s' · %s %s - %s %s" % (cur if cur is not None else "؟", hn, hs, as_, an)
    body = []
    fl = tk.get("fouls", 0)
    tk["fouls"] = 0
    last10 = [h for h in hist if cur is not None and cur - h[0] <= 10 and h[1] != "Offside"]
    cnt = [sum(1 for h in last10 if h[2] == i) for i in (0, 1)]
    if recent:
        poss = "الاستحواذ آخر دقايق: %s %d%% - %d%% %s" % (hn, recent[0], recent[1], an)
    elif ph or pa:
        poss = "الاستحواذ: %s %d%% - %d%% %s" % (hn, round(ph), round(pa), an)
    else:
        poss = ""
    if cnt[0] - cnt[1] >= 2:
        press = "الضغط لـ%s (%d تسديدة/ركنية آخر 10 دقايق)" % (hn, cnt[0])
    elif cnt[1] - cnt[0] >= 2:
        press = "الضغط لـ%s (%d تسديدة/ركنية آخر 10 دقايق)" % (an, cnt[1])
    elif not last10 and cur is not None:
        shots = [h[0] for h in hist if h[1].startswith("Shot")]
        gap = cur - max(shots) if shots else cur
        press = "المباراة هادية: مفيش تسديدة من %d دقيقة" % max(gap, 1) if gap >= 4 else "اللعب متوازن"
    else:
        press = "اللعب متوازن"
    msg = "\n".join([head] + body + [x for x in (poss, press) if x])
    tk["t"] = time.time()
    tk["n"] = tk.get("n", 0) + 1
    _tk_send(msg)


def poll_match(eid, info):
    try:
        s, _src = _espn_get("%s/summary?event=%s" % (info["slug"], eid))
        _espn_log_src(_src)
    except Exception as e:
        log("مشكلة في جلب الماتش %s: %s" % (eid, e))
        return
    if not s:
        log("مشكلة في جلب الماتش %s: مفيش رد من ESPN ولا من الريلاي" % eid)
        return
    comp = comp_of(s)
    info["espn_t"] = time.time()          # ESPN رد فعلًا: يبقى هو المصدر والبديل بيقفل (منع التكرار)
    home, away = sides_of(comp)
    title = "%s × %s" % (team_disp(home.get("team", {})), team_disp(away.get("team", {})))
    lg = LEAGUES.get(info["slug"], info["slug"])
    phase = phase_of(comp)
    events = s.get("keyEvents", []) or []
    events.sort(key=lambda e: ((e.get("clock") or {}).get("value") or 0))
    if info.get("seen_boot") != _BOOT_T:
        # بل: بعد أي إعادة تشغيل منزرع الأحداث من الوضع الحالي (نسخة الجيست متأخرة ~٩٠ ثانية فكانت بتعيد آخر هدف/كارت)
        info["seen"] = [e.get("id") for e in events if e.get("id")]
        info["seen_boot"] = _BOOT_T
    _COMP[eid] = comp
    info["tm"] = {"h": {"id": str((home.get("team") or {}).get("id") or ""), "en": (home.get("team") or {}).get("displayName", ""), "ar": team_disp(home.get("team", {}))},
                  "a": {"id": str((away.get("team") or {}).get("id") or ""), "en": (away.get("team") or {}).get("displayName", ""), "ar": team_disp(away.get("team", {}))}}
    if info.get("fin_t"):
        v51_after_ft(info)
        save_state()
        return

    # أول مرة نشوف الماتش: منغرقش الجروب بالأحداث القديمة، بعت ملخص بس
    if not info["synced"]:
        info["seen"] = [e.get("id") for e in events if e.get("id")]
        info["ccs"] = [_cm_key(c) for c in (s.get("commentary") or [])]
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
            send("🟢 بداية المباراة\n%s" % title)
        elif phase == "ht":
            send("نهاية الشوط الأول\n%s" % scoreline(comp))
        elif phase == "in2" and prev == "ht":
            send("بداية الشوط الثاني")
        elif phase == "post":
            send("🏁 نهاية المباراة\n%s" % scoreline(comp))
            if any((not v.get("as")) and not v.get("res") for v in (info.get("gfp") or {}).values()):
                info["fin_t"] = time.time()          # لسه فيه أهداف أسيستها مش مؤكد من الفانتازي: نستنى ونقفل بعدين
            else:
                info["done"] = True
        info["phase"] = phase

    # تنبيه التشكيلة الرسمية
    if LINEUP_ALERT and not info["lineup"] and phase == "pre":
        ro = s.get("rosters") or []
        ok = [r for r in ro if len([p for p in (r.get("roster") or []) if p.get("starter")]) >= 7]
        if len(ok) >= 2:
            forms = " × ".join([r.get("formation") or "؟" for r in ok[:2]])
            info["lineup"] = True
            posted = False
            try:
                rh = next(r for r in ok if r.get("homeAway") == "home")
                ra = next(r for r in ok if r.get("homeAway") == "away")
                if CARDS and ensure_cards() and fpl_cache.get("bs"):
                    png = card_lineup(fpl_cache["bs"], rh, ra, (home.get("team") or {}).get("displayName", ""), (away.get("team") or {}).get("displayName", ""),
                                      kick_time_cairo(comp.get("date", "")))
                    res = send_card_png(png, "📋 تشكيلة %s" % title)
                    posted = bool(res and res.get("ok"))
            except Exception as e:
                log("كارت التشكيلة: %s" % e)
            if not posted:
                send("📋 التشكيلة الرسمية نزلت!\n%s\nالفورميشن: %s" % (title, forms))

    # بوستر التشكيلة الأصلي من النادي (لو لقيناه)؛ بنحاول لحد 40 مرة بعد ما التشكيلة تنزل
    if LINEUP_POSTER and info.get("lineup") and not info.get("poster") and info.get("ptry", 0) < 40 and phase in ("pre", "in1"):
        info["ptry"] = info.get("ptry", 0) + 1
        try:
            nm = [str((c.get("team") or {}).get("displayName") or "") for c in (home, away)]
            pr = tottenham_poster(nm)
            if pr:
                res = tg_call("sendPhoto", {"chat_id": bound_chat(), "photo": pr[0],
                                            "caption": "🖼️ بوستر التشكيلة الرسمي\n%s" % title})   # من غير كلمة المصدر ولا اسم موقع النادي (قرار كريم 4 ديسمبر)
                info["poster"] = True
                if res and res.get("ok"):
                    state["last_post"] = time.time()
                    log("🖼️ بوستر تشكيلة: " + title)
                    time.sleep(1.1)
        except Exception as e:
            log("بوستر التشكيلة: %s" % e)

    # الأحداث الجديدة
    subs = []
    for ev in events:
        evid = ev.get("id")
        if not evid or evid in info["seen"]:
            continue
        info["seen"].append(evid)
        et = ((ev.get("type") or {}).get("type") or "").lower()
        if et == "substitution":
            subs.append(ev)
            continue
        if et.startswith("goal") or et.startswith("penalty---scored"):
            _espn_goal(ev, comp, info)
            continue
        if et in ("yellow-card", "second-yellow-card", "red-card"):
            _espn_card(ev, comp, info, et)
            continue
        msg = fmt_event(ev, comp)
        if msg:
            send(msg)
    for msg in fmt_subs(subs, comp):
        send(msg)
    try:
        v51_espn_extra(info, s, comp, events)
    except Exception as e:
        log("v51 ESPN: %s" % e)
    if info.get("done") and phase == "post" and not info.get("fin_t") and any((not v.get("as")) and not v.get("res") for v in (info.get("gfp") or {}).values()):
        info["done"] = False
        info["fin_t"] = time.time()
    try:
        ticker(eid, info, s, comp, home, away, phase)
    except Exception as e:
        log("متابعة لايف: %s" % e)
    save_state()


# ======================= v51: مسار سريع للأهداف والكروت (365Scores) + أسيست الفانتازي + سيفات الحراس =======================
S365 = "https://webws.365scores.com/web/"
_GLOCK = threading.RLock()
_COMP = {}                      # eid -> آخر comp من ESPN (للأسماء والنتيجة) مش بيتحفظ في الحالة
_g365_list = {"t": 0, "games": []}


def _cm_key(c):
    return "%s|%s" % ((c.get("sequence") or c.get("id") or ""), (c.get("text") or "")[:60])


def _fzteam(a, b):
    a, b = _norm_name(a), _norm_name(b)
    if not a or not b:
        return False
    if a == b or a in b or b in a:
        return True
    st = lambda x: re.sub(r"\b(fc|afc|city|town|united|utd|club)\b", "", x).strip()
    a2, b2 = st(a), st(b)
    return len(a2) >= 3 and len(b2) >= 3 and (a2 == b2 or a2.startswith(b2) or b2.startswith(a2))


def _as_note(ar):
    d = state.setdefault("as_names", {})
    d[ar] = d.get(ar, 0) + 1


def _side_of_text(txt, tm):
    if _fzteam(txt, tm["h"]["en"]) and not _fzteam(txt, tm["a"]["en"]):
        return 0
    if _fzteam(txt, tm["a"]["en"]) and not _fzteam(txt, tm["h"]["en"]):
        return 1
    return None


def _goal_fp(ev, comp, info):
    """بصمة الهدف = النتيجة بعده (هوم-أواي): واحدة لنفس الهدف سواء جه من 365 أو ESPN."""
    tm = info.get("tm") or {}
    txt = (ev.get("text") or "") if isinstance(ev, dict) else ""
    m = re.search(r"([A-Z][\w.'\- ]*?)\s+(\d+),\s+([A-Z][\w.'\- ]*?)\s+(\d+)\.", txt)
    if m and tm:
        n1, a1, n3, a3 = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
        if _fzteam(n1, tm["h"]["en"]) and _fzteam(n3, tm["a"]["en"]):
            return "%d-%d" % (a1, a3)
        if _fzteam(n1, tm["a"]["en"]) and _fzteam(n3, tm["h"]["en"]):
            return "%d-%d" % (a3, a1)
    return "e" + str(ev.get("id") or "")


def _goal_assist_en(ev):
    ps = [((p.get("athlete") or {}).get("displayName") or "") for p in (ev.get("participants") or [])]
    ps = [p for p in ps if p]
    if len(ps) > 1:
        return ps[1]
    am = re.search(r"[Aa]ssisted by ([^.]+)", ev.get("text") or "")
    return am.group(1).strip() if am else ""


def _espn_goal(ev, comp, info):
    fp = _goal_fp(ev, comp, info)
    with _GLOCK:
        gf = info.setdefault("gfp", {})
        if fp in gf:
            return
        _ps0 = [((p.get("athlete") or {}).get("displayName") or "") for p in (ev.get("participants") or [])]
        if _live_evt_dup(info, "goal", (_ps0[0] if _ps0 else ""), _tk_min(((ev.get("clock") or {}).get("displayValue")) or "")):
            return
        comp_ = comp
        mm = re.match(r"^(\d+)-(\d+)$", fp)
        if mm:                                   # ترتيب الهدف من نتيجته هو مش من نتيجة اللحظة
            comp_ = _copy.deepcopy(comp)
            h_, a_ = sides_of(comp_)
            h_["score"], a_["score"] = mm.group(1), mm.group(2)
        msg = fmt_event(ev, comp_)
        if not msg:
            return
        ps = [((p.get("athlete") or {}).get("displayName") or "") for p in (ev.get("participants") or [])]
        asst = _goal_assist_en(ev)
        gf[fp] = {"t": time.time(), "as": bool(asst), "res": False, "src": "espn",
                  "side": (_side_of_text(re.search(r"\(([^)]+)\)", ev.get("text") or "").group(1), info["tm"]) if (info.get("tm") and re.search(r"\(([^)]+)\)", ev.get("text") or "")) else None),
                  "who": _pl_ar(ps[0]) if ps and ps[0] else ""}
        info["cancel_t"] = 0
        send_goal(msg, ps[0] if ps else "")
        if asst:
            _as_note(_pl_ar(asst))
        save_state()


def _card_seen(info, side, minute, name, kind):
    ln = (_norm_name(name).split() or [""])[-1]
    for s2, m2, n2, k2 in info.get("cfp", []):
        if k2 != kind or (s2 is not None and side is not None and s2 != side):
            continue
        dm = abs((m2 or 0) - (minute or 0))
        if dm <= 1 and (dm == 0 or not ln or not n2 or ln == n2):
            return True
    return False


def _card_add(info, side, minute, name, kind):
    info.setdefault("cfp", []).append([side, minute, (_norm_name(name).split() or [""])[-1], kind])
    info["cfp"] = info["cfp"][-40:]


LIVE_EVT_TTL = 25 * 60      # بل: نفس الحدث من مسار تاني ما ينزلش تاني
LIVE_EVT_WIN = 6            # هامش الدقايق (المسارات بتدّي دقايق مختلفة للحدث نفسه)


def _live_evt_dup(info, kind, subject="", minute=None):
    """حدث واحد = رسالة واحدة، مهما جه من keyEvents أو commentary أو 365.
    المفتاح على نوع الحدث + اللاعب/الفريق + الدقيقة (بهامش ٦ دقايق)، مش على نص الرسالة."""
    if not isinstance(info, dict):
        return False
    now = time.time()
    lst = info.setdefault("levt", [])
    info["levt"] = lst = [x for x in lst if now - x[3] < LIVE_EVT_TTL]
    subj = _fp_norm(_norm_name(subject or "")).lower()
    for k2, s2, m2, _t in lst:
        if k2 != kind:
            continue
        if subj and s2 and not (subj in s2 or s2 in subj):
            continue
        if minute is not None and m2 is not None and abs(int(minute) - int(m2)) > LIVE_EVT_WIN:
            continue
        return True
    lst.append([kind, subj, None if minute is None else int(minute), now])
    return False


def _post_card(info, comp, side, minute, name, kind, dv):
    """كارت: مرة واحدة بس مهما جه من 365 أو ESPN (keyEvents أو commentary)."""
    with _GLOCK:
        if _card_seen(info, side, minute, name, kind) or _live_evt_dup(info, "card:" + kind, name, minute):
            _card_add(info, side, minute, name, kind)
            return False
        _card_add(info, side, minute, name, kind)
        et = {"y": "yellow-card", "yy": "second-yellow-card", "r": "red-card"}[kind]
        ev = {"type": {"type": et}, "clock": {"displayValue": dv}, "text": "", "participants": [{"athlete": {"displayName": name}}]}
        msg = fmt_event(ev, comp)
        if msg:
            send(msg, live=True)
            save_state()
        return True


def _espn_card(ev, comp, info, et):
    tm = info.get("tm") or {}
    tid = str(((ev.get("team") or {}).get("id")) or "")
    side = 0 if tid and tid == (tm.get("h") or {}).get("id") else 1 if tid and tid == (tm.get("a") or {}).get("id") else None
    ps = [((p.get("athlete") or {}).get("displayName") or "") for p in (ev.get("participants") or [])]
    dv = ((ev.get("clock") or {}).get("displayValue") or "").strip()
    kind = {"yellow-card": "y", "second-yellow-card": "yy", "red-card": "r"}[et]
    _post_card(info, comp, side, _tk_min(dv) or 0, ps[0] if ps else "", kind, dv)


def v51_espn_extra(info, s, comp, events):
    """(1) كروت من commentary ESPN (أسرع من keyEvents). (2) أسيست متأخر لهدف اتنشر من غير أسيست."""
    tm = info.get("tm") or {}
    if info.get("ccs_boot") != _BOOT_T:
        # بل: نفس مشكلة الجيست المتأخر للكروت: بنزرع من الأحداث الحالية من غير نشر أي كارت قديم
        info["ccs"] = [_cm_key(c) for c in (s.get("commentary") or [])]
        info["ccs_boot"] = _BOOT_T
    seen = set(info.setdefault("ccs", []))
    for c in (s.get("commentary") or []):
        k = _cm_key(c)
        if k in seen:
            continue
        seen.add(k)
        m = re.search(r"^(.*?)\s*\(([^)]+)\)\s+is shown the (second yellow|yellow|red) card", c.get("text") or "")
        if not m or not tm:
            continue
        kind = {"yellow": "y", "second yellow": "yy", "red": "r"}[m.group(3)]
        dv = (((c.get("time") or {}).get("displayValue")) or "").strip()
        _post_card(info, comp, _side_of_text(m.group(2), tm), _tk_min(dv) or 0, m.group(1).strip(), kind, dv)
    info["ccs"] = list(seen)[-500:]
    gf = info.get("gfp") or {}
    for ev in events:
        et = ((ev.get("type") or {}).get("type") or "").lower()
        if not (et.startswith("goal") or et.startswith("penalty---scored")):
            continue
        ent = gf.get(_goal_fp(ev, comp, info))
        if ent and not ent.get("as"):
            asst = _goal_assist_en(ev)
            if asst:
                with _GLOCK:
                    if not ent.get("as"):
                        ent["as"] = True
                        _as_note(_pl_ar(asst))
                        send("🅰️ | %s" % _pl_ar(asst), live=True)
                        save_state()


def v51_after_ft(info):
    """بعد النهاية: الأهداف اللي الفانتازي ما أكدش ليها أسيست بعد ~5 دقايق بتتعلّم 'بدون أسيست'."""
    if time.time() - info["fin_t"] < 300:
        return
    with _GLOCK:
        for fp, ent in (info.get("gfp") or {}).items():
            if not ent.get("as") and not ent.get("res"):
                ent["res"] = True
                send("⚽ | %s\n🅰️ | بدون أسيست" % (ent.get("who") or "؟"), live=True)
        info["done"] = True
        info["fin_t"] = 0


def _g365_games():
    if time.time() - _g365_list["t"] < 40:
        return _g365_list["games"]
    u = S365 + "games/allscores/?appTypeId=5&langId=1&timezoneName=Africa/Cairo&userCountryId=21&sports=1&onlyLiveGames=true"
    try:
        d = http_get_json(u, tries=1) or {}
    except Exception as e:
        log("365 قايمة: %s" % e)
        d = {}
    _g365_list["t"] = time.time()
    _g365_list["games"] = d.get("games") or []
    return _g365_list["games"]


def poll_fast365(eid, info):
    tm = info.get("tm")
    comp = _COMP.get(eid)
    if not tm or not comp or info.get("done") or info.get("phase") not in ("in1", "in2", "ht"):
        return
    gid = info.get("g365")
    if not gid:
        if time.time() - info.get("g365_try", 0) < 40:
            return
        info["g365_try"] = time.time()
        for g in _g365_games():
            h, a = (g.get("homeCompetitor") or {}).get("name", ""), (g.get("awayCompetitor") or {}).get("name", "")
            if (_fzteam(h, tm["h"]["en"]) and _fzteam(a, tm["a"]["en"])) or (_fzteam(h, tm["a"]["en"]) and _fzteam(a, tm["h"]["en"])):
                info["g365"] = gid = g.get("id")
                break
        if not gid:
            return
    try:
        d = http_get_json(S365 + "game/?appTypeId=5&langId=1&timezoneName=Africa/Cairo&userCountryId=21&gameId=%s&matchupId=&topBookmaker=14" % gid, tries=1)
    except Exception as e:
        info["g365_err"] = info.get("g365_err", 0) + 1
        return
    g = (d or {}).get("game")
    if not g:
        return
    hc, ac = g.get("homeCompetitor") or {}, g.get("awayCompetitor") or {}
    flip = _fzteam(hc.get("name", ""), tm["a"]["en"]) and not _fzteam(hc.get("name", ""), tm["h"]["en"])
    cid_side = {hc.get("id"): (1 if flip else 0), ac.get("id"): (0 if flip else 1)}
    members = {m.get("id"): m.get("name", "") for m in (g.get("members") or []) if isinstance(m, dict)}
    evs = g.get("events") or []
    st = info.setdefault("s365", {"init": False, "seen": [], "t": [0, 0], "gk": {}, "miss": {}})
    key = lambda e: "%s|%s" % (e.get("order"), (e.get("eventType") or {}).get("name"))
    nm = lambda e: ((e.get("eventType") or {}).get("name") or "").lower()
    def is_goal(e):
        return "goal" in nm(e) and "own" not in nm(e) and "disallow" not in nm(e) and "no goal" not in nm(e)
    if not st["init"]:
        st["init"] = True
        st["seen"] = [key(e) for e in evs]
        sc = [int(hc.get("score") or 0), int(ac.get("score") or 0)]
        st["t"] = [sc[1], sc[0]] if flip else sc
        for e in evs:
            if is_goal(e):
                st["gk"][key(e)] = None
        return
    # أحداث جديدة
    for e in sorted(evs, key=lambda x: x.get("order") or 0):
        k = key(e)
        if k in st["seen"]:
            continue
        st["seen"].append(k)
        side = cid_side.get(e.get("competitorId"))
        if side is None:
            continue
        name = nm(e)
        if "own" in name and "goal" in name:
            st["t"][1 - side] += 1                 # الجون العكسي بيتنشر من ESPN (شكله مختلف)
            continue
        if is_goal(e):
            st["t"][side] += 1
            fp = "%d-%d" % (st["t"][0], st["t"][1])
            st["gk"][k] = fp
            scorer = members.get(e.get("playerId"), "")
            ex = e.get("extraPlayers") or []
            asst = members.get(ex[0], "") if ex else ""
            dv = (e.get("gameTimeDisplay") or "").strip()
            with _GLOCK:
                gf = info.setdefault("gfp", {})
                if fp in gf:
                    continue
                tid = tm["h" if side == 0 else "a"]["id"]
                ten = tm["h" if side == 0 else "a"]["en"]
                evs_ = {"type": {"type": "goal---penalty" if "pen" in name else "goal"}, "clock": {"displayValue": dv},
                        "text": "Goal! (%s)." % ten,
                        "participants": [{"athlete": {"displayName": scorer}, "team": {"id": tid}}] + ([{"athlete": {"displayName": asst}, "team": {"id": tid}}] if asst else [])}
                comp2 = _copy.deepcopy(comp)
                hm, am = sides_of(comp2)
                hm["score"], am["score"] = str(st["t"][0]), str(st["t"][1])
                msg = fmt_event(evs_, comp2)
                if "pen" in name and msg and "(جزاء)" not in msg:
                    msg = msg.replace("⚽ | %s" % _pl_ar(scorer), "⚽ | %s (جزاء)" % _pl_ar(scorer), 1)
                if not msg:
                    continue
                if _live_evt_dup(info, "goal", scorer, int(e.get("gameTime") or 0)):
                    continue
                gf[fp] = {"t": time.time(), "as": bool(asst), "res": False, "src": "365", "side": side, "who": _pl_ar(scorer) if scorer else ""}
                info["cancel_t"] = 0
                send_goal(msg, scorer)
                if asst:
                    _as_note(_pl_ar(asst))
                save_state()
            continue
        kind = "yy" if ("second" in name or ("yellow" in name and "red" in name)) else "r" if "red" in name else "y" if "yellow" in name else None
        if kind:
            _post_card(info, comp, side, int(e.get("gameTime") or 0), members.get(e.get("playerId"), ""), kind, (e.get("gameTimeDisplay") or "").strip())
    # هدف اتلغى (VAR): اختفى من 365 مرتين ورا بعض
    cur = {key(e) for e in evs}
    for k, fp in list(st["gk"].items()):
        if k in cur:
            st["miss"].pop(k, None)
            continue
        st["miss"][k] = st["miss"].get(k, 0) + 1
        if st["miss"][k] >= 3:
            st["gk"].pop(k, None)
            st["miss"].pop(k, None)
            if fp:
                with _GLOCK:
                    (info.get("gfp") or {}).pop(fp, None)
                    try:
                        a_, b_ = fp.split("-")
                        st["t"] = [min(st["t"][0], int(a_)), min(st["t"][1], int(b_))]
                        sd = 0 if st["t"][0] < int(a_) else 1
                        st["t"][sd] = max(0, st["t"][sd] - 0)
                    except Exception:
                        pass
                    if time.time() - info.get("cancel_t", 0) > 150:
                        info["cancel_t"] = time.time()
                        send("الهدف ملغي ❌", live=True)
    sc = [int(hc.get("score") or 0), int(ac.get("score") or 0)]
    sc = [sc[1], sc[0]] if flip else sc
    if sc[0] + sc[1] < st["t"][0] + st["t"][1] and not any(v for v in st["miss"].values()):
        st["t"] = sc


def v51_fpl_extras(bs, gw, live, fxs, elems, act):
    """من فيد الفانتازي الرسمي: (1) أسيست جديد -> رسالة '🅰️ | اسم' لو المباراة ما قالتوش (بيشمل لاعب كسب الجزاء/الفاول حسب قواعد FPL).
    (2) حارس وصل 3/6/9 سيفات -> +1/+2/+3."""
    liveteams = {}
    for f1, fin1, _s in act:
        if not fin1:
            liveteams[f1["team_h"]] = f1
            liveteams[f1["team_a"]] = f1
    if state.get("v51_gw") != gw:
        state["v51_gw"], state["as_names"], state["sv_done"], state["v51_seeded"] = gw, {}, {}, False
    first = not state.get("v51_seeded")
    tmap = {t["id"]: t for t in bs["teams"]}
    for r in live.get("elements", []):
        el = elems.get(r["id"])
        if not el:
            continue
        stt = r.get("stats") or {}
        ar = _name_ar(el)
        # --- أسيست
        n_as = int(stt.get("assists") or 0)
        have = state["as_names"].get(ar, 0)
        if n_as > have:
            if first or el["team"] not in liveteams:
                state["as_names"][ar] = n_as
            else:
                state["as_names"][ar] = n_as
                for _ in range(n_as - have):
                    c = TEAM_CIRCLE.get(tmap[el["team"]]["name"], "⚪")
                    send("🅰️ | %s" % ar, live=True)
                    # حدّد هدف الفريق ده اللي لسه أسيسته مش مؤكد
                    for inf in state["matches"].values():
                        tm_ = inf.get("tm")
                        if inf.get("done") and not inf.get("fin_t") or not tm_:
                            continue
                        sd = 0 if _fzteam(tmap[el["team"]]["name"], tm_["h"]["en"]) else 1 if _fzteam(tmap[el["team"]]["name"], tm_["a"]["en"]) else None
                        if sd is None:
                            continue
                        for ent in (inf.get("gfp") or {}).values():
                            if ent.get("side") == sd and not ent.get("as") and not ent.get("res"):
                                ent["res"] = True
                                break
                        break
        # --- سيفات الحراس
        if el["element_type"] == 1:
            marks = int(stt.get("saves") or 0) // 3
            done = state["sv_done"].get(str(r["id"]), 0)
            if marks > done:
                state["sv_done"][str(r["id"])] = marks
                if (not first) and el["team"] in liveteams:
                    fx0 = liveteams[el["team"]]
                    th, ta = tmap[fx0["team_h"]], tmap[fx0["team_a"]]
                    c = TEAM_CIRCLE.get(tmap[el["team"]]["name"], "⚪")
                    send("\n".join(["سيفات ✅", "%s %s (+%d)" % (c, ar, marks),
                                    "%s %s %s-%s %s %s" % (TEAM_CIRCLE.get(th["name"], "⚪"), th.get("short_name", ""), fx0.get("team_h_score", 0),
                                                           fx0.get("team_a_score", 0), ta.get("short_name", ""), TEAM_CIRCLE.get(ta["name"], "⚪"))]), live=True)
    state["v51_seeded"] = True
    save_state()


# ----------------------- v52: تعديل البونص بعد تأكيد FPL -----------------------
def _bonus_store(f, res):
    """بنخزّن البونص اللي اتنشر في كارت نهاية الماتش (ويتحفظ مع الحالة والـgist)."""
    d = state.setdefault("bonus_posted", {})
    d[str(f["id"])] = {"gw": f.get("event"), "t": time.time(), "b": {str(el["id"]): int(b) for el, _st, b in res if b > 0}}
    if len(d) > 80:
        for k in sorted(d, key=lambda x: d[x].get("t", 0))[:len(d) - 80]:
            d.pop(k, None)
            state.get("bonus_fixed", {}).pop(k, None)
    save_state()


ADJ_LABELS = [("goals_scored", "أهداف"), ("assists", "أسيست"), ("own_goals", "جون عكسي"), ("penalties_missed", "جزاء ضايع"),
              ("penalties_saved", "جزاء متصدي"), ("yellow_cards", "كروت صفرا"), ("red_cards", "كروت حمرا"),
              ("saves", "نقاط سيفات"), ("defensive_contribution", "نقاط مساهمات دفاعية"), ("bonus", "بونص"),
              ("clean_sheets", "كلين شيت"), ("minutes", "دقايق")]


def _adj_snapshot(live, fid, posted_bonus=None):
    """{element_id: {stat: قيمة}} للماتش ده من explain (أرقام FPL الرسمية). السيفات والمساهمات والبونص بالنقط."""
    out = {}
    for r in live.get("elements", []):
        d = {}
        for ex in r.get("explain") or []:
            if ex.get("fixture") != fid:
                continue
            for x in ex.get("stats", []):
                i = x.get("identifier")
                if i == "minutes":
                    m = int(x.get("value") or 0)
                    d["minutes"] = 0 if m == 0 else (1 if m < 60 else 2)
                elif i in ("saves", "defensive_contribution", "bonus"):
                    d[i] = int(x.get("points") or 0)
                elif i in ("goals_scored", "assists", "own_goals", "penalties_missed", "penalties_saved", "yellow_cards", "red_cards", "clean_sheets"):
                    d[i] = int(x.get("value") or 0)
        if d:
            out[str(r["id"])] = d
    if posted_bonus is not None:                      # البونص: اللي نزل في كارت نهاية الماتش هو الأساس
        for eid, d in out.items():
            d["bonus"] = int(posted_bonus.get(eid, 0))
        for eid, b in posted_bonus.items():
            out.setdefault(eid, {})["bonus"] = int(b)
    return out


def v52_bonus_check(bs, gw, fxs, live):
    """مراقب تعديلات الفانتازي: نقطة الأساس وقت نهاية الماتش (finished_provisional)، ولما FPL تعلّم finished (وكل ما نعيد الفحص كل 30 دقيقة لحد 48 ساعة) نقارن. رسالة واحدة للماتش بالتغييرات بس. ما فيش مقارنة أثناء الماتش (الفلكرة المؤقتة)."""
    adj = state.setdefault("adj", {})
    now = time.time()
    for k in [k for k, v in adj.items() if now - v.get("t", now) > 48 * 3600]:
        adj.pop(k, None)
    work = []
    for f in fxs:
        fid = str(f["id"])
        if not (f.get("finished_provisional") or f.get("finished")):
            continue
        ent = adj.get(fid)
        if ent is None:
            work.append((f, None))
        elif f.get("finished") and (not ent.get("fc") or now - ent.get("chk", 0) >= 1800):
            work.append((f, ent))
    if not work:
        return
    if live is None:
        live = http_get_json(FPL + "event/%d/live/" % gw)
    if not live:
        return
    elems = {e["id"]: e for e in bs["elements"]}
    tname = {t["id"]: t["name"] for t in bs["teams"]}
    for f, ent in work:
        fid = str(f["id"])
        if ent is None:
            pb = (state.get("bonus_posted") or {}).get(fid)
            adj[fid] = {"t": now, "chk": now, "base": _adj_snapshot(live, f["id"], (pb or {}).get("b") if pb else None), "sent_fin": False}
            continue
        cur = _adj_snapshot(live, f["id"])
        base = ent.get("base") or {}
        pb = (state.get("bonus_posted") or {}).get(fid)
        if pb and not ent.get("bp"):                  # كارت نهاية الماتش نزل بعد أخذ الأساس: البونص المنشور هو الأساس
            ent["bp"] = True
            for e_, d_ in base.items():
                d_["bonus"] = 0
            for e_, b_ in (pb.get("b") or {}).items():
                base.setdefault(e_, {})["bonus"] = int(b_)
        lines = []
        for eid in sorted(set(base) | set(cur)):
            o, n = base.get(eid, {}), cur.get(eid, {})
            el = elems.get(int(eid))
            if not el or el["team"] not in (f["team_h"], f["team_a"]):
                continue
            ch = []
            for key, lab in ADJ_LABELS:
                ov, nv = o.get(key, 0), n.get(key, 0)
                if ov != nv:
                    if key == "minutes":
                        names = {0: "ما لعبش", 1: "أقل من 60", 2: "60 فأكتر"}
                        ch.append("دقايق: %s بدل %s" % (names[nv], names[ov]))
                    else:
                        ch.append("%s %d (كان %d)" % (lab, nv, ov))
            if ch:
                c = TEAM_CIRCLE.get(tname.get(el["team"], ""), "⚪")
                lines.append("%s %s: %s" % (c, _name_ar(el), " | ".join(ch)))
        # أسيست اتنشر عندنا ومش مؤكد في FPL
        for eid, r in ((str(r["id"]), r) for r in live.get("elements", [])):
            el = elems.get(int(eid))
            if not el or el["team"] not in (f["team_h"], f["team_a"]):
                continue
            ar = _name_ar(el)
            have = (state.get("as_names") or {}).get(ar, 0)
            offv = int((r.get("stats") or {}).get("assists") or 0)
            if have > offv and f.get("finished"):
                state["as_names"][ar] = offv
                c = TEAM_CIRCLE.get(tname.get(el["team"], ""), "⚪")
                lines.append("%s %s: الأسيست اللي نزل ما اتأكدش في FPL (رسمي %d)" % (c, ar, offv))
        ent["chk"] = now
        if f.get("finished"):
            ent["fc"] = True
        if lines and f.get("finished"):
            ent["base"] = cur
            more = len(lines) - 15
            msg = ["تعديل ⭐ %s × %s" % (_tn(bs, f["team_h"]), _tn(bs, f["team_a"]))] + lines[:15] + (["و%d تعديلات تانية" % more] if more > 0 else [])
            send("\n".join(msg), live=True)
        elif not f.get("finished"):
            ent["base"] = ent["base"]       # لسه provisional: بنفضل على الأساس، مفيش رسالة
    save_state()


# ----------------------- v54: "الأفريدج" بعد كل يوم ماتشات + المتوسط الرسمي آخر الجولة -----------------------
AVG_POLL = True            # استفتاء تليجرام تحت البوست بنفس الاختيارات (False = البوست النصي بس)
_ORD_AR = {1: "الأول", 2: "التاني", 3: "التالت", 4: "الرابع", 5: "الخامس", 6: "السادس", 7: "السابع"}
_ORD_EN = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh"}
AVG_OPTS = ["+0 😢", "+2 💔", "+5 🥰", "+8 ❤️", "+10 🔥", "+15 ❤️‍🔥", "+20 😎", "اكتر 🤯"]


def avg_fresh(gw):
    """المتوسط الحالي للجولة من موقع الفانتازي الرسمي، بطلب جديد (مش الكاش). None لو لسه ما اتحسبش."""
    d = http_get_json("https://fantasy.premierleague.com/api/bootstrap-static/") or {}
    ev = next((e for e in d.get("events", []) if e.get("id") == gw), None)
    v = (ev or {}).get("average_entry_score") or 0
    return int(v) if v and v > 0 else None


def avg_post_text(n, gw, last, avg=None):
    ar = ("بعد نهاية الجولة %d" % gw) if last else ("بعد نهاية اليوم %s من الجولة %d" % (_ORD_AR.get(n, "رقم %d" % n), gw))
    en = ("After the end of Gw%d" % gw) if last else ("After the end of the %s day of Gw%d" % (_ORD_EN.get(n, "%dth" % n), gw))
    extra_ar = ["📊 متوسط الجولة من موقع الفانتازي: %d نقطة" % avg, ""] if avg else []
    extra_en = ["📊 FPL average so far: %d pts" % avg, ""] if avg else []
    return "\n".join(["🚨 الأفريدج %d ✅" % n, ""] + extra_ar + ["%s جبت كام نقطة ؟ 🤔" % ar, "", "🚨 Average %d ✅" % n, ""] + extra_en +
                     ["%s, how many points have you got ? 🤔" % en, ""] + AVG_OPTS)


def v54_average_posts(bs, gw, fxs):
    """بوست الأفريدج: بعد ما كل ماتشات يوم (بتاريخ UTC/إنجلترا) من الجولة الحالية تخلص (finished_provisional). الرقم = ترتيب اليوم في الجولة.
    الأرقام اللي في البوست نفسه مفيش فيها داتا (هو سؤال للمتابعين)؛ المتوسط الرسمي (average_entry_score) بيتنشر بس لما FPL تحسبه بعد نهاية الجولة."""
    st = state.setdefault("avg_posted", {})
    days = {}
    for f in fxs:
        if f.get("kickoff_time"):
            days.setdefault(f["kickoff_time"][:10], []).append(f)
    keys = sorted(days)
    first = not state.get("avg_seeded")
    now = datetime.now(timezone.utc)
    for i, day in enumerate(keys, 1):
        k = "%d:%d" % (gw, i)
        if k in st:
            continue
        fl = days[day]
        if not all(f.get("finished_provisional") or f.get("finished") for f in fl):
            continue
        last_k = max(datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00")) for f in fl)
        # المتوسط لازم يكون الجديد: بطلب جديد من FPL، ومش نفس رقم اليوم اللي فات. بنستنى لحد 3 ساعات بعد آخر ماتش بيدأ.
        avg_ = None
        try:
            avg_ = avg_fresh(gw)
        except Exception as e:
            log("المتوسط: %s" % e)
        _prev_avg = (state.get("avg_vals") or {}).get(str(gw))
        _stale = (avg_ is None) or (_prev_avg is not None and avg_ == _prev_avg and i > 1)
        if _stale:
            if first and (now - last_k).total_seconds() > 5 * 3600:
                st[k] = time.time()                    # أول تشغيل بعد فقدان الحالة: اليوم القديم بيتسجّل بصمت
            continue                                   # بنستنى الرقم الرسمي المحدّث من FPL مهما طال الوقت، وممنوع رقم قديم (طلب كريم)
        st[k] = time.time()
        if avg_:
            state.setdefault("avg_vals", {})[str(gw)] = avg_
        if first and (now - last_k).total_seconds() > 5 * 3600:
            continue                                       # أول تشغيل بعد ريستارت: الأيام القديمة بتتسجّل بصمت
        last = (i == len(keys))
        if AVG_FROM_CHANNEL:
            save_state()
            continue                                   # بيتسجّل بس؛ النشر من بوست القناة
        send(avg_post_text(i, gw, last, avg_), live=True)
        if AVG_POLL:
            tg_call("sendPoll", {"chat_id": bound_chat(), "question": "الأفريدج %d · الجولة %d: جبت كام نقطة؟" % (i, gw),
                                 "options": AVG_OPTS, "is_anonymous": True, "allows_multiple_answers": False, "_nofp": True})
        save_state()
    state["avg_seeded"] = True
    # المتوسط الرسمي لآخر جولة خلصت: مرة واحدة لما FPL تحسبه
    if state.get("avg_off_gw") != gw and keys and all(f.get("finished") for f in fxs if f.get("kickoff_time")):
        b2 = fpl_bootstrap(max_age=600) or bs
        ev = next((e for e in b2.get("events", []) if e["id"] == gw), None)
        if ev and (ev.get("average_entry_score") or 0) > 0:
            state["avg_off_gw"] = gw
            if not first or (now - max(datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00")) for f in fxs if f.get("kickoff_time"))).total_seconds() < 24 * 3600:
                if not AVG_FROM_CHANNEL:
                    send("📊 متوسط الجولة %d الرسمي: %d نقطة\nأعلى سكور: %s نقطة" % (gw, ev["average_entry_score"], ev.get("highest_score") or "؟"), live=True)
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


# ----------------------- فانتازي لايف: المساهمات الدفاعية + البونص (من FPL الرسمي) -----------------------
DC_TARGET = {2: 10, 3: 12, 4: 12}      # مدافع 10، وسط/مهاجم 12 (الحارس مفيش). متأكد من بيانات الجولة 12: أقل قيمة خدت +2 = 10 للمدافع و12 للوسط
LIVE_MARKS = (25, 45, 70)             # دقايق الجداول الدورية (45 = الاستراحة) + جدول نهاية الماتش


def _live_team_players(bs, live, fx):
    """{team_id: [(element, stats)]} للاعيبة اللي لعبت في الماتش ده."""
    elems = {e["id"]: e for e in bs["elements"]}
    out = {fx["team_h"]: [], fx["team_a"]: []}
    for r in live.get("elements", []):
        el = elems.get(r["id"])
        st = r.get("stats") or {}
        if not el or el["team"] not in out or not st.get("minutes"):
            continue
        st = dict(st)
        pts_dc = 0
        for ex in r.get("explain") or []:
            for x in ex.get("stats", []):
                if x.get("identifier") == "defensive_contribution":
                    pts_dc += x.get("points", 0)
        st["_dc_pts"] = pts_dc                 # +2 الرسمية من FPL نفسها (مش بنحسبها احنا)
        out[el["team"]].append((el, st))
    return out


def bonus_for(players):
    """players: [(el, st)] للماتش كله. بيرجع [(el, st, bonus)] مرتب بالـBPS. التعادل بيتحسب بقواعد FPL."""
    ranked = sorted(players, key=lambda x: -x[1].get("bps", 0))[:8]
    if any(st.get("bonus", 0) > 0 for _e, st in players):
        return [(el, st, st.get("bonus", 0)) for el, st in ranked]       # FPL حطّت البونص الرسمي: بنعرضه هو مش حسابنا
    res, pts, i = [], [3, 2, 1], 0
    while i < len(ranked) and pts:
        j = i
        while j < len(ranked) and ranked[j][1].get("bps", 0) == ranked[i][1].get("bps", 0):
            j += 1
        b = pts[0] if pts else 0
        for k in range(i, j):
            res.append((ranked[k][0], ranked[k][1], b))
        pts = pts[(j - i):]
        i = j
    for k in range(len(res), len(ranked)):
        res.append((ranked[k][0], ranked[k][1], 0))
    return res


def card_dc_alert(bs, gw, items):
    from PIL import ImageDraw
    teams = {t["id"]: t for t in bs["teams"]}
    n = len(items)
    rh = 100
    H = 260 + n * rh + 40
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "كمّلوا المساهمات الدفاعية", "b", 54, C_GREEN, "mm")
    _t(d, (540, 142), "+2 نقطة فانتازي · الجولة %d" % gw, "r", 32, C_MUTE, "mm")
    img = _panel(img, (36, 190, 1044, H - 30), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    for i, (el, dc) in enumerate(items):
        cy = 190 + 25 + i * rh + rh // 2
        ph = _photo(str(el["code"]), (62, 78))
        if ph:
            _paste(img, ph, (975, cy), "mm")
        d = ImageDraw.Draw(img)
        b = _badge(teams[el["team"]]["code"], 44)
        if b:
            _paste(img, b, (905, cy), "mm")
        nm = _name_ar(el)
        _t(d, (870, cy), nm, "b", _fit(nm, "b", 40, 480, 24), C_WHITE, "rm")
        _t(d, (70, cy - 16), "+2", "b", 44, C_GREEN, "lm")
        _t(d, (70, cy + 26), "%d مساهمة (الحد %d)" % (dc, DC_TARGET[el["element_type"]]), "r", 24, C_MUTE, "lm")
    return _png(img)


TEAM_CIRCLE = {"Arsenal": "🔴", "Aston Villa": "🟣", "Bournemouth": "🔴", "Brentford": "🔴", "Brighton": "🔵",
               "Chelsea": "🔵", "Coventry City": "🩵", "Crystal Palace": "🔵", "Everton": "🔵", "Fulham": "⚪",
               "Hull City": "🟠", "Ipswich Town": "🔵", "Leeds": "⚪", "Liverpool": "🔴", "Man City": "🩵",
               "Man Utd": "🔴", "Newcastle": "⚫", "Nott'm Forest": "🔴", "Spurs": "⚪", "Sunderland": "🔴"}


def dc_alert_text(bs, gw, el, dc, fx):
    """تنبيه +2 مساهمات دفاعية: نص قصير للاعب واحد بس (طلب كريم: ممنوع أكتر من لاعب في نص واحد)."""
    tmap = {t["id"]: t for t in bs["teams"]}
    th, ta = tmap[fx["team_h"]], tmap[fx["team_a"]]
    c = TEAM_CIRCLE.get(tmap[el["team"]]["name"], "⚪")
    return "\n".join([
        "بونص دفاعي ✅",
        "%s %s (+2)" % (c, _name_ar(el)),
        "%s %s %s-%s %s %s" % (TEAM_CIRCLE.get(th["name"], "⚪"), th.get("short_name", ""), fx.get("team_h_score", 0),
                               fx.get("team_a_score", 0), ta.get("short_name", ""), TEAM_CIRCLE.get(ta["name"], "⚪")),
    ])


def dc_table_text(bs, fx, minute_txt, sides, res):
    """جدول لايف (25/45/70) كنص: المساهمات الدفاعية لكل فريق (العدد/الحد) + البونص المبدئي."""
    out = ["🛡️ %s × %s · %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]), minute_txt), "المساهمات الدفاعية:"]
    for tid, pl in sides:
        rows = sorted([(el, st.get("defensive_contribution", 0), st.get("_dc_pts", 0) > 0) for el, st in pl if el["element_type"] != 1], key=lambda x: (-x[1], x[0]["web_name"]))
        rows = [r for r in rows if r[1] > 0][:6]
        if rows:
            out.append("%s: " % _tn(bs, tid) + "، ".join("%s %d/%d%s" % (_name_ar(el), dc, DC_TARGET[el["element_type"]], " ✅" if ok else "") for el, dc, ok in rows))
    if len(out) == 2:
        out.append("لسه مفيش")
    if any(bn > 0 for _e, _s, bn in res or []):
        out.append("")
        out.append("⭐ البونص المبدئي:")
        for el, st, bn in [r for r in res if r[2] > 0]:
            out.append("• %s (%s): +%d" % (_name_ar(el), _tn(bs, el["team"]), bn))
    return "\n".join(out)


def card_ft_dc_bonus(bs, gw, fx, minute_txt, sides, res):
    """كارت نهاية الماتش: المساهمات الدفاعية فوق والبونص تحت، صورة واحدة."""
    from PIL import Image as _I
    import io
    a = _I.open(io.BytesIO(card_dc_table(bs, gw, fx, minute_txt, sides))).convert("RGBA")
    if not res:
        return _png(a)
    b = _I.open(io.BytesIO(card_bonus(bs, gw, fx, minute_txt, res, final=True))).convert("RGBA")
    W = max(a.width, b.width)
    img = _I.new("RGBA", (W, a.height + b.height), (0, 0, 0, 255))
    img.paste(a, (0, 0))
    img.paste(b, (0, a.height))
    return _png(img)


def _dc_chip(d, xr, cy, txt, ok):
    """رقعة +2/الأخضر أو علامة X حمرا زي موقع FPL. X مترسومة بخطوط (مش إيموجي عشان مايطلعش مربع)."""
    col = C_GREEN if ok else C_PINK
    d.rounded_rectangle((xr - 54, cy - 26, xr, cy + 26), radius=12, fill=col)
    if txt:
        _t(d, (xr - 27, cy), txt, "b", 30, (15, 35, 25) if ok else C_WHITE, "mm")
    else:
        d.line((xr - 41, cy - 13, xr - 13, cy + 13), fill=C_WHITE, width=7)
        d.line((xr - 41, cy + 13, xr - 13, cy - 13), fill=C_WHITE, width=7)


def _dc_row(img, d, xr, cy, el, count, chip_txt, ok):
    """سطر لاعب: الرقعة يمين، بعدها الاسم، والعدد بين قوسين بالذهبي."""
    _dc_chip(d, xr, cy, chip_txt, ok)
    nm = _name_ar(el)
    sz = _fit(nm, "b", 32, 180, 20)
    _t(d, (xr - 70, cy), nm, "b", sz, C_WHITE, "rm")
    _t(d, (xr - 80 - _w(nm, "b", sz), cy), "(%d)" % count, "b", 30, C_GOLD, "rm")


def card_dc_table(bs, gw, fx, minute_txt, sides):
    """كارت المساهمات الدفاعية بستايل ملخص موقع FPL: بانر النتيجة فوق، الفريقين جنب بعض (+2 أخضر / X مع العدد)، وعمود التصديات (+1 لكل 3)."""
    from PIL import ImageDraw
    teams = {t["id"]: t for t in bs["teams"]}
    dcols = []
    gks = []
    for tid, pl in sides:
        rows = sorted([(el, st.get("defensive_contribution", 0), st.get("_dc_pts", 0) > 0) for el, st in pl if el["element_type"] != 1],
                      key=lambda x: (-x[1], x[0]["web_name"]))
        dcols.append((tid, [r for r in rows if r[1] > 0][:7]))
        for el, st in pl:
            if el["element_type"] == 1 and (st.get("saves") or 0) > 0:
                gks.append((el, st.get("saves", 0)))
    gks = sorted(gks, key=lambda x: -x[1])[:7]
    nrows = max(2, max([len(c[1]) for c in dcols] + [len(gks)]))
    rh = 74
    H = 380 + nrows * rh + 90
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    # بانر النتيجة: (يمين) اسم هوم + شعار + النتيجة + شعار + اسم أواي (شمال)
    th, ta = teams[fx["team_h"]], teams[fx["team_a"]]
    hn, an = _tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])
    _t(d, (540, 95), "%s - %s" % (fx.get("team_h_score", 0), fx.get("team_a_score", 0)), "b", 58, C_WHITE, "mm")
    bh, ba = _badge(th["code"], 70), _badge(ta["code"], 70)
    if bh:
        _paste(img, bh, (655, 95), "mm")
    if ba:
        _paste(img, ba, (425, 95), "mm")
    d = ImageDraw.Draw(img)
    _t(d, (700, 95), hn, "b", _fit(hn, "b", 40, 300, 24), C_WHITE, "lm")
    _t(d, (380, 95), an, "b", _fit(an, "b", 40, 300, 24), C_WHITE, "rm")
    _t(d, (540, 158), minute_txt, "r", 30, C_MUTE, "mm")
    img = _panel(img, (30, 200, 1050, H - 30), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    _t(d, (700, 250), "المساهمات الدفاعية", "b", 42, C_GREEN, "mm")
    _t(d, (185, 250), "التصديات", "b", 36, C_GOLD, "mm")
    d.line((365, 220, 365, H - 70), fill=(255, 255, 255, 90), width=3)
    d.line((677, 220, 677, H - 70), fill=(255, 255, 255, 60), width=2)
    y0 = 290
    for ci, (tid, rows) in enumerate(dcols):
        xr = 1015 if ci == 0 else 660
        if not rows:
            _t(d, (xr - 165, y0 + 60), "لسه مفيش", "r", 26, C_MUTE, "mm")
        for i, (el, dc, ok) in enumerate(rows):
            cy = y0 + i * rh + rh // 2
            _dc_row(img, d, xr, cy, el, dc, "+2" if ok else "", ok)
            d = ImageDraw.Draw(img)
    if not gks:
        _t(d, (185, y0 + 60), "لسه مفيش", "r", 26, C_MUTE, "mm")
    for i, (el, sv) in enumerate(gks):
        cy = y0 + i * rh + rh // 2
        bonus = sv // 3
        _dc_row(img, d, 315, cy, el, sv, "+%d" % bonus if bonus else "", bonus > 0)
        d = ImageDraw.Draw(img)
    _t(d, (540, H - 52), "العدد بين القوسين · الحد: مدافع 10، وسط/هجوم 12 · التصديات: +1 لكل 3", "r", 24, C_MUTE, "mm")
    return _png(img)


def card_bonus(bs, gw, fx, minute_txt, res, final=False):
    from PIL import ImageDraw
    teams = {t["id"]: t for t in bs["teams"]}
    n = len(res)
    rh = 96
    H = 250 + n * rh + 90
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), "البونص المبدئي" if not final else "البونص النهائي المتوقع", "b", 54, C_GOLD, "mm")
    _t(d, (540, 130), "%s × %s · %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]), minute_txt), "r", 32, C_MUTE, "mm")
    img = _panel(img, (36, 175, 1044, H - 30), outline=C_GOLD)
    d = ImageDraw.Draw(img)
    for i, (el, st, bn) in enumerate(res):
        cy = 175 + 20 + i * rh + rh // 2
        ph = _photo(str(el["code"]), (58, 72))
        if ph:
            _paste(img, ph, (975, cy), "mm")
        d = ImageDraw.Draw(img)
        b = _badge(teams[el["team"]]["code"], 42)
        if b:
            _paste(img, b, (910, cy), "mm")
        nm = _name_ar(el)
        _t(d, (880, cy), nm, "b", _fit(nm, "b", 36, 420, 22), C_WHITE, "rm")
        _t(d, (330, cy), "BPS %d" % st.get("bps", 0), "r", 28, C_MUTE, "mm")
        if bn:
            d.ellipse((90, cy - 32, 154, cy + 32), fill=C_GOLD if bn == 3 else ((200, 200, 215) if bn == 2 else (205, 140, 90)))
            _t(d, (122, cy), "+%d" % bn, "b", 32, (40, 20, 60), "mm")
    _t(d, (540, H - 50), "من BPS الرسمي المباشر · بيتغير لحد صافرة النهاية", "r", 24, C_MUTE, "mm")
    return _png(img)


def _fx_minute(fx):
    m = fx.get("minutes") or 0
    if fx.get("finished_provisional") or fx.get("finished"):
        return "نهاية الماتش"
    if 45 <= m <= 46:
        return "الاستراحة"
    return "الدقيقة %d" % m


def poll_live_fpl():
    """كل حاجة لايف في الفانتازي: تنبيه +2 للمساهمات الدفاعية (مجمّع في كارت)، جدول المساهمات، والبونص المبدئي. صور بس."""
    try:
        bs = fpl_bootstrap()
        gw = next((e["id"] for e in (bs or {}).get("events", []) if e.get("is_current")), None)
        if not gw:
            return
        fxs = http_get_json(FPL + "fixtures/?event=%d" % gw) or []
        now = time.time()
        act = []
        for f in fxs:
            if not f.get("started"):
                continue
            fin = f.get("finished_provisional") or f.get("finished")
            st = state.setdefault("lv_fx", {}).setdefault(str(f["id"]), {"marks": [], "ft": False})
            if fin and st["ft"]:
                continue
            if fin:
                try:
                    k = time.mktime(time.strptime(f["kickoff_time"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
                except Exception:
                    k = now
                if now - k > 4.5 * 3600:        # ماتش خلص من بدري (مثلاً بعد ريستارت): منزّلوش
                    st["ft"] = True
                    continue
            act.append((f, fin, st))
        if not act:
            try:
                v52_bonus_check(bs, gw, fxs, None)
            except Exception as e:
                log("تعديل البونص: %s" % e)
            try:
                v54_average_posts(bs, gw, fxs)
            except Exception as e:
                log("الأفريدج: %s" % e)
            return
        live = http_get_json(FPL + "event/%d/live/" % gw)
        if not live:
            return
    except Exception as e:
        log("لايف الفانتازي: %s" % e)
        return
    if state.get("dc_gw") != gw:
        state["dc_gw"], state["dc_done"], state["dc_seeded"] = gw, [], False
        state["dc_prog"], state["dc_prog_seeded"] = {}, False
    elems = {e["id"]: e for e in bs["elements"]}
    done = set(state["dc_done"])
    crossed = []
    for r in live.get("elements", []):
        el = elems.get(r["id"])
        if not el or el["element_type"] == 1:
            continue
        dc = (r.get("stats") or {}).get("defensive_contribution", 0)
        awarded = sum(x.get("points", 0) for ex in (r.get("explain") or []) for x in ex.get("stats", []) if x.get("identifier") == "defensive_contribution")
        if awarded > 0 and r["id"] not in done:          # بس لما FPL نفسها تدّي +2 (مش حد بنحسبه احنا)
            crossed.append((r["id"], el, dc))
    if crossed:
        # لو بعد ريستارت: اللي عدّوا الحد قبل كده مش جدد
        if not state.get("dc_seeded") and FRESH_BOOT_SEED_DC:
            state["dc_done"] = list(done | {c[0] for c in crossed})
        else:
            crossed.sort(key=lambda x: -x[2])
            fxt = {}
            for f0 in fxs:
                if f0.get("started"):
                    fxt[f0["team_h"]] = f0
                    fxt[f0["team_a"]] = f0
            for c in crossed:                                   # نص قصير لكل لاعب لوحده (ممنوع تجميع لاعيبة في نص)
                fx0 = fxt.get(c[1]["team"])
                if not fx0:
                    continue
                try:
                    send(dc_alert_text(bs, gw, c[1], c[2], fx0))
                except Exception as e:
                    log("تنبيه المساهمات: %s" % e)
            state["dc_done"] = list(done | {c[0] for c in crossed})
    # تقدّم المساهمات الدفاعية: لاعيب قرّب من الحد (الحد-2) ولسه FPL ما إدّتهوش +2، وعدّه زاد
    try:
        prog = state.setdefault("dc_prog", {})
        liveteams = {}
        for f1, fin1, _s in act:
            if not fin1:
                liveteams[f1["team_h"]] = f1
                liveteams[f1["team_a"]] = f1
        first_p = not state.get("dc_prog_seeded")
        todo = []
        for r in live.get("elements", []):
            el = elems.get(r["id"])
            if not el or el["element_type"] == 1 or el["team"] not in liveteams:
                continue
            dc = (r.get("stats") or {}).get("defensive_contribution", 0)
            awarded = sum(x.get("points", 0) for ex in (r.get("explain") or []) for x in ex.get("stats", []) if x.get("identifier") == "defensive_contribution")
            key = str(r["id"])
            old = prog.get(key, 0)
            tg = DC_TARGET[el["element_type"]]
            if dc != old:
                prog[key] = dc
                if (not first_p) and awarded == 0 and dc >= tg - 2 and dc < tg and dc > old and (liveteams[el["team"]].get("minutes") or 0) >= 20:
                    todo.append((tg - dc, el, dc))
        state["dc_prog_seeded"] = True
        todo.sort(key=lambda x: x[0])
        for _d, el, dc in todo[:3]:
            c = TEAM_CIRCLE.get(next(t["name"] for t in bs["teams"] if t["id"] == el["team"]), "⚪")
            send("🔥 %s %s %d تدخلات دفاعية" % (c, _name_ar(el), dc))
    except Exception as e:
        log("تقدم المساهمات: %s" % e)
    try:
        v51_fpl_extras(bs, gw, live, fxs, elems, act)
    except Exception as e:
        log("سيفات/أسيست الفانتازي: %s" % e)
    try:
        v52_bonus_check(bs, gw, fxs, live)
    except Exception as e:
        log("تعديل البونص: %s" % e)
    try:
        v54_average_posts(bs, gw, fxs)
    except Exception as e:
        log("الأفريدج: %s" % e)
    state["dc_seeded"] = True
    for f, fin, st in act:
        m = f.get("minutes") or 0
        due = None
        if fin:
            due = "ft"
        else:
            for mk in LIVE_MARKS:
                if m >= mk and mk not in st["marks"]:
                    due = mk
            # لو فات أكتر من علامة (مثلاً بعد ريستارت) نعتبر القديمة اتنشرت
            if due is not None:
                st["marks"] = [mk for mk in LIVE_MARKS if mk <= due]
        if due is None:
            continue
        if due == "ft":
            st["ft"] = True
        try:
            sides = _live_team_players(bs, live, f)
            allp = [p for v in sides.values() for p in v]
            mt = _fx_minute(f)
            hn, an = _tn(bs, f["team_h"]), _tn(bs, f["team_a"])
            sd = [(f["team_h"], sides[f["team_h"]]), (f["team_a"], sides[f["team_a"]])]
            res = bonus_for(allp)
            if fin:
                # نهاية الماتش: كارت واحد للمساهمات الدفاعية والبونص مع بعض
                send_card_png(card_ft_dc_bonus(bs, gw, f, mt, sd, res), "🛡️⭐ %s × %s · نهاية الماتش" % (hn, an))
                _bonus_store(f, res)
            else:
                # أثناء الماتش (25/45/70): كارتين صور منفصلين — المساهمات الدفاعية، وبعدها البونص المبدئي لو فيه
                send_card_png(card_dc_table(bs, gw, f, mt, sd), "🛡️ %s × %s · %s · المساهمات الدفاعية" % (hn, an, mt))
                res_b = [r for r in res if r[2] > 0]
                if res_b:
                    send_card_png(card_bonus(bs, gw, f, mt, res_b), "⭐ %s × %s · %s · البونص المبدئي" % (hn, an, mt))
        except Exception as e:
            log("جدول لايف الفانتازي: %s" % e)
    save_state()


FRESH_BOOT_SEED_DC = True


# ----------------------- أخبار الفانتازي (مصدرها FPL الرسمي بس) -----------------------
# مهم: ده مش مؤتمرات صحفية. FPL بيحدّث ملاحظات الإصابات بنفسه وساعات بيتأخر.
# البوت بينشر لما الملاحظة تتغير بس، ومبيألفش أي خبر.

FPL = "https://fantasy.premierleague.com/api/"
STATUS_AR = {"i": "مصاب", "d": "مشكوك في مشاركته", "s": "موقوف"}


def _fpl_events(bs):
    cur = next((e for e in bs["events"] if e.get("is_current")), None)
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    return cur, nxt


def cur_gw_open(bs=None):
    """True لو فيه جولة حالية لسه ما خلصتش: ممنوع أي بوست للجولة الجاية قبلها (طلب كريم)."""
    bs = bs or fpl_cache.get("bs")
    if not bs:
        return False
    cur = next((e for e in bs["events"] if e.get("is_current")), None)
    return bool(cur and not cur.get("finished"))


LEAK_WINDOW = True
LEAK_WINDOW_BEFORE_H = 24      # الشباك بيفتح قبل ديدلاين الجولة الجاية بـ 24 ساعة (اليوم اللي قبله) ويقفل أول ما أول ماتش يبدأ


def _leak_target_gw(bs):
    """قاعدة كريم النهائية (3 ديسمبر): التسريبات عن ماتشات الجولة الشغالة اللي لسه ما بدأتش بس؛ أول ما الجولة تخلص كلها، التسريبات بتتقلب على الجولة اللي بعدها بنفس القواعد."""
    now = datetime.now(timezone.utc)
    fx = _fx_all()
    by_ev = {}
    for f in fx:
        if f.get("event") and f.get("kickoff_time"):
            try:
                ko = datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00"))
            except Exception:
                continue
            by_ev.setdefault(f["event"], []).append((ko, f))
    if not by_ev:
        return None, fx
    cur = None
    last_ko = None
    for ev, fl in by_ev.items():
        started = [ko for ko, _f in fl if ko <= now]
        if started and (last_ko is None or max(ko for ko, _f in fl) > last_ko):
            cur, last_ko = ev, max(ko for ko, _f in fl)
    if cur is None:
        return None, fx
    fl = by_ev[cur]
    if any(ko > now and not f.get("finished") and not f.get("finished_provisional") for ko, f in fl):
        return cur, fx                                   # الجولة الشغالة: تسريبات عن ماتشاتها الجاية
    later = sorted(ev for ev in by_ev if ev > cur)
    return (later[0], fx) if later else (None, fx)       # خلصت كلها: الجولة الجاية


def leak_window_open(bs=None):
    """قاعدة كريم النهائية (3 ديسمبر): التسريبات (غياب/عودة من مصادر غير مؤكدة) مسموحة عن ماتشات الجولة المفتوحة دلوقتي (الشغالة أو الجاية بعد نهاية الحالية).
    ممنوع وأي ماتش شغال، وممنوع عن ماتش بدأ أو خلص. المؤتمرات والتشكيلة الرسمية خارج القاعدة دي."""
    if not LEAK_WINDOW:
        return True
    bs = bs or fpl_cache.get("bs")
    if not bs:
        return False
    if live_count() > 0:
        return False                                   # ممنوع أي تسريب وأي ماتش شغال
    try:
        gw, _fx = _leak_target_gw(bs)
    except Exception:
        return False
    return gw is not None


def _leak_relevant(item_title, bs=None):
    """التسريب لازم يكون عن ماتش لسه ما بدأش من الجولة المفتوحة دلوقتي (الشغالة، أو الجاية بعد ما الحالية تخلص): ممنوع تسريب عن ماتش خلص أو بدأ."""
    bs = bs or fpl_cache.get("bs")
    rows = leak_avail_rows(item_title, bs)
    if not rows:
        return []
    try:
        gw, fx = _leak_target_gw(bs)
    except Exception:
        return rows                                      # الفيكستشرز مش متاحة: نسيبها لقرار الشباك
    if gw is None:
        return []
    now = datetime.now(timezone.utc)
    hot = set()
    for f in fx:
        ko = f.get("kickoff_time")
        if f.get("event") != gw or not ko or f.get("finished") or f.get("finished_provisional"):
            continue
        try:
            k = datetime.fromisoformat(ko.replace("Z", "+00:00"))
        except Exception:
            continue
        if k > now:
            hot.add(f["team_h"]); hot.add(f["team_a"])
    return [(e, st) for e, st in rows if e["team"] in hot]


def _teams_all_started(teams, bs):
    """كل الفرق دي ماتشها في الجولة المفتوحة بدأ أو خلص؟ (لو أي فريق لسه ما بدأش: False)"""
    if not teams:
        return False
    try:
        gw, fx = _leak_target_gw(bs)
    except Exception:
        return False
    if gw is None:
        return False
    now = datetime.now(timezone.utc)
    ko = {}
    for f in fx:
        if f.get("event") != gw or not f.get("kickoff_time"):
            continue
        try:
            k = datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00"))
        except Exception:
            continue
        ko[f.get("team_h")] = k
        ko[f.get("team_a")] = k
    for t in teams:
        if t not in ko or ko[t] > now:
            return False
    return True


def _leak_teams_started(item_title):
    """كل الفرق اللي الخبر بيتكلم عنها ماتشها بدأ أو خلص؟ ساعتها أي تسريب/تشكيلة عنه ممنوع (كريم 6 ديسمبر)."""
    bs = fpl_cache.get("bs")
    if not bs:
        return False
    teams = set()
    try:
        for e, _st in (leak_avail_rows(item_title, bs) or []):
            teams.add(e["team"])
    except Exception:
        pass
    tl = " " + (item_title or "").lower() + " "
    for t in bs["teams"]:
        nm = (t.get("name") or "").lower()
        if nm and nm in tl:
            teams.add(t["id"])
        al = CLUB_ALIASES.get(t["name"])
        if al and al[0] and al[0].lower() in tl:
            teams.add(t["id"])
    return _teams_all_started(teams, bs)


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
            _mark_sched()
            save_state()
        elif left <= 24 * 3600 and not sent.get("%d-24" % gw):
            sent["%d-24" % gw] = True
            send_with_card("⏳ باقي أقل من 24 ساعة على ديدلاين الجولة %d.\nآخر ميعاد: %s (توقيت القاهرة). شوف الإصابات واعمل تغييراتك." % (gw, when),
                           lambda: card_deadline(gw, "أقل من 24 ساعة", when, "شوف الإصابات واعمل تغييراتك"))
            _mark_sched()
            save_state()
    except Exception as e:
        log("مشكلة في ديدلاين FPL: %s" % e)


def price_changes(bs):
    """اللي سعره اتغير فعلًا (من فرق now_cost). رسالة واحدة بس في الليلة: بنجمّع التغييرات ونبعت لما تهدى 10 دقايق
    (أو بعد 40 دقيقة من أول تغيير)، والتغييرات المتأخرة بعدها بتتسجل من غير رسالة تانية. الحالة في الجيست."""
    prices = state.setdefault("prices", {})
    first = not state.get("prices_seeded")
    pend = state.setdefault("pc_pend", {"up": [], "down": [], "first": 0, "last": 0})
    now = time.time()
    changed = False
    for el in bs["elements"]:
        pid = str(el["id"])
        old = prices.get(pid)
        prices[pid] = el["now_cost"]
        if first or old is None or old == el["now_cost"]:
            continue
        (pend["up"] if el["now_cost"] > old else pend["down"]).append(el["id"])
        changed = True
    state["prices_seeded"] = True
    if changed:
        pend["first"] = pend.get("first") or now
        pend["last"] = now
        save_state()
    if not (pend["up"] or pend["down"]):
        return None
    day = cairo_day(datetime.now(CAIRO) - timedelta(hours=4))
    if state.get("pc_day") == day:
        pend.update({"up": [], "down": [], "first": 0, "last": 0})          # رسالة الليلة نزلت خلاص
        return None
    if now - pend["last"] < 600 and now - pend["first"] < 2400:
        return None                                                          # لسه التغييرات بتوصل
    elems = {e["id"]: e for e in bs["elements"]}

    def _own(i):
        try:
            return float(elems[i].get("selected_by_percent") or 0)
        except (ValueError, KeyError):
            return 0
    up = sorted({i for i in pend["up"] if i in elems and elems[i]["now_cost"] > 0}, key=lambda i: -_own(i))
    down = sorted({i for i in pend["down"] if i in elems}, key=lambda i: -_own(i))
    state["pc_day"] = day
    pend.update({"up": [], "down": [], "first": 0, "last": 0})
    save_state()
    try:
        remote_backup(force=True)             # يتسجل في الجيست قبل الإرسال
    except Exception as e:
        log("حفظ الأسعار: %s" % e)
    log("💰 تغيّر أسعار فعلي: %d ارتفع، %d انخفض" % (len(up), len(down)))
    parts = []
    if up:
        parts.append("لاعبين ارتفعت أسعارهم ⬆️ :\n" + " - ".join(_name_ar(elems[i]) for i in up[:40]))
    if down:
        parts.append("لاعبين انخفضت أسعارهم ⬇️ :\n" + " - ".join(_name_ar(elems[i]) for i in down[:40]))
    return "\n\n".join(parts) if parts else None


def _pf(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


_pp = {"ids": set()}
_price_lock = threading.RLock()
_price_last = {"t": 0}


def price_tick(bs):
    """أسعار فعلية + توقع: من غير news_held ومن غير كتم الريستارت."""
    with _price_lock:
        _pm = _mute["on"]
        _mute["on"] = False
        try:
            msg = price_changes(bs)
            if msg and not PRICE_FROM_CHANNEL:
                send(msg, live=True)
            price_predict_post(bs)
        except Exception as e:
            log("الأسعار: %s" % e)
        finally:
            _mute["on"] = _pm


def price_fast():
    """كل ~دقيقتين بيجيب bootstrap ويفحص الأسعار (بدل ما نستنى لوب الأخبار كل 15 دقيقة)."""
    if not FPL_PRICES or time.time() - _price_last["t"] < 120:
        return
    _price_last["t"] = time.time()
    bs = fpl_bootstrap(max_age=100)
    if bs:
        price_tick(bs)


def price_predict_post(bs):
    if not PRICE_PREDICT:
        return                                 # كريم 11 ديسمبر: مفيش توقعات أسعار خالص
    """بينشر توقع الأسعار أول ما FPL تظهر فيه لاعيب جديد likelihood 4+ أو -4 (في أي وقت، حتى وقت ماتش لايف، ومن غير كتم ما بعد الريستارت).
    لو القايمة اتغيرت بإضافة لاعيب جديد بينزل التحديث؛ لو لاعيب بس شال بيتسجّل بصمت. أقل فاصل 10 دقايق بين بوستين. اليوم ما بيتعلّمش 'اتعمل' غير بعد ما البوست يتبعت فعلًا."""
    msg = price_predict(bs)
    cur = {str(x) for x in (_pp.get("ids") or ())}
    # v56: مرة واحدة لكل ليلة (اليوم بيبدأ 4 الصبح بتوقيت القاهرة)، وتحديث بس لو 3 لاعيبة جداد على الأقل (مرة كل 3 ساعات، 3 تحديثات بالكتير).
    # اللاعيب اللي نزل مرة في الليلة دي ما بيتعدّش "جديد" لو خرج ورجع. الحالة بتتحفظ في الجيست.
    day = cairo_day(datetime.now(CAIRO) - timedelta(hours=4))
    if state.get("pp_day") != day:
        state["pp_day"], state["pp_ids"], state["pp_cnt"] = day, [], 0
    posted = set(state.get("pp_ids") or [])
    new = cur - posted
    if not msg or not new:
        return
    since = time.time() - state.get("pp_t", 0)
    if posted:
        return                                 # طلب كريم: رسالة توقع واحدة بس في الليلة
    elif since < 600:
        return
    send(msg, live=True)                       # نص زي فانتازي كينجز (طلب كريم)، من غير كارت
    state["pp_ids"] = sorted(posted | cur)
    state["pp_cnt"] = state.get("pp_cnt", 0) + 1
    state["pp_t"] = time.time()
    save_state()


def price_predict(bs):
    if not PRICE_PREDICT:
        return None                            # كريم 11 ديسمبر: مفيش توقعات أسعار خالص
    """توقع الأسعار من FPL الرسمي نفسه (صفحة Price Changes): الحقول price_change_percent و
    price_change_projections[0].projected_percent و likelihood. مفيش حساب من عندنا."""
    rise, fall = [], []
    _pp["ids"] = set()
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
    _pp["ids"] = {"r%d" % x[3]["id"] for x in rise} | {"f%d" % x[3]["id"] for x in fall}
    parts = []
    if rise:
        parts.append("لاعبين متوقع ترتفع أسعارهم الليلة ⬆️ :\n" + " - ".join(_name_ar(x[3]) for x in rise))
    if fall:
        parts.append("لاعبين متوقع تنخفض أسعارهم الليلة ⬇️ :\n" + " - ".join(_name_ar(x[3]) for x in fall))
    return "\n\n".join(parts)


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
_tr_cool = {}
_tr_lock = threading.Lock()
_tr_last = [0.0]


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
    fns = [f for f in ((_tr_mymemory, _tr_google) if _looks_english(text) else (_tr_google,))
           if time.time() >= _tr_cool.get(f.__name__, 0)]
    if not fns:
        return None                  # المترجمين في راحة بعد 429: ما نستناش ولا نعطّل حاجة، الخبر يتعاد بعدين
    for fn in fns:
        try:
            with _tr_lock:           # مسافة بين الطلبات عشان ما نتحظرش
                gap = 0.8 - (time.time() - _tr_last[0])
                if gap > 0:
                    time.sleep(gap)
                _tr_last[0] = time.time()
            out = fn(text)
        except Exception as e:
            if "429" in str(e):
                _tr_cool[fn.__name__] = time.time() + 15 * 60
                log("الترجمة (%s): 429، راحة 15 دقيقة" % fn.__name__)
            else:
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
    elif time.time() < max(_tr_cool.values() or [0]) and all(time.time() < _tr_cool.get(f.__name__, 0) for f in fns):
        pass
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


_TR_CONFIRM = ("here we go", "done deal", "agree deal", "official", "completes", "completed", "signs ", "signed", "joins ", "unveiled", "agreed", "agrees", "confirmed")
_TR_NOT = ("linked", "target", "interest", "eyes ", "eye ", "talks", "could", "set to", "close to", "considering", "monitoring", "keen", "want ", "wants", "rumour", "papers", "bid", "approach", "hopes")
_TR_TRUSTED = ("bbc", "بي بي سي", "sky", "سكاي", "guardian", "الجارديان", "athletic", "أتليتيك", "espn", "telegraph", "the times", "fabrizio", "romano", "فابريزيو", "premier league", "الدوري الإنجليزي", "independent", "إندبندنت")


def _transfer_confirmed_ok(title, src):
    t = title.lower()
    if not any(w in t for w in _TR_CONFIRM):
        return False
    if any(w in (" " + t) for w in _TR_NOT) and "here we go" not in t and "official" not in t and "done deal" not in t:
        return False
    sl = (src or "").lower()
    return any(w in sl for w in _TR_TRUSTED)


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


def _top5_big(title):
    """صفقة كبيرة بس: خبر مؤكد (here we go / رسمي)، أو مبلغ 40 مليون+ أو رقم قياسي."""
    t = title.lower()
    if any(w in t for w in ("here we go", "done deal", "official", "completes", "completed", "agreed", "agrees", "agree deal", "signs", "unveiled", "record")):
        return True
    for m in re.finditer(r"[£€$]\s?(\d+(?:\.\d+)?)\s?(m|million|bn|billion)?", t):
        v = float(m.group(1))
        if (m.group(2) or "").startswith("b"):
            return True
        if v >= 40:
            return True
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s?(?:m|million)\b", t):
        if float(m.group(1)) >= 40:
            return True
    return False


def _top5_transfer(title, desc=""):
    """انتقالات من أي دوري من الخمسة الكبار (إسباني، إيطالي، ألماني، فرنسي) بتتنشر حتى لو مش دوري إنجليزي."""
    t = (title + " " + desc).lower()
    if any(w in t for w in ("women", "wsl", "u21", "u18", "u23", "للسيدات")):
        return False
    if not is_transfer(title):
        return False
    if not _top5_big(title):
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


_feed_bad = {}       # url -> [عدد الفشل، وقت الرجوع]
_feed_host_cool = {}


def fetch_feed(url):
    """فيد RSS مع باك أوف: فيد بيفشل (مش XML، 403، ...) بيتسكت له 30 دقيقة وبيزيد لحد 6 ساعات؛ جوجل 429 بيريّح الهوست 5 دقايق. وقت الراحة بيرجع [] من غير ضوضاء."""
    _beat()
    host = urllib.parse.urlparse(url).netloc
    now = time.time()
    if now < _feed_host_cool.get(host, 0):
        return []
    bad = _feed_bad.get(url)
    if bad and now < bad[1]:
        return []
    try:
        return _fetch_feed_raw(url)
    except Exception as e:
        if "429" in str(e):
            _feed_host_cool[host] = now + 5 * 60
            if now - _feed_host_cool.get(host + "#log", 0) > 600:
                _feed_host_cool[host + "#log"] = now
                log("فيد %s: 429، راحة 5 دقايق" % host)
            return []
        n = (bad[0] if bad else 0) + 1
        _feed_bad[url] = [n, now + min(30 * 2 ** (n - 1), 360) * 60]
        if n <= 2:
            log("فيد %s فشل (%s)، هيتسكت له %d دقيقة" % (host, str(e)[:50], min(30 * 2 ** (n - 1), 360)))
        return []


def _fetch_feed_raw(url):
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
        return "%s\n%s\n🌐 ترجمة آلية، وممكن تغلط في الأسماء\n🇬🇧 الأصل: %s\n🔗 %s" % (
            tag, ar, item["title"], item["link"])
    return "%s\n%s\n🔗 %s" % (tag, item["title"], item["link"])


def _item_key(it):
    return hashlib.sha1(it["title"].lower().encode("utf-8")).hexdigest()[:16]


def poll_feeds(force=False):
    now = time.time()
    if not force and now - state.get("feed_last", 0) < FEED_MINUTES * 60:
        return
    state["feed_last"] = now
    seen = state.setdefault("feed_seen", {})
    queue = state.setdefault("feed_queue", [])
    first = not state.get("feed_seeded") and not _catchup()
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
            if _catch_old(it):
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
            if is_transfer(it["title"]) and kind != "coach" and not _transfer_confirmed_ok(it["title"], name):
                continue          # طلب كريم: الانتقالات المؤكدة بس (مستوى Here we go) ومن مصادر موثوقة بس
            if news_importance(it["title"]) == 0 and not leak_avail_rows(it["title"]) and not (kind == "coach" and is_transfer(it["title"])):
                continue          # أخبار المدرب: انتقالات أو مهم (عاجل/إصابة/غياب) بس
            queue.append({"imp": news_importance(it["title"]), "title": it["title"], "link": it["link"], "source": name, "author": it.get("author", ""),
                          "desc": it.get("desc", ""), "kind": kind, "pub": it["pub"] or now})
    state["feed_seeded"] = True
    for k in [k for k, v in seen.items() if now - v > 14 * 86400]:
        del seen[k]
    queue.sort(key=lambda q: q["pub"])
    del queue[:-60]       # الطابور الأحدث بس
    save_state()



# ----------------------- صور اللاعيبة (صور FPL الرسمية بس) + ملخص كل كام ساعة -----------------------
import unicodedata
PHOTO_URL = "https://resources.premierleague.com/premierleague25/photos/players/110x140/%s.png"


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
        ok = any((" " + w + " ") in nt for w in _team_words(bs, el["team"])) or (first and (" " + first + " ") in nt) or len(key) >= 5
        if ok:
            found[el["id"]] = el
    if len(found) != 1:
        return None
    el = next(iter(found.values()))
    return (el["web_name"], str(el["code"]))


def _brand_im(im):
    """أي صورة خارجية (لاعيب/مدرب) بتتحط على خلفية كارتنا ومعاها لوجو قناة كريم، فمفيش صورة بتنزل من غير لوجو."""
    from PIL import Image
    ensure_cards()
    cv = _canvas(1000, 1000)
    r = min(820 / im.width, 800 / im.height)
    im = im.convert("RGBA").resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    cv.alpha_composite(im, (500 - im.width // 2, 580 - im.height // 2))
    return _png(cv)


def _brand_bytes(b):
    try:
        import io
        from PIL import Image
        return _brand_im(Image.open(io.BytesIO(b)))
    except Exception as e:
        log("لوجو على الصورة: %s" % e)
        return b


def send_photo(photo_code, caption, chat=None):
    target = chat if chat is not None else bound_chat()
    if not target:
        return None
    try:
        _im = _photo(photo_code)
        if _im is not None:
            _res = send_card_png(_brand_im(_im), caption, chat=target, nofp=True)
            if _res and _res.get("ok"):
                log("🖼️ " + caption.split("\n")[0][:80])
                state["last_post"] = time.time()
                time.sleep(1.1)
                return _res
    except Exception as e:
        log("صورة بلوجو: %s" % e)
    res = tg_call("sendPhoto", {"chat_id": target, "photo": PHOTO_URL % photo_code, "caption": caption[:1000]})
    if res and res.get("ok"):
        log("🖼️ " + caption.split("\n")[0][:80])
        state["last_post"] = time.time()
    time.sleep(1.1)
    return res


_wiki_cache = {}
_COACH_RE = re.compile(r"football (manager|coach)|soccer (manager|coach)|head coach|manager of", re.I)


_URGENT_LEAD = re.compile(r"^(?:\s*(?:🚨|⚠️|🔴|❗|‼️|📢|عاجل|عاجلاً|خبر عاجل|breaking|urgent)\s*[:：\-–—]?\s*)+", re.I)


def _one_urgent_prefix(text):
    """بادئة "عاجل" مرة واحدة بس: بنشيل أي تكرار من أول النص وبعدين نحط واحدة لو كان فيه عاجل (كريم 11 ديسمبر)."""
    if not text:
        return text
    t = text
    had = bool(_URGENT_LEAD.match(t))
    t2 = _URGENT_LEAD.sub("", t)
    if t2 != t:
        t = t2
        while True:
            t3 = _URGENT_LEAD.sub("", t)
            if t3 == t:
                break
            t = t3
    return ("🚨 عاجل: " + t) if had else t


# كلمات معناها إن النادي اللي بعدها خصم مش نادي الخبر
_OPP_RE = re.compile(r"(?:against|vs\.?|versus|ahead of|face|faces|facing|host|hosts|visit|visits|clash|trip to|take on|takes on|preview|meeting)\s+(?:the\s+)?", re.I)


def _title_club(title):
    """النادي اللي الخبر عنه نفسه، مش الخصم: بنقطع العنوان عند أول كلمة خصم."""
    bs = fpl_cache.get("bs")
    if not bs or not title:
        return None
    m = _OPP_RE.search(title)
    head = title[:m.start()] if m else title
    try:
        return _club_tid(head, bs)
    except Exception:
        return None


def _news_player_el(title):
    """لاعيب FPL واحد متأكد منه للصورة: الاسم الكامل، أو اسم عيلة مش مشترك + (اسمه الأول أو ناديه)،
    ولو العنوان فيه نادي لازم يكون ناديه هو. غير كده None — مفيش صورة غلط (كريم 11 ديسمبر)."""
    bs = fpl_cache.get("bs")
    if not bs or not title:
        return None
    try:
        pls = _players_in_text(title)
    except Exception:
        return None
    if len(pls) != 1:
        return None
    el = next((e for e in bs["elements"] if str(e["code"]) == str(pls[0][1])), None)
    if not el:
        return None
    ct = _title_club(title)
    if ct and el["team"] != ct[0]:
        return None                      # العنوان عن نادي تاني: الاسم المشترك مش هو
    tl = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ']", " ", _norm(title))) + " "
    full = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ]", " ", _norm(el["first_name"] + " " + el["second_name"]))).strip()
    if full and (" " + full + " ") in tl:
        return el
    fn = re.sub(r"[^a-z0-9\- ]", "", _norm(el["first_name"])).strip()
    if fn and len(fn) >= 3 and (" " + fn + " ") in tl:
        return el
    if ct and ct[0] == el["team"]:
        return el
    return None


def _wiki_club_ok(sm, title):
    """لو العنوان بيسمّي نادي، لازم النادي يكون مذكور في ملخص صفحة ويكيبيديا، وإلا الصورة مش متحققة."""
    bs = fpl_cache.get("bs")
    if not bs:
        return True
    try:
        ct = _club_tid(title, bs)
    except Exception:
        ct = None
    if not ct:
        return True
    name = next((t["name"] for t in bs["teams"] if t["id"] == ct[0]), "")
    al = CLUB_ALIASES.get(name) or (None, [])
    ex = " " + _norm(sm.get("extract") or "") + " "
    return any(w and (" " + w.lower() + " ") in ex for w in al[1])


def _cap_tokens(title, bs):
    """كلمات بحرف كابيتال في العنوان (محتمل اسم مدرب/شخص) من غير أسماء الأندية والكلمات العامة."""
    skip = set()
    if bs:
        for t in bs["teams"]:
            for w in _team_words(bs, t["id"]):
                skip.update(w.split())
    skip |= {"premier", "league", "fpl", "bbc", "sky", "sports", "united", "city", "official", "breaking", "exclusive", "latest",
             "england", "manager", "boss", "coach", "head", "new", "the", "how", "why", "what", "who", "when", "here", "gameweek"}
    out = []
    for w in re.findall(r"[A-ZÀ-Þ][A-Za-zÀ-ÿ'\-]{3,}", title):
        if _norm(w) not in skip and w not in out:
            out.append(w)
    return out[:3]


def _wiki_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "koora-bot/1.0 (football news bot; contact via Telegram channel)", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def coach_photo(title):
    """صورة مدرب من ويكيبيديا (صورة ثابتة من صفحته)، لو في العنوان اسم مدرب كورة بثقة. بيرجع bytes أو None."""
    bs = fpl_cache.get("bs")
    cands = [n for n in _wiki_player_names(title, bs) if len(n.split()) >= 2]
    for tok in cands:
        key = _norm(tok)
        if key in _wiki_cache:
            url = _wiki_cache[key]
        else:
            url = None
            try:
                q = urllib.parse.quote("%s football manager" % tok)
                d = _wiki_json("https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=%s&srlimit=3&format=json" % q)
                for hit in (d.get("query") or {}).get("search", []):
                    ttl = hit.get("title", "")
                    if key not in _norm(ttl):
                        continue
                    sm = _wiki_json("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(ttl.replace(" ", "_")))
                    if _COACH_RE.search(sm.get("description") or "") and _wiki_club_ok(sm, title) and (sm.get("thumbnail") or {}).get("source"):
                        url = sm["thumbnail"]["source"]
                        break
            except Exception as e:
                log("صورة مدرب %s: %s" % (tok, e))
            if url:
                _wiki_cache[key] = url          # الفشل المؤقت مش بيتكاش: نحاول تاني
        if url:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "koora-bot/1.0 (football news bot)"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    data = r.read()
                if data and len(data) > 2000:
                    return data
            except Exception as e:
                log("تحميل صورة مدرب: %s" % e)
    return None


_PLAYER_RE = re.compile(r"footballer|soccer player|goalkeeper|striker|midfielder|defender|winger|forward", re.I)
_wiki_pl_cache = {}


def _wiki_player_names(title, bs):
    """أسماء أشخاص محتملة من العنوان (كلمات بحرف كابيتال متجاورة، من غير أسماء الأندية والكلمات العامة): الأطول الأول."""
    skip = set()
    if bs:
        for t in bs["teams"]:
            for w in _team_words(bs, t["id"]):
                skip.update(w.split())
    skip |= {"premier", "league", "fpl", "bbc", "sky", "sports", "united", "city", "official", "breaking", "exclusive", "latest",
             "england", "manager", "boss", "coach", "head", "new", "the", "how", "why", "what", "who", "when", "here", "gameweek",
             "barcelona", "madrid", "real", "atletico", "bayern", "juventus", "milan", "inter", "psg", "liga", "serie", "bundesliga",
             "champions", "europa", "cup", "world", "euro", "fifa", "uefa", "january", "february", "december", "november",
             "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "club", "star", "striker", "midfielder",
             "defender", "goalkeeper", "winger", "forward", "captain", "confirms", "confirmed", "says", "after", "ahead", "return", "injury"}
    out, cur = [], []
    for w in re.findall(r"[A-ZÀ-Þ][A-Za-zÀ-ÿ'\-]+|[a-zà-ÿ]+", title):
        if w[0].isupper() and _norm(w) not in skip and len(w) >= 3:
            cur.append(w)
        else:
            if cur:
                out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    names = [" ".join(c[:3]) for c in sorted(out, key=lambda c: -len(c))]
    return names[:3]


def player_photo_wiki(title):
    """صورة لاعب مش في الدوري الإنجليزي من ويكيبيديا (صورة صفحته): الاسم لازم يتطابق مع عنوان الصفحة ووصفها لاعب كورة. بيرجع bytes أو None."""
    bs = fpl_cache.get("bs")
    for nm in _wiki_player_names(title, bs):
        key = _norm(nm)
        if key in _wiki_pl_cache:
            url = _wiki_pl_cache[key]
        else:
            url = None
            try:
                toks = [t_ for t_ in key.split() if len(t_) >= 3]
                d = _wiki_json("https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch=%s&srlimit=4&format=json" % urllib.parse.quote(nm + " footballer"))
                for hit in (d.get("query") or {}).get("search", []):
                    ttl = hit.get("title", "")
                    nt = _norm(ttl)
                    if not toks or not all(t_ in nt for t_ in toks):
                        continue
                    sm = _wiki_json("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(ttl.replace(" ", "_")))
                    if _PLAYER_RE.search(sm.get("description") or "") and not _COACH_RE.search(sm.get("description") or "") \
                            and _wiki_club_ok(sm, title) and (sm.get("thumbnail") or {}).get("source"):
                        url = sm["thumbnail"]["source"]
                        break
            except Exception as e:
                log("صورة لاعب ويكيبيديا %s: %s" % (nm, e))
            if url:
                _wiki_pl_cache[key] = url
        if url:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "koora-bot/1.0 (football news bot)"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    data = r.read()
                if data and len(data) > 2000:
                    return data
            except Exception as e:
                log("تحميل صورة لاعب: %s" % e)
    return None


_BOOT_T = time.time()
CATCHUP_FROM = 1796308620      # 2026-12-03 16:37 بتوقيت القاهرة (14:37 UTC): وقت ما البوت وقف. تعويض لمرة واحدة بس
CATCHUP_WIN = 40 * 60


def _catchup():
    """أول 40 دقيقة بعد التشغيل: الأخبار/التسريبات اللي نزلت من وقت الوقوف لحد دلوقتي بتنزل (ومفيش حاجة أقدم منه)."""
    return False    # كريم 6 ديسمبر: مفيش كاتش أب خالص — أي حاجة نزلت قبل التشغيل مبتتعادش أبدًا


def _catch_old(it):
    return _catchup() and not (it.get("pub") and it["pub"] >= CATCHUP_FROM)


BUILD_SIG = "v50-2026-12-11br"      # بيتغيّر مع كل تعديل: أول تشغيل بعده بيسجّل الطابور القديم بصمت


def _news_send_ok(it):
    """فلتر النشر النهائي (بيشتغل وقت الإرسال وعلى الطابور القديم بعد أي تحديث): مؤتمر حقيقي أو انتقالات أو خبر مهم (عاجل/إصابة/غياب) بس."""
    title = it.get("title", "")
    if it.get("presser") and it.get("presser_only"):
        return True
    if it.get("transfer") or is_transfer(title):
        return True
    if (it.get("presser") or is_presser(title)) and not is_manager_story(title):
        return True
    if leak_avail_rows(title):
        return True                       # خبر جاهزية/غياب: حقيقة عن لاعيب بعينه، مش عنوان فاضي
    if news_importance(title) > 0 and _news_substantive(it):
        return True
    return False


def _hist_ok():
    """التاريخ معروف (من الجيست أو من القناة)؟ لو لأ: مفيش أي بوست غير أحداث الماتشات الحية لمدة 3 ساعات. الشك = سكوت."""
    if not state.get("no_hist"):
        return True
    if time.time() > (state.get("no_hist_until") or 0):
        state.pop("no_hist", None)
        log("انتهت فترة الشك في التاريخ: النشر العادي رجع (بصمات الجلسة اتملت)")
        return True
    return False


def _news_substantive(it):
    """خبر كامل مش عنوان فاضي: مؤتمر حقيقي، أو انتقال مؤكد، أو عاجل، أو عنوان ومعاه ملخص حقيقي من المصدر."""
    if it.get("presser") or it.get("transfer"):
        return True
    if (it.get("imp") or 0) >= 2:
        return True
    return len((it.get("desc") or "").strip()) >= 110


def _gw_talk_from(bs):
    """الجولة الجاية ممنوع الكلام عنها لحد اليوم اللي بعد نهاية آخر ماتش في الجولة الحالية. بيرجع وقت السماح (UTC) أو None."""
    bs = bs or fpl_cache.get("bs")
    if not bs:
        return None
    try:
        fx = _fx_all()
    except Exception:
        return None
    now = datetime.now(timezone.utc)
    by_ev = {}
    for f in fx:
        if not f.get("kickoff_time"):
            continue
        try:
            ko = datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00"))
        except Exception:
            continue
        by_ev.setdefault(f.get("event"), []).append((ko, f))
    cur, last_ko = None, None
    for ev, fl in by_ev.items():
        started = [ko for ko, _f in fl if ko <= now]
        if started and (last_ko is None or max(ko for ko, _f in fl) > last_ko):
            cur, last_ko = ev, max(ko for ko, _f in fl)
    if cur is None:
        return None
    fl = by_ev[cur]
    all_fin = all(f.get("finished") or f.get("finished_provisional") for _ko, f in fl)
    if not all_fin or now < last_ko:
        return now + timedelta(days=365)                 # الجولة لسه شغالة: الكلام عن الجاية ممنوع تمامًا
    end_day = (last_ko + timedelta(hours=3)).date()      # نهاية الماتش تقريبًا
    return datetime.combine(end_day + timedelta(days=1), datetime.min.time(), tzinfo=timezone.utc)


def _news_gw_ok(title, bs=None):
    """طلب كريم: ممنوع أي خبر عن الجولة الجاية (معاينات/تشكيلات/إصابات لماتشاتها) لحد اليوم اللي بعد نهاية الجولة الحالية."""
    bs = bs or fpl_cache.get("bs")
    if not bs:
        return True
    try:
        allowed = _gw_talk_from(bs)
    except Exception:
        return True
    now = datetime.now(timezone.utc)
    if not allowed or now >= allowed:
        return True
    rows = leak_avail_rows(title, bs)
    t = " " + title.lower()
    prev = any(w in t for w in ("preview", "predicted", "line-up", "lineup", "team news", "ahead of", " vs ", " v "))
    if not rows and not prev:
        return True                                      # أخبار عامة (انتقالات/إقالات): مش مربوطة بجولة
    cur = next((e for e in bs["events"] if e.get("is_current")), None)
    if not cur:
        return False                                     # بين جولتين وقبل اليوم التالي: كلام الجاية يستنى
    try:
        fx = _fx_all()
    except Exception:
        return True
    hot = set()
    for f in fx:
        if f.get("event") != cur["id"] or not f.get("kickoff_time") or f.get("finished") or f.get("finished_provisional"):
            continue
        try:
            if datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00")) > now:
                hot.add(f["team_h"]); hot.add(f["team_a"])
        except Exception:
            pass
    if rows:
        return any(e["team"] in hot for e, _st in rows)
    return any(t_["id"] in hot and any(w in t for w in _team_words(bs, t_["id"])) for t_ in bs["teams"])


def _players_in_text(title, limit=6):
    """كل اللاعيبة المعروفين المذكورين في العنوان (بثقة): [(web_name, code)] من غير تكرار."""
    bs = fpl_cache.get("bs")
    if not bs:
        return []
    nt = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ']", " ", _norm(title))) + " "
    orig = re.findall(r"[A-Za-zÀ-ÿ\-']+", title)
    full, sur = {}, {}
    for el in bs["elements"]:
        fnm = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ]", " ", _norm(el["first_name"] + " " + el["second_name"]))).strip()
        sn = re.sub(r"[^a-z0-9\- ]", "", _norm(el["second_name"])).strip()
        wn = re.sub(r"[^a-z0-9\- ]", "", _norm(el["web_name"])).strip()
        full.setdefault(fnm, []).append(el)
        for key in {sn, wn}:
            if len(key) >= 4 and " " not in key and key not in STOP_SHORT:
                sur.setdefault(key, []).append(el)
    found, seen_ids = [], set()
    for fnm, els in full.items():
        if len(els) == 1 and " " in fnm and (" " + fnm + " ") in nt and els[0]["id"] not in seen_ids:
            found.append(els[0]); seen_ids.add(els[0]["id"])
    fnw = set()                                  # كلمات الأسماء الكاملة اللي اتطابقت: اسم عيلة جزء منها ما يتحسبش لاعيب تاني
    for e_ in found:
        fnw.update(re.sub(r"[^a-z0-9\- ]", " ", _norm(e_["first_name"] + " " + e_["second_name"])).split())
    for key, els in sur.items():
        if len(els) != 1 or (" " + key + " ") not in nt or key in fnw:
            continue
        el = els[0]
        if el["id"] in seen_ids:
            continue
        raw = [w for w in orig if _norm(w) == key]
        if not (raw and any(w[:1].isupper() for w in raw)):
            continue
        first = _norm(el["first_name"]).split(" ")[0] if el["first_name"] else ""
        ok = any((" " + w + " ") in nt for w in _team_words(bs, el["team"])) or (first and (" " + first + " ") in nt) or len(key) >= 5
        if ok:
            found.append(el); seen_ids.add(el["id"])
    for el in bs["elements"]:                        # أسماء عيلة مركبة (van de Ven, van Hecke...)
        wn = re.sub(r"[^a-z0-9\- ]", "", _norm(el["web_name"])).strip()
        if " " not in wn or len(wn) < 6 or el["id"] in seen_ids:
            continue
        if (" " + wn + " ") in nt:
            found.append(el); seen_ids.add(el["id"])
    return [(e["web_name"], str(e["code"])) for e in found[:limit]]


def send_item(text, title, transfer):
    """كل خبر: صورة اللاعيب نفسه بس — من FPL لو في الدوري، أو بحث متحقق من ويكيبيديا.
    مش متأكدين من الصورة = الخبر ينزل من غير صورة (كريم 11 ديسمبر)."""
    try:
        _aw = award_post(text, title=title)          # خبر فوز بجايزة = كارت الجايزة الاحتفالي
        if _aw and _aw.get("ok"):
            return _aw
    except Exception as e:
        log("كارت الجايزة (خبر): %s" % e)
    text = _one_urgent_prefix(_news_names_fix(text, title))
    try:
        if not fpl_cache.get("bs"):
            fpl_bootstrap()
        pls = _players_in_text(title)
    except Exception as e:
        log("مطابقة اللاعييب: %s" % e)
        pls = []
    el = _news_player_el(title)
    if el:
        res = send_photo(el["code"], text)
        if res and res.get("ok"):
            return res
        log("صورة اللاعيب فشلت، بجرب ويكيبيديا")
    elif len(pls) > 1:
        try:
            img = award_card(text.split("\n")[0], pls)
        except Exception as e:
            log("كارت اللاعيبة: %s" % e)
            img = None
        if img:
            res = send_card_png(img, text, nofp=True)
            if res and res.get("ok"):
                state["last_post"] = time.time()
                return res
    if not el:
        img = None
        try:
            img = player_photo_wiki(title)     # بحث فعلي عن صورة اللاعيب نفسه، ومتحقق من الاسم والنادي
        except Exception as e:
            log("صورة لاعب (ويكيبيديا): %s" % e)
            img = None
        if not img:
            try:
                img = coach_photo(title)       # مدرب: الاسم الكامل + وصف مدرب + نفس النادي
            except Exception as e:
                log("صورة المدرب: %s" % e)
                img = None
        if img:
            res = send_card_png(_brand_bytes(img) if isinstance(img, (bytes, bytearray)) else img, text, nofp=True)
            if res and res.get("ok"):
                state["last_post"] = time.time()
                return res
            log("صورة ويكيبيديا فشلت، هبعت نص")
    return send(text)


# ----------------------- جوايز الدوري الرسمية (موقع الدوري نفسه): ترشيحات وفايزين بصورهم -----------------------
AWARD_POLL_SEC = 30 * 60
AWARD_QUERIES = [
    '"player of the month" OR "manager of the month" site:premierleague.com',
    '"goal of the month" OR "save of the month" site:premierleague.com',
    '"player of the season" OR "young player of the season" OR "monthly award winners" site:premierleague.com',
    '"golden glove" OR "golden boot" OR "playmaker" OR "goal of the season" OR "save of the season" site:premierleague.com',
]
AWARD_RE = re.compile(r"(player of the month|manager of the month|goal of the month|save of the month|player of the season|young player of the season|monthly award winners|player of the matchweek|team of the week|golden glove|golden boot|playmaker of the season|goal of the season|save of the season|premier league awards|goalkeeper of the month)", re.I)
AWARD_BAD = re.compile(r"\b(wsl|women'?s|pl2|premier league 2|u21|u18|academy|pfa|scotland|scottish)\b", re.I)
AWARD_NOM_RE = re.compile(r"(nominees?|shortlist|vote|voting|nominated|contenders)", re.I)


def _bing_news(query):
    """بحث أخبار بينج (RSS) عن مقالات موقع الدوري الرسمي: بيرجع العنوان ولينك المقال المباشر والتاريخ."""
    url = "https://www.bing.com/news/search?q=%s&format=rss&count=20" % urllib.parse.quote(query)
    out = []
    for it in fetch_feed(url):
        link = it["link"]
        m = re.search(r"[?&]url=([^&]+)", link)
        if m:
            link = urllib.parse.unquote(m.group(1))
        if "premierleague.com" not in link:
            continue
        it["link"] = link
        out.append(it)
    return out


def _award_names(link, limit=8):
    """أسامي المرشحين/الفايزين من صفحة المقال (الأسماء بولد)، متطابقة مع لاعيبة FPL."""
    try:
        req = urllib.request.Request(link, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read()
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        html = raw.decode("utf-8", "replace")
    except Exception as e:
        log("صفحة الجايزة: %s" % e)
        return []
    names = []
    for blk in re.findall(r"<strong[^>]*>(.*?)</strong>", html, re.S):
        m = re.sub(r"<[^>]+>", "", blk)                                 # شيل أي تاج جوه (لينكات اللاعيبة بتكسر الاسم)
        nm = re.split(r"[(]|\sP\d", m)[0].strip()                     # الاسم قبل "(النادي)" وقبل إحصائيات زي "P3 W2"
        if not re.match(r"^[A-ZÀ-Þ][A-Za-zÀ-ÿ''.\- ]{2,32}$", nm):
            continue
        if _norm(nm) in ("premier league", "ea sports", "the scout", "vote now"):
            continue
        try:
            mp = match_player(nm) or match_player(m.strip())
        except Exception:
            mp = None
        if mp and mp[0] not in [n for n, _c in names]:
            names.append(mp)
        if len(names) >= limit:
            break
    return names


def award_card(title_ar, people):
    """كارت الجايزة: صور اللاعيبة في جريد + العنوان فوق."""
    if not ensure_cards():
        return None
    from PIL import Image, ImageDraw
    import io
    imgs = []
    for nm, code in people[:12]:
        im = _photo(code, (230, 290))
        if im is not None:
            imgs.append((nm, im))
    if not imgs:
        return None
    cols = min(4, len(imgs))
    rows = (len(imgs) + cols - 1) // cols
    W = 1080
    cw = W // cols
    ch = 340
    lines = _wrap(title_ar, "b", 44, W - 80, 3)
    ty = 215                                          # أول سطر تحت اللوجو + بيل القناة (بيخلصوا عند ~180)
    top = ty + 26 + (len(lines) - 1) * 56 + 42
    H = top + rows * ch + 50
    img = Image.new("RGBA", (W, H), (13, 17, 23, 255))
    d = ImageDraw.Draw(img)
    yy = ty
    for ln in lines:
        _t(d, (W // 2, yy), ln, "b", _fit(ln, "b", 44, W - 80, 26), C_GREEN, "mm")
        yy += 56
    for i, (nm, im) in enumerate(imgs):
        x = (i % cols) * cw + cw // 2
        y = top + (i // cols) * ch
        _paste(img, im, (x, y + ch // 2 - 18), "mm")
        _t(d, (x, y + ch - 30), nm, "b", _fit(nm, "b", 30, cw - 24, 20), C_WHITE, "mm")
    img = _brand_mark(img)
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "PNG")
    return buf.getvalue()


def poll_awards(force=False):
    """جوايز الدوري الرسمية (لاعب/مدرب/جول/سيف الشهر والموسم + فائز الجولة الرسمي لو اتنشر): مرة واحدة لكل مقال، وبصور اللاعيبة."""
    now = time.time()
    if not force and now - state.get("award_last", 0) < AWARD_POLL_SEC:
        return
    state["award_last"] = now
    seen = state.setdefault("award_seen", {})
    first = not state.get("award_seeded")
    posted = 0
    for q in AWARD_QUERIES:
        try:
            items = _bing_news(q)
        except Exception as e:
            log("جوايز (بحث): %s" % e)
            continue
        for it in items:
            title = it["title"]
            if not AWARD_RE.search(title) or AWARD_BAD.search(title):
                continue
            m = re.search(r"/news/(\d+)/", it["link"])
            key = m.group(1) if m else _item_key(it)
            if key in seen:
                continue
            if it["pub"] and now - it["pub"] > 7 * 86400:
                seen[key] = now
                continue
            if news_held():
                continue                                   # أثناء ماتش: نسيبها للدورة الجاية من غير تسجيل
            seen[key] = now
            if first:
                continue                                   # أول تشغيل: تسجيل بس
            ar = None
            try:
                ar = ar_or_none(title)
            except Exception:
                pass
            ttl = ar or title
            cap = ("🏆 " + ttl)
            try:
                names = _award_names(it["link"])
            except Exception as e:
                log("جوايز (أسماء): %s" % e)
                names = []
            if len(names) == 1:                          # فايز واحد = كارت الجايزة الاحتفالي
                try:
                    _ar_post = award_post(ttl, title=title, link=it["link"])
                    if _ar_post and _ar_post.get("ok"):
                        posted += 1
                        state["last_post"] = time.time()
                        time.sleep(2)
                        continue
                except Exception as e:
                    log("كارت الجايزة (رسمي): %s" % e)
            img = None
            if names:
                try:
                    img = award_card(ttl, names)          # الإيموجي بيبوّظ الخط في الصورة: العنوان من غيره، وهو في الكابشن
                except Exception as e:
                    log("كارت الجوايز: %s" % e)
            res = None
            if img:
                res = send_card_png(img, cap, nofp=True)
            if not (res and res.get("ok")):
                res = send_item(cap, title, True)          # لو الكارت فشل: صورة اللاعيب/المدرب أو نص زي الأخبار
            if res and res.get("ok"):
                posted += 1
                state["last_post"] = time.time()
            time.sleep(2)
    if first:
        state["award_seeded"] = True
    save_state()
    for k_ in [k_ for k_, ts_ in seen.items() if now - ts_ > 30 * 86400]:
        del seen[k_]


CLUB_POTM_DOMAINS = ["arsenal.com", "avfc.co.uk", "afcb.co.uk", "brentfordfc.com", "brightonandhovealbion.com",
                     "chelseafc.com", "ccfc.co.uk", "cpfc.co.uk", "evertonfc.com", "fulhamfc.com",
                     "wearehullcity.co.uk", "itfc.co.uk", "leedsunited.com", "liverpoolfc.com", "mancity.com",
                     "manutd.com", "newcastleunited.com", "nottinghamforest.co.uk", "tottenhamhotspur.com", "safc.com"]
CLUB_POTM_RE = re.compile(r"player of the month|potm", re.I)
CLUB_POTM_WIN = re.compile(r"\b(wins?|won|named|crowned|claims?|scoops?|voted|fans (?:vote|name|choose|pick))\b|\bwinner", re.I)
CLUB_POTM_BAD = re.compile(r"\b(women'?s?|wsl|u21|u18|u19|u23|pl2|academy|vote for|have your say|nominat\w*|shortlist\w*|premier league player of the month|sky bet|pfa|supporters'? association)\b", re.I)
CLUB_POTM_SEC = 60 * 60


def _club_potm_host_ok(link):
    try:
        h = urllib.parse.urlparse(link).netloc.lower()
    except Exception:
        return False
    return any(h == d or h.endswith("." + d) for d in CLUB_POTM_DOMAINS)


def poll_club_potm(force=False):
    """لاعب الشهر بتاع كل نادي من موقع النادي الرسمي نفسه (الفايز بس، رجال بس)، مرة واحدة لكل مقال، بصورة اللاعب."""
    now = time.time()
    if not force and now - state.get("cpotm_last", 0) < CLUB_POTM_SEC:
        return
    state["cpotm_last"] = now
    seen = state.setdefault("cpotm_seen", {})
    first = not state.get("cpotm_seeded")
    ok_any = False
    for i in range(0, len(CLUB_POTM_DOMAINS), 5):
        grp = CLUB_POTM_DOMAINS[i:i + 5]
        q = '"player of the month" (' + " OR ".join("site:" + d for d in grp) + ")"
        url = "https://www.bing.com/news/search?q=%s&format=rss&count=20" % urllib.parse.quote(q)
        try:
            items = fetch_feed(url)
            ok_any = True
        except Exception as e:
            log("لاعب الشهر (نادي): %s" % e)
            continue
        for it in items:
            link = it["link"]
            m = re.search(r"[?&]url=([^&]+)", link)
            if m:
                link = urllib.parse.unquote(m.group(1))
            title = it["title"]
            if not _club_potm_host_ok(link):
                continue
            if not CLUB_POTM_RE.search(title) or not CLUB_POTM_WIN.search(title) or CLUB_POTM_BAD.search(title):
                continue
            if "/women" in link.lower():
                continue
            key = link
            if key in seen:
                continue
            if not it["pub"] or now - it["pub"] > 5 * 86400:
                seen[key] = now
                continue
            if news_held():
                continue
            seen[key] = now
            if first:
                continue
            try:
                ar = ar_or_none(title)
            except Exception:
                ar = None
            cap = "🏆 " + (ar or title)
            res = None
            try:
                res = award_post(cap, title=title)        # كارت الجايزة الاحتفالي
            except Exception as e:
                log("كارت الجايزة (النادي): %s" % e)
            if not (res and res.get("ok")):
                try:
                    res = send_item(cap, title, True)
                except Exception as e:
                    log("لاعب الشهر (إرسال): %s" % e)
            if res and res.get("ok"):
                state["last_post"] = time.time()
                log("🏆 لاعب الشهر نزل: %s" % title)
            time.sleep(2)
    if first and ok_any:
        state["cpotm_seeded"] = True
    save_state()
    for k_ in [k_ for k_, ts_ in seen.items() if now - ts_ > 30 * 86400]:
        del seen[k_]


def note_recent(title, link, source, transfer):
    r = state.setdefault("recent_all", [])
    r.append({"title": title, "link": link, "source": source, "t": time.time(), "tr": bool(transfer)})
    del r[:-60]


# ----------------------- مواجهات الماتشات الجاية: لاعيبة ضد الخصم + تاريخ الفريقين -----------------------
# كل بوست جديد (مفيش تكرار). المصادر: FPL الرسمي (لاعيبة، ماتشات الموسم، ملف اللاعيب)،
# وتاريخ المواجهات من football-data.co.uk (نتايج الدوري الإنجليزي آخر 10 مواسم، ملفات CSV مجانية).
MATCHUP_POSTS = False      # كريم: ملغي (بوستات "📊 قبل X ضد Y")
MATCHUP_EVERY_MIN = 40       # فاصل بوستات المواجهات لما مفيش أخبار (بالدقايق)
MATCHUP_DAYS = 4            # بيجهز ماتشات الأيام الجاية بس
PLAYERS_PER_TEAM = 1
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


BIG6 = ("Arsenal", "Man City", "Liverpool", "Chelsea", "Spurs", "Man Utd")


def _important_fx(bs, f):
    """ماتش مهم: فيه واحد من الستة الكبار، أو الاتنين في أول 8 في الترتيب."""
    nm = {t["id"]: t["name"] for t in bs["teams"]}
    if nm.get(f["team_h"]) in BIG6 or nm.get(f["team_a"]) in BIG6:
        return True
    try:
        tab = _real_table(bs, _fx_all())
        return tab[f["team_h"]][0] <= 8 and tab[f["team_a"]][0] <= 8
    except Exception:
        return False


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
        if now < k <= now + timedelta(days=MATCHUP_DAYS) and _important_fx(bs, f):
            cand.append((k, f))
    cand.sort(key=lambda x: x[0])
    if not cand:
        return None
    fx = _fx_all()
    seen = state.setdefault("mu_seen", {})
    ids = {str(f["id"]) for _, f in cand}
    for k in [k for k in seen if k.split("|")[0] not in ids]:
        del seen[k]
    kinds = ["form", "avail"]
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
        if len(_cards["fonts"]) > 90:                      # سقف لكاش الخطوط: كل مقاس نسخة في الذاكرة
            for k in list(_cards["fonts"]):
                if not isinstance(k, str):
                    del _cards["fonts"][k]
                if len(_cards["fonts"]) <= 50:
                    break
        try:
            lay = ImageFont.Layout.RAQM if _cards.get("raqm") else ImageFont.Layout.BASIC
            _cards["fonts"][key] = ImageFont.truetype(_cards["fonts"][kind], size, layout_engine=lay)
        except Exception:
            _cards["fonts"][key] = ImageFont.truetype(_cards["fonts"][kind], size)
    return _cards["fonts"][key]


def _glyph_safe(s):
    """حروف لاتينية بعلامات (í č ö ...) الخط مش بيرسمها: نشيل العلامات."""
    if any(0xC0 <= ord(c) <= 0x24F for c in s):
        import unicodedata as _u
        s = "".join(c for c in _u.normalize("NFKD", s) if not _u.combining(c))
        s = s.replace("ø", "o").replace("Ø", "O").replace("ð", "d").replace("đ", "d").replace("ł", "l").replace("ß", "ss").replace("æ", "ae")
    return s


def _shape(s):
    """تشكيل العربي: raqm (الاتجاه rtl) لو متاح، وإلا arabic_reshaper + bidi. بيرجع (النص، kwargs للرسم)."""
    if not _AR.search(s):
        return s, {}
    if _cards.get("raqm"):
        return s, {"direction": "rtl"}
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        r = arabic_reshaper.ArabicReshaper(configuration={"support_ligatures": False, "use_unshaped_instead_of_isolated": True})
        return get_display(r.reshape(s)), {}
    except Exception:
        return s, {}


def _t(d, xy, s, kind="b", size=40, fill=C_WHITE, anchor="la"):
    """نص (عربي أو إنجليزي). anchor: l/m/r + a/m/s. بيستخدم raqm لو متاح عشان العربي يتشكّل صح، وإلا reshaper+bidi."""
    s = _glyph_safe(str(s))
    f = _font(kind, size)
    s, kw = _shape(s)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, **kw)


def _w(s, kind, size):
    s = _glyph_safe(str(s))
    f = _font(kind, size)
    s, kw = _shape(s)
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
    grad = Image.new("RGB", (1, h))
    px = grad.load()
    for y in range(h):
        k = y / (h - 1)
        px[0, y] = tuple(int(C_BG1[i] + (C_BG2[i] - C_BG1[i]) * k) for i in range(3))
    img = grad.resize((w, h)).convert("RGBA")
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
        if len(_cards["photos"]) > 60:                     # سقف أصغر لكاش الصور: الرندر بيقع على 512 ميجا
            for k in list(_cards["photos"])[:20]:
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
    _t(d, (540, 70), title, "b", _fit(str(title), "b", 54, 780, 30), C_GREEN, "mm")      # العنوان بيصغر عشان ما يتقصش ولا يلمس اللوجو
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


LOGO_B64 = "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"
_logo_cache = {}


def _logo(w=130):
    """لوجو كريم (الشعار اللي في النص بس، من غير شعارات الدوري والأندية) بيتحط في نفس الركن في كل كارت."""
    if w not in _logo_cache:
        try:
            import base64
            import io
            from PIL import Image
            im = Image.open(io.BytesIO(base64.b64decode(LOGO_B64))).convert("RGBA")
            _logo_cache[w] = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        except Exception as e:
            log("اللوجو: %s" % e)
            _logo_cache[w] = None
    return _logo_cache[w]


BRAND_HANDLE = "@fantasy_FPL3"


def _brand_mark(img):
    """لوجو قناة كريم + اسمها (@fantasy_FPL3) نص واضح تحته، في الركن الشمال فوق، على كل صورة."""
    from PIL import ImageDraw
    img = img.convert("RGBA")
    lg = _logo(130)
    if lg is not None:
        img.alpha_composite(lg, (24, 12))
    try:
        f = _font("b", 26)
        d = ImageDraw.Draw(img)
        y0 = 12 + (lg.height if lg is not None else 0) + 4
        tw = d.textlength(BRAND_HANDLE, font=f)
        x0 = max(16.0, 24 + (130 - tw) / 2.0)
        d.rounded_rectangle((x0 - 10, y0, x0 + tw + 10, y0 + 34), radius=10, fill=(0, 0, 0, 190))
        d.text((x0, y0 + 17), BRAND_HANDLE, font=f, fill=(255, 255, 255, 255), anchor="lm")
    except Exception as e:
        log("اسم القناة على الصورة: %s" % e)
    return img


def _png(img):
    import io
    img = _brand_mark(img)
    b = io.BytesIO()
    img.convert("RGB").save(b, "JPEG", quality=82, optimize=True)      # JPEG بدل PNG: نفس الشكل، حجم أصغر ~٨ مرات (باقت تيليجرام/الرندر محدودة)
    return b.getvalue()


# ======================= كارت الجايزة (احتفالي) — كريم 11 ديسمبر 2026 =======================
# أي حد ياخد جايزة (لاعب/مدرب الشهر، هدف/تصدي الشهر، لاعب الموسم، الحذاء الذهبي، لاعب شهر النادي...)
# البوت بيعمل له كارت احتفالي: اسم الجايزة، الشهر، صورة اللاعيب، اسمه الكامل، وناديه — وكابشن باحتفال من غير مبالغة.
# مفيش تخمين: مش عارفين الفايز أو مش جايزة مؤكدة = مفيش كارت، والبوت بيرجع لطريقته القديمة.

AWARD_MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
AWARD_MONTHS_EN = {"january": "يناير", "february": "فبراير", "march": "مارس", "april": "أبريل", "may": "مايو",
                   "june": "يونيو", "july": "يوليو", "august": "أغسطس", "september": "سبتمبر", "october": "أكتوبر",
                   "november": "نوفمبر", "december": "ديسمبر",
                   "jan": "يناير", "feb": "فبراير", "mar": "مارس", "apr": "أبريل", "jun": "يونيو", "jul": "يوليو",
                   "aug": "أغسطس", "sep": "سبتمبر", "sept": "سبتمبر", "oct": "أكتوبر", "nov": "نوفمبر", "dec": "ديسمبر"}

# (مفتاح، ريجيكس، اسم الجايزة على الكارت، شهرية ولا موسمية) — الأخص الأول
AWARD_KINDS = [
    ("young_season", r"(young player of the season|افضل لاعب شاب|أفضل لاعب شاب|لاعب الموسم الشاب)", "أفضل لاعب شاب", "season"),
    ("player_season", r"(player of the season|لاعب الموسم|افضل لاعب في الموسم|أفضل لاعب في الموسم)", "أفضل لاعب في الموسم", "season"),
    ("goal_season", r"(goal of the season|هدف الموسم)", "أفضل هدف في الموسم", "season"),
    ("save_season", r"(save of the season|تصدي الموسم|تصدّي الموسم)", "أفضل تصدي في الموسم", "season"),
    ("golden_boot", r"(golden boot|الحذاء الذهبي)", "الحذاء الذهبي", "season"),
    ("golden_glove", r"(golden glove|القفاز الذهبي)", "القفاز الذهبي", "season"),
    ("playmaker", r"(playmaker of the season|صانع الاهداف|صانع الأهداف)", "صانع أهداف الموسم", "season"),
    ("manager_month", r"(manager of the month|مدرب\s*(?:ال)?شهر|افضل مدرب|أفضل مدرب|مدرب شهر)", "أفضل مدرب", "month"),
    ("player_month", r"(player of the month|لاعب\s*(?:ال)?شهر|افضل لاعب|أفضل لاعب|نجم الشهر|لاعب شهر)", "أفضل لاعب", "month"),
    ("goal_month", r"(goal of the month|هدف\s*(?:ال)?شهر|اجمل هدف|أجمل هدف)", "أفضل هدف", "month"),
    ("save_month", r"(save of the month|تصدي\s*(?:ال)?شهر|تصدّي\s*(?:ال)?شهر|افضل تصدي|أفضل تصدي)", "أفضل تصدي", "month"),
    ("generic", r"(جائز[ةه]|award)", "جائزة", "any"),
]

AWARD_NOMINEE = re.compile(r"(ترشيح|مرشح|المرشح|تصويت|صوّت|صوت لل|توقعوا|توقع الفايز|nomin|shortlist|vote|voting|contenders|who (?:will|should|was)|who's)", re.I)
AWARD_WIN = re.compile(r"(فاز|يفوز|فوز|الفايز|الفائز|بجائز[ةه]|يحصد|حصد|يخطف|خطف|يتوّج|يتوج|يظفر|مدرب\s*(?:ال)?شهر|لاعب\s*(?:ال)?شهر|مدرب الموسم|لاعب الموسم|awarded|wins?\b|won\b|named|crowned|claims|scoops|winner|winners)", re.I)
AWARD_NAME_STOP = set("""لاعب اللاعب نجم النجم مهاجم مدرب المدرب حارس حارس المرمي المرمى هدف تصدي تصدّي جائزه جائزة جايزه بجائزه بجائزة
افضل أفضل احسن أجمل اجمل شهر الشهر الموسم الدوري دوري البريميرليج بريميرليج الانجليزي الإنجليزي الممتاز الجوله الجولة فوز فوزه بفوز
يتوج يتوّج يحصد يخطف فاز يفوز عن علي على من في مع بعد قبل اول أول ثاني تالت ثالث لاعبين لاعبي نجوم وهو وهي اللي الذي""".split())

_AWARD_PHOTO_CACHE = {}
_AWARD_SKIP_CACHE = {}


def _award_skip_words(bs):
    """كلمات ممنوع تتحسب جزء من اسم الفايز: وصف + أسامي الأندية ('ليفربول فيرتز' غلط)."""
    key = id(bs)
    if key in _AWARD_SKIP_CACHE:
        return _AWARD_SKIP_CACHE[key]
    w = set(AWARD_NAME_STOP)
    try:
        for t in bs["teams"]:
            w.update(_ar_norm(_tn(bs, t["id"])).split())
    except Exception as e:
        log("كلمات الجايزة: %s" % e)
    _AWARD_SKIP_CACHE.clear()
    _AWARD_SKIP_CACHE[key] = w
    return w


def _award_month(text):
    """الشهر المذكور في الخبر بالعربي (نوفمبر)، وإلا من الإنجليزي (November/Nov)."""
    for m in AWARD_MONTHS_AR:
        if m in (text or ""):
            return m
    for k, v in AWARD_MONTHS_EN.items():
        if re.search(r"\b%s\b" % k, text or "", re.I):
            return v
    return ""


def _award_year(text):
    m = re.search(r"\b(20\d\d)\b", text or "")
    if m:
        return m.group(1)
    try:
        return str(datetime.now(CAIRO).year)
    except Exception:
        return ""


def _award_prev_month():
    """(اسم الشهر اللي فات، سنته): جوايز الشهر بتتعلن في الشهر اللي بعده."""
    try:
        now = datetime.now(CAIRO)
    except Exception:
        now = datetime.now()
    m, y = now.month, now.year
    if m == 1:
        m, y = 12, y - 1
    else:
        m -= 1
    return AWARD_MONTHS_AR[m - 1], str(y)


def _award_page_month(link):
    """الشهر من صفحة المقال نفسها لما العنوان مش مذكور فيه — شهر واحد بس في الصفحة، وإلا سكوت."""
    try:
        req = urllib.request.Request(link, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read(250000)
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        html = raw.decode("utf-8", "replace")
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))[:80000]
        months = set()
        for m in AWARD_MONTHS_AR:
            if m in txt:
                months.add(m)
        for k, v in AWARD_MONTHS_EN.items():
            if len(k) > 3 and re.search(r"\b%s\b" % k, txt, re.I):
                months.add(v)
        return months.pop() if len(months) == 1 else ""
    except Exception as e:
        log("شهر الجايزة (الصفحة): %s" % e)
        return ""


def award_parse(text, bs=None):
    """يحلل خبر الجايزة: dict(kind, award_ar, period, month_ar, year) أو None لو مش خبر فوز بجايزة واضح."""
    if not text:
        return None
    t = text
    if AWARD_NOMINEE.search(t):
        return None                                   # ترشيحات/تصويت: مش فايز
    kind = None
    for key, rx, label, period in AWARD_KINDS:
        if re.search(rx, t, re.I):
            kind = (key, label, period)
            break
    if not kind:
        return None
    if not AWARD_WIN.search(t):
        return None
    return {"kind": kind[0], "award_ar": kind[1], "period": kind[2],
            "month_ar": _award_month(t), "year": _award_year(t)}


def _award_players(text, bs):
    """كل لاعيبة FPL المعروفين في النص (عربي أو إنجليزي)، من غير تكرار."""
    out = {}
    if bs and _AR.search(text or ""):
        try:
            idx = _fk_name_index(bs)
            tn = " " + re.sub(r"\s+", " ", _ar_norm(text or "")) + " "
            used = set()
            for k_ in sorted([x for x in idx if " " in x], key=len, reverse=True):   # الاسم الكامل الأول (أليسون بيكر مش أليسون)
                if (" " + k_ + " ") in tn:
                    e = idx[k_]
                    out[e["id"]] = e
                    used.update(k_.split())
            longer = [x for x in idx if " " in x]
            for w in re.findall(r"[\u0600-\u06FF]+", tn):
                if w in used:
                    continue
                e = idx.get(w)
                if not e:
                    continue
                if any(x.startswith(w + " ") for x in longer):
                    continue                          # اسم ناقص ممكن يكون لاعييب تاني (أليسون ≠ أليسون بيكر)
                if e["id"] not in out:
                    out[e["id"]] = e
        except Exception as e:
            log("جايزة (قاموس عربي): %s" % e)
    try:
        for nm, code in _players_in_text(text or ""):
            e = next((x for x in bs["elements"] if str(x["code"]) == str(code)), None) if bs else None
            if e:
                out.setdefault(e["id"], e)
    except Exception as e:
        log("جايزة (مطابقة اللاعيبة): %s" % e)
    return list(out.values())


def _award_ar_in_text(text, ar_name):
    """الاسم العربي زي ما هو مكتوب في النص (بنفس تشكيل الخبر) لو موجود."""
    words = (ar_name or "").split()
    if not words:
        return ""
    toks = re.findall(r"[\u0600-\u06FF]+", text or "")
    norm = [_ar_norm(w) for w in toks]
    want = [_ar_norm(w) for w in words]
    for i in range(len(norm) - len(want) + 1):
        if norm[i:i + len(want)] == want:
            return " ".join(toks[i:i + len(want)])
    return ""


def _award_full_ar(text, el, bs=None):
    """اسم اللاعيب العربي الكامل: الاسم اللي في القاموس، ولو اسم واحد بس بنضم له الاسم الأول اللي قبله في النص
    (بشرط يكون كلمة عادية مش وصف زي 'نجم'/'مهاجم'). مش متأكدين = اللي في القاموس زي ما هو."""
    base = _name_ar(el)
    if not _AR.search(base or ""):
        return base
    found = _award_ar_in_text(text, base)
    name = found or base
    if len(name.split()) == 1:
        toks = re.findall(r"[\u0600-\u06FF]+", text or "")
        norm = [_ar_norm(w) for w in toks]
        key = _ar_norm(name)
        skip = _award_skip_words(bs) if bs else AWARD_NAME_STOP
        for i, w in enumerate(norm):
            if w == key and i > 0:
                prev = toks[i - 1]
                if len(prev) >= 3 and _ar_norm(prev) not in skip and _ar_norm(prev) != w:
                    name = prev + " " + name
                break
    return name


def _award_manager_name(text, bs=None):
    """اسم المدرب العربي من الخبر: كلمتين قبل 'مدرب شهر' مثلاً ('دانييل فاركيه مدرب شهر نوفمبر')."""
    toks = re.findall(r"[\u0600-\u06FF]+", text or "")
    skip = _award_skip_words(bs) if bs else AWARD_NAME_STOP
    for i, w in enumerate(toks):
        if w in ("مدرب", "المدرب") and i > 0:
            picked = []
            j = i - 1
            while j >= 0 and len(picked) < 2:
                p = toks[j]
                if len(p) >= 3 and _ar_norm(p) not in skip:
                    picked.insert(0, p)
                    j -= 1
                else:
                    break
            if picked:
                return " ".join(picked)
    return ""


def _award_photo(code):
    """صورة اللاعيب الرسمية من FPL بأكبر مقاس (500×500)، وإلا المقاس الصغير اللي البوت بيستخدمه."""
    from PIL import Image
    import io
    key = str(code)
    if key in _AWARD_PHOTO_CACHE:
        return _AWARD_PHOTO_CACHE[key]
    im = None
    try:
        url = "https://resources.premierleague.com/premierleague25/photos/players/500x500/%s.png" % key
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            im = Image.open(io.BytesIO(r.read())).convert("RGBA")
    except Exception as e:
        log("صورة الجايزة (كبير): %s" % e)
        im = None
    if im is None:
        im = _photo(key)
    if len(_AWARD_PHOTO_CACHE) > 12:
        _AWARD_PHOTO_CACHE.clear()
    _AWARD_PHOTO_CACHE[key] = im
    return im


def _award_confetti(img, seed=7, n=110):
    """كونفيتي هادي: ورق صغير مايل ودواير ولمعات دهبي/أخضر/وردي حوالين الكارت، بعيد عن وش اللاعيب والاسم."""
    import random
    from PIL import Image, ImageDraw
    W, H = img.size
    rnd = random.Random(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cols = [(255, 205, 60, 225), (0, 255, 133, 200), (255, 40, 130, 180), (255, 255, 255, 165)]
    keep_out = [(300, 190, 780, 312), (330, 320, 750, 372), (300, 380, 780, 930), (250, 940, 830, 1110)]   # البيل والشهر والصورة والاسم
    def _busy(x, y):
        return any(a <= x <= b and c <= y <= d for a, b, c, d in keep_out)
    placed = 0
    tries = 0
    while placed < n and tries < n * 12:
        tries += 1
        band = rnd.random()
        if band < 0.34:
            x, y = rnd.uniform(0, W), rnd.uniform(120, 380)
        elif band < 0.72:
            x, y = rnd.uniform(0, W), rnd.uniform(900, H - 10)
        else:
            x, y = rnd.choice([rnd.uniform(0, 300), rnd.uniform(780, W)]), rnd.uniform(330, 900)
        if _busy(x, y):
            continue
        col = rnd.choice(cols)
        kind = rnd.random()
        if kind < 0.22:                                            # دايرة
            r = rnd.uniform(3, 6)
            lay.alpha_composite(_award_dot(r, col), (int(x - r), int(y - r)))
        elif kind < 0.36:                                          # لمعة ٤ رؤوس
            lay.alpha_composite(_award_spark(col), (int(x - 9), int(y - 9)))
        else:                                                      # ورق مايل
            w_, h_ = rnd.randint(5, 9), rnd.randint(11, 20)
            tile = Image.new("RGBA", (w_, h_), (0, 0, 0, 0))
            ImageDraw.Draw(tile).rounded_rectangle((0, 0, w_ - 1, h_ - 1), radius=2, fill=col)
            tile = tile.rotate(rnd.uniform(-55, 55), expand=True, resample=Image.BICUBIC)
            lay.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))
        placed += 1
    img.alpha_composite(lay)
    return img


def _award_dot(r, col):
    from PIL import Image, ImageDraw
    s = int(r * 2) + 2
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((1, 1, s - 2, s - 2), fill=col)
    return im


def _award_spark(col):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(10, 0), (12, 8), (20, 10), (12, 12), (10, 20), (8, 12), (0, 10), (8, 8)], fill=col)
    return im


def _award_trophy(img, cx, cy, h, col=C_GOLD):
    """كأس دهبي مرسوم بالمنحنيات (مفيش إيموجي في الصور: الخط مش بيرسمه)."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    s = h / 84.0
    dark = (168, 116, 8, 255)

    top = cy - 41 * s

    def P(x, y):
        return (cx + x * s, top + y * s)

    def bez(p0, p1, p2, n=18):
        out = []
        for k in range(n):
            t = k / float(n - 1)
            out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
        return out
    # جسم الكأس: من الفتحة لفوق نازل لقاع مدبب شوية
    right = bez((-26, 10), (-26, 46), (0, 54))
    left = bez((26, 10), (26, 46), (0, 54))
    poly = [P(-26, 10)] + [P(*q) for q in right] + [P(*q) for q in left[::-1]] + [P(26, 10)]
    d.polygon(poly, fill=col)
    # الفتحة
    d.rounded_rectangle((cx - 29 * s, top + 2 * s, cx + 29 * s, top + 12 * s), radius=int(5 * s), fill=col, outline=dark, width=max(1, int(2 * s)))
    # الوداني
    w_ = max(2, int(5 * s))
    d.arc((cx - 46 * s, top + 8 * s, cx - 24 * s, top + 36 * s), 90, 270, fill=col, width=w_)
    d.arc((cx + 24 * s, top + 8 * s, cx + 46 * s, top + 36 * s), 270, 90, fill=col, width=w_)
    # الساق والقاعدة
    d.rounded_rectangle((cx - 5 * s, top + 50 * s, cx + 5 * s, top + 64 * s), radius=int(2 * s), fill=col)
    d.rounded_rectangle((cx - 22 * s, top + 62 * s, cx + 22 * s, top + 74 * s), radius=int(5 * s), fill=col, outline=dark, width=max(1, int(2 * s)))
    d.rounded_rectangle((cx - 30 * s, top + 74 * s, cx + 30 * s, top + 82 * s), radius=int(4 * s), fill=col)
    return img


def _award_glow(img, cx, cy, r, col=(255, 205, 60), peak=52):
    """هالة دهبية ناعمة (تدرّج حقيقي) ورا اللاعيب — مش دايرة مليانة."""
    from PIL import Image
    n = 96
    g = Image.new("L", (n, n), 0)
    px = g.load()
    for y in range(n):
        for x in range(n):
            dx, dy = (x - n / 2.0) / (n / 2.0), (y - n / 2.0) / (n / 2.0)
            v = max(0.0, 1.0 - (dx * dx + dy * dy) ** 0.5)
            px[x, y] = int(peak * (v ** 1.7))
    g = g.resize((int(r * 2), int(r * 2)), Image.LANCZOS)
    layer = Image.new("RGBA", (int(r * 2), int(r * 2)), col + (0,))
    layer.putalpha(g)
    img.alpha_composite(layer, (int(cx - r), int(cy - r)))
    return img


def award_celebration_card(award_ar, month_txt, name, club_ar="", photo=None, scope_ar="", seed=None):
    """كارت الجايزة الاحتفالي 1080×1350: الجايزة فوق في بيل دهبي، الشهر تحتها، صورة اللاعيب، اسمه الكامل، ناديه."""
    from PIL import Image, ImageDraw
    W, H = 1080, 1350
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    # هالة دهبية ناعمة ورا اللاعيب (سبوت لايت)
    img = _award_glow(img, 540, 690, 340, (255, 205, 60), 70 if photo is not None else 40)
    img = _award_confetti(img, seed if seed is not None else (sum(ord(c) for c in (name or "")) % 997), 115)
    d = ImageDraw.Draw(img)
    if scope_ar:
        _t(d, (540, 176), scope_ar, "r", 30, C_MUTE, "mm")
    # بيل اسم الجايزة
    fs = _fit(award_ar, "b", 52, 720, 30)
    tw = _w(award_ar, "b", fs)
    img = _panel(img, (540 - tw / 2 - 46, 208, 540 + tw / 2 + 46, 300), fill=(255, 205, 60, 30), radius=46, outline=(255, 205, 60, 170))
    d = ImageDraw.Draw(img)
    _t(d, (540, 254), award_ar, "b", fs, C_GOLD, "mm")
    # الشهر
    if month_txt:
        _t(d, (540, 344), month_txt, "b", 38, C_GOLD, "mm")
        d.line((300, 344, 400, 344), fill=(255, 205, 60, 130), width=3)
        d.line((680, 344, 780, 344), fill=(255, 205, 60, 130), width=3)
    # الصورة
    if photo is not None:
        ph = photo.copy()
        r = min(470.0 / ph.height, 520.0 / ph.width)
        ph = ph.resize((max(1, int(ph.width * r)), max(1, int(ph.height * r))), Image.LANCZOS)
        _paste(img, ph, (540, 700), "mm")
        d = ImageDraw.Draw(img)
    else:
        img = _award_trophy(img, 540, 690, 300)
        d = ImageDraw.Draw(img)
    # الاسم الكامل
    _t(d, (540, 1000), name, "b", _fit(name, "b", 82, 900, 40), C_WHITE, "mm")
    # النادي
    if club_ar:
        _t(d, (540, 1076), club_ar, "r", 42, C_GREEN, "mm")
    # كأس صغير تحت (احتفال) — بس لما يكون في صورة، عشان ميبقاش كأسين
    if photo is not None:
        img = _award_trophy(img, 540, 1196, 96)
    return _png(img)


def award_caption(p, name, club_ar="", scope_ar=""):
    """الكابشن: سطر الجايزة + سطر احتفال قصير، إيموجي قليل ومفيش مبالغة."""
    award = p.get("award_ar") or "جائزة"
    month = p.get("month_ar") or ""
    if p.get("period") == "month":
        phrase = "%s في شهر %s" % (award, month) if month else "%s في الشهر" % award
    else:
        phrase = award
    head = "🏆 %s %s" % (name, phrase)
    if scope_ar:
        head += " في " + scope_ar
    first = name.split()[0] if (_AR.search(name or "") and len(name.split()) > 1) else (name if _AR.search(name or "") else "")
    return head + "\n" + (("مبروك يا %s 👏" % first) if first else "مبروك 👏")


def award_post(text, bs=None, title=None, scope_ar=None, club_ar=None, link=None):
    """كارت الجايزة لو النص خبر فوز بجايزة وواحد بس معروف. بيرجع نتيجة الإرسال، أو None (صاحب النداء يكمل بطريقته)."""
    try:
        bs = bs or fpl_cache.get("bs")
        if not bs or not CARDS or not ensure_cards():
            return None
        blob = (text or "") + "\n" + (title or "")
        p = award_parse(blob, bs)
        if not p:
            return None
        if p["period"] == "month" and not p["month_ar"] and link:
            p["month_ar"] = _award_page_month(link)
        if p["period"] == "month" and not p["month_ar"]:
            p["month_ar"], p["year"] = _award_prev_month()   # جايزة الشهر بتتعلن في الشهر اللي بعده
            log("🏆 شهر الجايزة مش مذكور في الخبر: الشهر اللي فات (%s %s)" % (p["month_ar"], p["year"]))
        is_coach = p["kind"] == "manager_month"
        if is_coach:
            name = _award_manager_name(text or "", bs) or _award_manager_name(title or "", bs)
            if not name:
                return None
            photo, club = None, (club_ar or "")
        else:
            pls = _award_players(blob, bs)
            if len(pls) != 1:
                return None
            el = pls[0]
            name = _award_full_ar(blob, el, bs) if _AR.search(blob) else (_name_ar(el) or (el["first_name"] + " " + el["second_name"]).strip())
            club = club_ar or _tn(bs, el["team"])
            photo = _award_photo(str(el["code"]))
        scope = scope_ar
        if scope is None:
            league_src = re.search(r"(الدوري|البريميرليج|بريميرليج|premier league|PL\b)", blob, re.I) or "premierleague.com" in (link or "")
            scope = "الدوري الإنجليزي" if league_src else (club or "")
        month_txt = ""
        if p["month_ar"]:
            month_txt = p["month_ar"] + (" " + p["year"] if p["year"] else "")
        img = award_celebration_card(p["award_ar"], month_txt, name, club, photo, scope)
        cap = award_caption(p, name, club, scope)
        res = send_card_png(img, cap, nofp=True)
        if res and res.get("ok"):
            state["last_post"] = time.time()
            log("🏆 كارت جايزة: %s — %s" % (name, p["award_ar"]))
            return res
        return None
    except Exception as e:
        log("كارت الجايزة: %s" % e)
        return None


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
    _header(img, d, "توقع الأسعار (تقدير FPL)", when)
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
    ctype_ = "image/jpeg" if fname.lower().endswith((".jpg", ".jpeg")) else "image/png"
    out += ("--%s\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"%s\"\r\nContent-Type: %s\r\n\r\n" % (b, fname, ctype_)).encode()
    out += data + ("\r\n--%s--\r\n" % b).encode()
    return out, "multipart/form-data; boundary=" + b


_RENDER_LOCK = threading.RLock()          # رندر الكروت متسلسل: رندرين مع بعض على 512 ميجا = انفجار ذاكرة


def _render_guard(fn):
    def _g(*a, **kw):
        with _RENDER_LOCK:
            r = fn(*a, **kw)
        gc.collect()                        # نرمي بافرز PIL فورًا بعد كل كارت
        return r
    return _g


def send_card_png(png, caption, chat=None, nofp=False):
    target = chat if chat is not None else bound_chat()
    if not target or not png:
        return None
    if _muted_send("sendPhoto"):
        log("🔇 كتم بعد التشغيل (sendPhoto): %s" % caption[:60].replace("\n", " "))
        return {"ok": True, "result": {"message_id": 0}}
    _fp = "i:" + hashlib.sha1(png).hexdigest()
    _fc = "c:" + hashlib.sha1(_fp_norm(caption).encode("utf-8")).hexdigest()
    if not nofp and _fp_seen(_fc):
        log("♻️ كارت متكرر اتتجاب: " + caption.split("\n")[0][:60])
        return {"ok": True, "result": {"message_id": 0}}
    body, ctype = _multipart({"chat_id": target, "caption": caption[:1000]}, "card.jpg", png)
    req = urllib.request.Request(TG.format(BOT_TOKEN, "sendPhoto"), data=body, headers={"Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            res = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        b = e.read().decode("utf-8", "replace")
        log("sendPhoto %s: %s" % (e.code, b[:200]))
        _fp_forget(_fp)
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
        _fp_forget(_fp)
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



# ---------- تشكيلة الجولة المقترحة + كروت فانتازي إضافية ----------
FORMATIONS = [(3, 4, 3), (3, 5, 2), (4, 4, 2), (4, 3, 3), (4, 5, 1), (5, 3, 2), (5, 4, 1)]
XI_BUDGET = 83.0          # تكلفة الـ11 (باقي 17م للدكة: 4 لاعيبة)


def _ep(e):
    try:
        return float(e.get("ep_next") or 0)
    except Exception:
        return 0.0


def best_xi(bs, gw, sf=None):
    """تشكيلة مقترحة: 11 لاعيب متاحين، 3 بحد أقصى من النادي الواحد، تكلفتهم لحد XI_BUDGET مليون، أعلى مجموع ep_next (توقع FPL الرسمي للجولة الجاية)."""
    sf = sf or _ep
    ok = [e for e in bs["elements"] if e.get("status") == "a" and (e.get("chance_of_playing_next_round") in (None, 100)) and sf(e) > 0]
    by = {t: sorted([e for e in ok if e["element_type"] == t], key=lambda e: -sf(e)) for t in (1, 2, 3, 4)}

    def pick(form, lam):
        need = {1: 1, 2: form[0], 3: form[1], 4: form[2]}
        cnt, chosen, cost = {}, [], 0.0
        cand = sorted([(sf(e) - lam * e["now_cost"] / 10.0, e) for t in need for e in by[t][:40]], key=lambda x: -x[0])
        got = {1: 0, 2: 0, 3: 0, 4: 0}
        for sc, e in cand:
            t = e["element_type"]
            if got[t] >= need[t] or cnt.get(e["team"], 0) >= 3:
                continue
            got[t] += 1
            cnt[e["team"]] = cnt.get(e["team"], 0) + 1
            chosen.append(e)
            cost += e["now_cost"] / 10.0
        return (chosen, cost) if len(chosen) == 11 else (None, 0)
    best = None
    for form in FORMATIONS:
        lo, hi, res = 0.0, 3.0, None
        for _ in range(18):
            lam = (lo + hi) / 2
            ch, cost = pick(form, lam)
            if ch and cost <= XI_BUDGET:
                res, hi = (ch, cost), lam
            else:
                lo = lam
        if res is None:
            ch, cost = pick(form, 3.0)
            if ch and cost <= XI_BUDGET + 0.5:
                res = (ch, cost)
        if res:
            tot = sum(sf(e) for e in res[0])
            if best is None or tot > best[0]:
                best = (tot, form, res[0], res[1])
    return best


def draft_scores(bs, gw):
    """تقييم كل لاعيب للجولة الجاية. كله من بيانات FPL ونتايج الموسم (والجبهات من لقطة Sofascore المحفوظة لو متاحة):
    أساس اللاعيب = الفورم + متوسط النقاط للماتش، ومعاهم للوسط/الهجوم نقاط متوقعة من xG و xA له لكل 90 دقيقة.
    عامل المواجهة (مهاجمين/وسط) = الأهداف المتوقعة لفريقه قدام المنافس: قوة هجومه × ضعف دفاع المنافس (نصه من الأهداف المستقبلة ونصه من xGA بتاع حارس المنافس الأساسي) ÷ المتوسط، مع الملعب/بره.
    عامل المدافعين/الحراس = احتمال الكلين شيت (بواسون) + جزء صغير من عامل الهجوم. لو جبهة المنافس الضعيفة هي نفس ناحية تسديد اللاعيب (من اللقطة): +8%.
    دبل جيم ويك: المواجهتين بيتجمعوا. مفيش ماتش = بره."""
    import math
    allfx = http_get_json(FPL + "fixtures/") or []
    done = [f for f in allfx if f.get("finished") and f.get("team_h_score") is not None]
    if len(done) < 20:
        return None
    gh = sum(f["team_h_score"] for f in done) / len(done)
    ga = sum(f["team_a_score"] for f in done) / len(done)
    sc, cn, n = {}, {}, {}
    for f in done:
        for t, s_, c_ in ((f["team_h"], f["team_h_score"], f["team_a_score"]), (f["team_a"], f["team_a_score"], f["team_h_score"])):
            sc[t] = sc.get(t, 0) + s_
            cn[t] = cn.get(t, 0) + c_
            n[t] = n.get(t, 0) + 1
    avg = (gh + ga) / 2.0
    K = 6.0
    att = lambda t: (sc.get(t, 0) + K * avg) / (n.get(t, 0) + K) / avg
    dfn = lambda t: (cn.get(t, 0) + K * avg) / (n.get(t, 0) + K) / avg
    xga = {}
    for t in bs["teams"]:
        gks = sorted([e for e in bs["elements"] if e["team"] == t["id"] and e["element_type"] == 1 and e["minutes"] >= 450], key=lambda e: -e["minutes"])
        if gks:
            xga[t["id"]] = float(gks[0].get("expected_goals_conceded_per_90") or 0)
    xga_avg = (sum(xga.values()) / len(xga)) if xga else 0
    def dmix(t):
        if xga_avg and xga.get(t):
            return 0.5 * dfn(t) + 0.5 * xga[t] / xga_avg
        return dfn(t)
    fxs = {}
    for f in allfx:
        if f.get("event") == gw:
            h, a = f["team_h"], f["team_a"]
            xh, xa = gh * att(h) * dmix(a), ga * att(a) * dmix(h)
            fxs.setdefault(h, []).append((xh, math.exp(-gh * att(h) * dfn(a) * 0 - xa), a))
            fxs.setdefault(a, []).append((xa, math.exp(-xh), h))
    out = {}
    for e in bs["elements"]:
        fl = fxs.get(e["team"])
        if not fl:
            continue
        try:
            base = 0.5 * float(e.get("form") or 0) + 0.5 * float(e.get("points_per_game") or 0)
            if e["element_type"] in (3, 4) and e["minutes"] >= 400:
                xp = 2.0 + float(e.get("expected_goals_per_90") or 0) * (4.0 if e["element_type"] == 4 else 5.0) + float(e.get("expected_assists_per_90") or 0) * 3.0
                base = 0.6 * base + 0.4 * xp
        except Exception:
            continue
        m = 0.0
        for xg, cs, opp in fl:
            am = max(0.7, min(1.45, xg / 1.35))
            if e["element_type"] in (3, 4):
                try:
                    if _flank_line(e, opp, bs):
                        am *= 1.08
                except Exception:
                    pass
                m += am
            else:
                m += max(0.7, min(1.3, 0.7 + 0.9 * cs)) * (0.9 + 0.1 * am)
        out[e["id"]] = base * m
    return out


def draft_xi(bs, gw):
    sc = draft_scores(bs, gw)
    if not sc:
        return None
    def ok(e):
        return e["id"] in sc and e["minutes"] >= 400
    saved = bs["elements"]
    bs2 = dict(bs)
    bs2["elements"] = [dict(e, ep_next=str(sc[e["id"]])) for e in saved if ok(e)]
    return best_xi(bs2, gw), sc


def card_xi(bs, gw, best, title="تشكيلة الجولة المقترحة", ptsfn=None, sub=None, foot=None, lab=None):
    from PIL import ImageDraw
    tot, form, els, cost = best
    teams = {t["id"]: t for t in bs["teams"]}
    H = 1500
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), title, "b", 62, C_GREEN, "mm")
    _t(d, (540, 142), sub or ("الجولة %d · %d-%d-%d · تكلفة الـ11: %.1f مليون" % (gw, form[0], form[1], form[2], cost)), "r", 32, C_MUTE, "mm")
    img = _panel(img, (30, 185, 1050, H - 120), outline=C_GREEN, radius=40)
    _pf = ptsfn or _ep
    cap = max(els, key=_pf)
    rows = [(4, form[2]), (3, form[1]), (2, form[0]), (1, 1)]
    ytop, rh = 215, 300
    for ri, (pt, n) in enumerate(rows):
        pl = sorted([e for e in els if e["element_type"] == pt], key=lambda e: -_pf(e))
        cy = ytop + ri * rh
        slot = 1020 // n
        for k, e in enumerate(pl):
            cx = 30 + slot * k + slot // 2
            ph = _photo(str(e["code"]), (130, 165))
            if ph:
                _paste(img, ph, (cx, cy + 90), "mm")
            d = ImageDraw.Draw(img)
            b = _badge(teams[e["team"]]["code"], 34)
            nm = _name_ar(e)
            _t(d, (cx, cy + 196), nm, "b", _fit(nm, "b", 30, slot - 14, 20), C_WHITE, "mm")
            _t(d, (cx, cy + 232), lab(e) if lab else (("%.1f · £%.1fm" % (_ep(e), e["now_cost"] / 10.0)) if not ptsfn else ("%d" % _pf(e))), "r", 24, C_GREEN, "mm")
            if b:
                _paste(img, b, (cx - slot // 2 + 30, cy + 40), "mm")
            if e is cap:
                d.ellipse((cx + 38, cy + 8, cx + 76, cy + 46), fill=C_GOLD)
                _t(d, (cx + 57, cy + 27), "C", "b", 28, (40, 20, 60), "mm")
    img = _panel(img, (30, H - 105, 1050, H - 30), fill=(255, 255, 255, 20), radius=24)
    d = ImageDraw.Draw(img)
    _t(d, (540, H - 68), foot or "الرقم تحت الاسم: النقط المتوقعة للجولة · C = الكابتن المقترح", "r", 26, C_MUTE, "mm")
    return _png(img)


def card_list(bs, gw, title, els, valfn, accent):
    from PIL import ImageDraw
    teams = {t["id"]: t for t in bs["teams"]}
    n = len(els)
    rh = 100
    H = 260 + n * rh + 40
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), title, "b", _fit(title, "b", 58, 900, 34), accent, "mm")
    _t(d, (540, 142), "الجولة %d" % gw, "r", 32, C_MUTE, "mm")
    img = _panel(img, (36, 190, 1044, H - 30), outline=accent)
    d = ImageDraw.Draw(img)
    for i, e in enumerate(els):
        cy = 190 + 25 + i * rh + rh // 2
        _t(d, (1010, cy), str(i + 1), "b", 34, accent, "mm")
        ph = _photo(str(e["code"]), (62, 78))
        if ph:
            _paste(img, ph, (945, cy), "mm")
        d = ImageDraw.Draw(img)
        b = _badge(teams[e["team"]]["code"], 44)
        if b:
            _paste(img, b, (870, cy), "mm")
        nm = _name_ar(e)
        _t(d, (835, cy), nm, "b", _fit(nm, "b", 38, 330, 24), C_WHITE, "rm")
        _t(d, (70, cy - 18), valfn(e)[0], "b", 36, accent, "lm")
        _t(d, (70, cy + 22), valfn(e)[1], "r", 26, C_MUTE, "lm")
    return _png(img)


def _cap_picks(bs, n=5):
    c = [e for e in bs["elements"] if e.get("status") == "a" and _ep(e) > 0]
    return sorted(c, key=lambda e: -_ep(e))[:n]


def _differentials(bs, n=6):
    c = [e for e in bs["elements"] if e.get("status") == "a" and float(e["selected_by_percent"]) < 8.0 and _ep(e) >= 4.0 and e["minutes"] >= 400]
    return sorted(c, key=lambda e: -_ep(e))[:n]


GW_CAPS = {
    "in": "أعلى 10 لاعيبة اتشتروا للجولة %d ✳️\n\nاشتريت حد منهم؟ 🤔\nأيوا 🔥\nلا ❤️",
    "out": "أعلى 10 لاعيبة اتباعوا للجولة %d ⭕\n\nطيرت حد منهم؟ 🤔\nأيوا 🔥\nلا ❤️",
    "market": "أكتر عمليات الانتقال هذا الأسبوع (الجولة %d)\n\nعملت حاجة منهم؟ 🤔\nأيوه 🔥\nلا ❤️",
    "xi": "تشكيلة الجولة %d المقترحة 🧠\n\nإيه رأيك؟ 🤔\nهتاخدها؟ 🔥\nمش هاخدها ❤️",
    "cap": "أفضل اختيارات الكابتن للجولة %d ©️\n\nمين كابتنك؟ 🤔",
    "diff": "اختيارات مختلفة (تملّك قليل) للجولة %d 💎\n\nهتجازف؟ 🤔\nأيوا 🔥\nلا ❤️",
    "cs": "نسبة الكلين شيت المتوقعة لكل فرق الجولة %d 🔐\n\nمين حارسك؟ 🧤🤔",
}


def build_gw_cards(bs, gw):
    """[(مفتاح، PNG، كابشن)]"""
    tin = max((int(e.get("transfers_in_event") or 0) for e in bs["elements"]), default=0)
    tout = max((int(e.get("transfers_out_event") or 0) for e in bs["elements"]), default=0)
    out = []
    if tin > 0:
        out.append(("in", card_top10(bs, gw, "transfers_in_event", "أعلى 10 لاعيبة اتشتروا", C_GREEN)))
    if tout > 0:
        out.append(("out", card_top10(bs, gw, "transfers_out_event", "أعلى 10 لاعيبة اتباعوا", C_PINK)))
    if tin > 0 or tout > 0:
        out.append(("market", card_market(bs, gw)))
    preds = cs_predictions(bs, gw)
    if preds:
        out.append(("cs", card_cs(bs, gw, preds)))
    try:
        bx = None
        try:
            dx = draft_xi(bs, gw)
            if dx and dx[0]:
                tot, form, els, cost = dx[0]
                sc = dx[1]
                cap_ = max(els, key=lambda e: sc[e["id"]])
                out.append(("xi", card_xi(bs, gw, dx[0], title="تشكيلة الجولة %d المقترحة" % gw, ptsfn=lambda e: sc[e["id"]],
                                          sub="الجولة %d · %d-%d-%d · تكلفة الـ11: %.1f مليون" % (gw, form[0], form[1], form[2], cost),
                                          foot="الرقم تحت الاسم: تقييم الفورم × صعوبة مواجهة الجولة · C = الكابتن المقترح",
                                          lab=lambda e: "%.1f" % sc[e["id"]])))
                bx = True
        except Exception as e_:
            log("تشكيلة الجولة (فورم × مواجهة): %s" % e_)
        if not bx:
            bx = best_xi(bs, gw)
            if bx:
                out.append(("xi", card_xi(bs, gw, bx)))
        out.append(("cap", card_list(bs, gw, "أفضل اختيارات الكابتن", _cap_picks(bs), lambda e: ("%.1f" % _ep(e), "نقط متوقعة · تملّك %s%%" % e["selected_by_percent"]), C_GOLD)))
        df = _differentials(bs)
        if df:
            out.append(("diff", card_list(bs, gw, "اختيارات مختلفة", df, lambda e: ("%.1f" % _ep(e), "تملّك %s%% فقط" % e["selected_by_percent"]), (120, 190, 255))))
    except Exception as e:
        log("كروت الفانتازي الإضافية: %s" % e)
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
        if cur_gw_open(bs):
            return                      # الجولة الحالية لسه ما خلصتش: مفيش حاجة للجاية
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
            res = send_card_png(png, _short_cap(text))         # الكابشن قصير؛ التفاصيل جوه الكارت
            if res and res.get("ok"):
                return res
        except Exception as e:
            log("الكارت فشل، هنزل نص: %s" % e)
    return send(text)



_card = {"fn": None}


def _take_card():
    fn, _card["fn"] = _card["fn"], None
    return fn


def _short_cap(text):
    """كابشن قصير: أسماء الفرق أو أول سطر بس (التفاصيل جوه الصورة)."""
    first = text.strip().split("\n")[0].strip()
    m = re.search(r"قبل (.+?) ضد (.+?)(?: ·|$)", first)
    if m:
        em = "🩺" if "الغيابات" in first else "📊"
        return "%s %s × %s" % (em, m.group(1).strip(), m.group(2).strip())
    first = first.split(" · ")[0]
    return first[:90]


def _text_card(text):
    """أي بوست نصي بيتحول لصورة: العنوان فوق وكل سطر صف."""
    ls = [l.strip() for l in text.strip().split("\n")]
    title = _short_cap(text)
    rows = [(C_GREEN, l) for l in ls[1:] if l]
    return lambda: card_text(re.sub(r"^[^\w\u0600-\u06FF]+", "", title), "", rows, "", "stat")


def post_text_or_card(text):
    fn = _take_card() or (_text_card(text) if (CARDS and len(text.split("\n")) > 1) else None)
    if fn:
        return send_detail_card(_short_cap(text), text, fn)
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



KEEPALIVE_MIN = 4        # لو الجروب ساكت أكتر من كده بينزل حاجة جديدة (من 9 الصبح لـ 2 بعد نص الليل بتوقيت القاهرة)


def poll_keepalive():
    if not _hist_ok():
        return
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
    # 1) انتقال أو تسريب جديد (مع صورة لو اتعرف اللاعيب) — المؤتمرات بس أثناء ماتش شغال
    _prune_stale(state.get("feed_queue") or [])
    if state.get("leak_queue"):
        send_leaks(limit=1)
    # 2) خبر من الطابور العادي (محجوز أثناء الماتشات)
    elif state.get("feed_queue") and not news_held():
        _send_feed_one(now)              # كل الفلاتر (أهمية/حظر الجولة الجاية/تكرار) جواه
    # 3) إحصائية FPL (تتجاوز حدود الوقت والفاصل)
    elif False:          # ملغي: مفيش إحصائيات/معلومات حشو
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
    if not _hist_ok():
        return False                      # التاريخ مجهول: مفيش أخبار (الشك = سكوت)
    now = now or datetime.now(CAIRO)
    h = now.hour + now.minute / 60.0
    q = state.get("feed_queue")
    if not q:
        return False
    _held = news_held()
    _leak_now = any(leak_avail_rows(it.get("title", "")) or it.get("imp") == 1 for it in q)
    if not (STATS_HOURS[0] <= h < STATS_HOURS[1]) and not (leak_window_open() and any(leak_avail_rows(it.get("title", "")) for it in q)):
        return False
    t = now.timestamp()
    today = cairo_day(now)
    if state.get("feed_day") != today:
        state["feed_day"], state["feed_count"] = today, 0
    def _okq(it):
        if not _news_send_ok(it):
            return False
        if not _news_gw_ok(it.get("title", "")):
            return False
        if leak_avail_rows(it.get("title", "")):
            return leak_window_open() and bool(_leak_relevant(it.get("title", "")))   # غياب/تشكيلة: في الشباك وعن ماتش جاي بس
        if it.get("imp") == 1 and not leak_window_open():
            return False
        if _held:
            return it.get("imp") == 1 and night_ok(1)
        return night_ok(it.get("imp", 1)) and news_gap_ok(it.get("imp", 1))
    idx = next((i for i, it in enumerate(q) if _okq(it)), None)
    if idx is not None and state["feed_count"] >= FEED_PER_DAY and not leak_avail_rows(q[idx].get("title", "")):
        return False
    if idx is None:
        return False
    item = q.pop(idx)
    state["feed_count"] += 1
    save_state()                            # نحفظ قبل الإرسال: ريستارت في النص ما يعيدش نفس الخبر
    if "text" in item:       # عناصر قديمة من نسخة سابقة
        send(item["text"])
    else:
        tr = item["kind"] in ("rumour", "done")
        if item["kind"] == "coach" or leak_avail_post(item):
            if item["kind"] == "coach":
                pass
            save_state()
            return True
        if story_seen(item["title"]):
            save_state()
            return True
        ar_ = translate_ar(item["title"])
        if ar_ and (item.get("imp") or 0) >= 2:
            ar_ = "🚨 عاجل: " + ar_
        if not ar_:
            item["tries"] = item.get("tries", 0) + 1
            if item["tries"] < 4:
                q.append(item)
            return True
        if _story_check_and_mark(item["title"]):
            save_state()
            return True
        send_item(ar_, item["title"], tr)
        news_gap_mark()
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
    ("Sports Mole", "https://www.sportsmole.co.uk/football/rss.xml"),
    ("Bing News", "https://www.bing.com/news/search?q=Premier+League+team+news&format=rss&setlang=en-GB"),
    ("Football London", "https://www.bing.com/news/search?q=site%3Afootball.london+team+news+injury&format=rss&setlang=en-GB"),
    ("Football London", "https://www.bing.com/news/search?q=site%3Afootball.london+injury+latest+return&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=Premier+League+injury+news&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=spotted+in+training+Premier+League&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=back+in+training+Premier+League+injury+return&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=FPL+team+news+fantasy+premier+league&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=Premier+League+predicted+lineup&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=Premier+League+press+conference+injury+update&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=Premier+League+player+ruled+out&format=rss&setlang=en-GB"),
    ("Bing News", "https://www.bing.com/news/search?q=Premier+League+player+doubt+fitness&format=rss&setlang=en-GB"),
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
    ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/rss.xml", "pl"),
    ("talkSPORT", "https://talksport.com/football/premier-league/feed/", "pl"),
    ("football.london", "https://www.football.london/?service=rss", "pl"),
    ("Mirror", "https://www.mirror.co.uk/sport/football/transfer-news/?service=rss", "pl"),
    ("Sky Sports · مان يونايتد", "https://www.skysports.com/rss/11667", "pl"),
    ("Sky Sports · تشيلسي", "https://www.skysports.com/rss/11668", "pl"),
    ("Sky Sports · ليفربول", "https://www.skysports.com/rss/11669", "pl"),
    ("Sky Sports · أرسنال", "https://www.skysports.com/rss/11670", "pl"),
    ("Sky Sports · إيفرتون", "https://www.skysports.com/rss/11671", "pl"),
    ("Sky Sports · أستون فيلا", "https://www.skysports.com/rss/11677", "pl"),
    ("Sky Sports · نيوكاسل", "https://www.skysports.com/rss/11678", "pl"),
    ("Sky Sports · مان سيتي", "https://www.skysports.com/rss/11679", "pl"),
    ("Sky Sports · كريستال بالاس", "https://www.skysports.com/rss/11706", "pl"),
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
EGY_HUGE = ["تعيين", "مدير فني جديد", "مدرب جديد", "يتولى تدريب", "يتولى قيادة", "إقالة", "يقيل", "استقالة", "يتوج", "يحقق لقب", "بطل ",
            "يتأهل", "التأهل لكأس العالم", "تأهل", "نهائي", "يفوز بكأس", "يفوز بالدوري", "صفقة قياسية", "ينضم رسميا", "ينضم رسمياً",
            "يعلن رحيل", "وفاة"]
EGY_IMPORTANT = ["انتقال", "صفقة", "ضم ", "يضم", "تعاقد", "التعاقد", "رحيل", "يرحل", "إعارة", "تجديد", "عقد", "رسميا", "رسمياً", "رسمي",
                 "إصابة", "إصابه", "مصاب", "يغيب", "غياب", "إيقاف", "إيقاف", "عقوبة", "قائمة", "القائمة", "استدعاء", "يستدعي", "تشكيل",
                 "فوز", "يفوز", "تعادل", "خسارة", "يخسر", "هزيمة", "يتأهل", "التأهل", "نتيجة", "ينتصر", "يهزم", "يتغلب", "بطل", "يتوج", "نهائي",
                 "إقالة", "يقيل", "تعيين", "مدرب جديد", "استقالة", "يعلن", "إعلان", "قرار", "بيان", "اتحاد الكرة", "الاتحاد المصري", "كاف", "فيفا",
                 "تصفيات", "كأس العالم", "أمم أفريقيا", "الدوري", "ريمونتادا", "يغادر", "ينضم", "ينتقل", "مفاجأة", "عاجل"]
EGY_NO = ["السعودي", "الجدة", "طرابلس", "بنغازي", "البنك الأهلي", "الأهلي القطري", "الأهلي الإماراتي", "الإفتاء"]
SCOPE_NOWORDS = ("women", "wsl", "u21", "u18", "u23", "youth", "للسيدات")


def _in_scope(scope, title, desc):
    t = (title + " " + desc).lower()
    if any(w in t for w in SCOPE_NOWORDS):
        return False
    if scope == "egy":      # مصر: الأهلي والمنتخب بس
        if any(w in t for w in EGY_NO):
            return False
        if not (any(w in t for w in EGY_YES) and any(w in t for w in FOOTBALL_AR)):
            return False
        return any(w in title for w in EGY_HUGE)      # الأهلي والمنتخب: الكبير بس (مدرب جديد، لقب، تأهل...)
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
LEAK_WORDS += ["training", "trained", "spotted", "seen ", "returns", "photos", "pictured", "footage", "session", "hamstring", "calf", "ankle", "groin", "muscle", "strain", "knee", "thigh", "setback", "surgery",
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
COACH_VERBS = [" wary", " issues", " gives", " wants", " demands", " hopes", " expects", " to preview", " previews", " eyes", " vows", " urges", " praises", " 'we", " says", " said", " admits", " confirms", " reveals", " insists", " warns", " hints", " provides",
               " updates", " responds", " backs", " defends", " rules out", " explains", " delivers"]


def is_presser(title):
    t = " " + title.lower()
    if any(w in t for w in PRESSER_WORDS):
        return True
    # عناوين من نوع "بوكيتينو: ..." أو "... - مارسكا" أو "... ahead of" بدون كلمة مدرب: نعتبرها مرشّحة، والمحتوى المقروء هو اللي بيقرر
    if re.match(r"^\s*[A-ZÀ-Þ][\w'’\.\- ]{2,28}: ", title) and any(w in t for w in (" ahead of", " vs ", " v ", "update", "injur", "team news", "fit", "change", "need", "only we", "want")):
        return True
    if " to preview " in t or "preview" in t and ("boss" in t or "manager" in t or "coach" in t):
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
        first = (first_global or (name + "|" + ref) not in seeded_srcs) and not _catchup()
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
            if _catch_old(it):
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
            imp_ = 1 if (pr and not coach) else news_importance(it["title"])
            if coach and imp_ == 0 and is_transfer(it["title"]):
                imp_ = 1                       # أخبار المدرب: انتقالات أو مهم (عاجل/إصابة/غياب) بس
            if imp_ == 0 and not (kind != "tg" and leak_avail_rows(it["title"])):
                continue                       # v56: الأخبار المهمة بس
            q.append({"imp": imp_, "title": it["title"], "link": it["link"], "source": it.get("src") or name, "pub": it["pub"] or now,
                      "author": it.get("author", ""), "desc": it.get("desc", ""), "tg": kind == "tg", "transfer": tr, "presser": pr,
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
            return "%s\n%s\n🌐 ترجمة آلية، وممكن تغلط في الأسماء\n🇬🇧 الأصل: %s\n🔗 %s" % (
                head, ar, item["title"], item["link"])
        return "%s\n%s\n🔗 %s" % (head, item["title"], item["link"])
    if item.get("presser"):
        head = "🎙️ المدير الفني (من تقرير صحفي، مش المؤتمر نفسه)"
        body_ = presser_body(item)
        if ar:
            return "%s\n%s\n🌐 ترجمة آلية، وممكن تغلط\n🇬🇧 الأصل: %s\n%s\n🔗 %s" % (
                head, ar, item["title"], body_, item["link"])
        return "%s\n%s\n%s\n🔗 %s" % (head, item["title"], body_, item["link"])
    head = "🕵️ تسريب" if not item.get("tg") else "🕵️ من فابريزيو"
    if ar:
        return "%s (مش مؤكد)\n%s\n🌐 ترجمة آلية، وممكن تغلط في الأسماء\n🇬🇧 الأصل: %s\n🔗 %s" % (
            head, ar, item["title"], item["link"])
    return "%s (مش مؤكد)\n%s\n🔗 %s" % (head, item["title"], item["link"])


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
    if _arabic_ratio(text) >= 0.7:       # المصدر عربي أصلًا: بننشره زي ما هو من غير ترجمة
        return text
    ar = translate_ar(text)
    if ar and _arabic_ratio(ar) >= 0.7:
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
    """كارت خبر: العنوان + نص الخبر كامل جوه الصورة (الخط بيصغر والصورة بتطول عشان كل النص يتحط)."""
    from PIL import ImageDraw
    paras = []
    for sp, q in quotes:
        paras.append("\u200f" + (("%s: «%s»" % (sp, q)) if sp else q))
    ph = _photo(code, (230, 295)) if code else None
    wid = 650 if ph else 940
    hl = _wrap(headline, "b", 50, wid, 5)
    hh = len(hl) * 70
    maxH = 2300
    for size in (36, 34, 32, 30, 28, 26):
        lh = int(size * 1.5)
        laid = [_wrap(t, "r", size, 940, 40) for t in paras]
        body = sum(len(l) * lh + 22 for l in laid)
        top_h = max(hh, 310 if ph else 0)
        H = 200 + top_h + 30 + body + 250
        if H <= maxH:
            break
    else:
        while laid and H > maxH:
            laid.pop()
            body = sum(len(l) * lh + 22 for l in laid)
            H = 200 + top_h + 30 + body + 250
    H = max(H, 720)
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), tag, "b", 50, C_GREEN, "mm")
    img = _panel(img, (40, 165, 1040, H - 160), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    if ph:
        _paste(img, ph, (180, 335))
        d = ImageDraw.Draw(img)
    xr = 1005
    y = 200
    for ln in hl:
        _t(d, (xr, y), ln, "b", 50, C_WHITE, "ra")
        y += 70
    y = max(y, 200 + (330 if ph else 0)) + 24
    d.line((70, y - 12, 1010, y - 12), fill=(255, 255, 255, 60), width=2)
    for ls in laid:
        for ln in ls:
            _t(d, (xr, y), ln, "r", size, C_WHITE, "ra")
            y += lh
        y += 22
    return _png(img)


def news_body(item, maxn=7, maxchars=900):
    """نص الخبر الفعلي: جمل من المقال نفسه (بعد فك لينك جوجل) مترجمة للعربي. فاضي لو المقال مش مقروء."""
    link = item["link"]
    try:
        if "news.google.com" in link:
            link = gn_resolve(link)
        if not link:
            return []
        _t_, sents = _read_sentences(link)
    except Exception as e:
        log("نص الخبر: %s" % e)
        return []
    tw = {w for w in re.findall(r"[a-z]{4,}", _norm(item["title"])) if w not in ("with", "that", "from", "this", "will", "have", "after", "over", "says", "said")}
    out, n, seen_k = [], 0, set()
    for sn in sents:
        sn = re.sub(r"\s+", " ", re.sub(r"</?\w+[^>]*>", " ", sn)).strip()
        low = sn.lower()
        if len(sn) < 35 or any(b in low for b in _JUNK) or low.startswith(("picture", "photo", "image", "watch ", "read ", "see also")) or "on your phone" in low:
            continue
        kk = re.sub(r"[^a-z0-9]", "", low)[:45]
        if kk in seen_k:
            continue
        seen_k.add(kk)
        if not out and tw and not (set(re.findall(r"[a-z]{4,}", _norm(sn))) & tw) and len(out) == 0 and n < 6:
            n += 1
            continue                      # لسه ما وصلناش لجملة عن نفس الموضوع
        a = ar_or_none(sn)
        if not a:
            continue
        out.append(("", a))
        if len(out) >= maxn or sum(len(x[1]) for x in out) >= maxchars:
            break
    return out


_gn_cache = {}
_gn_cool = [0.0, 0.0]
_gn_lock = threading.Lock()
_gn_last = [0.0]


def gn_resolve(link):
    """بيحل لينك أخبار جوجل للينك المقال الأصلي (نفس اللي المتصفح بيعمله، من غير تسجيل دخول). None لو فشل."""
    if link in _gn_cache:
        return _gn_cache[link]
    if time.time() < _gn_cool[0]:
        return None                      # جوجل رافض (429): ما نحاولش ونتعطّل، هنجرب بعد الراحة
    out = None
    try:
        with _gn_lock:                   # مسافة بين الطلبات
            gap = 2.0 - (time.time() - _gn_last[0])
            if gap > 0:
                time.sleep(gap)
            _gn_last[0] = time.time()
        _beat()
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
        if "429" in str(e):
            _gn_cool[0] = time.time() + 10 * 60
            if time.time() - _gn_cool[1] > 600:
                _gn_cool[1] = time.time()
                log("فك لينك جوجل: 429، راحة 10 دقايق (المؤتمرات بتكمل من اللينكات المباشرة)")
            return None                  # ما نخزّنش الفشل: نحاول تاني بعد الراحة
        log("فك لينك جوجل: %s" % str(e)[:80])
    _gn_cache[link] = out
    if len(_gn_cache) > 2000:
        for k_ in list(_gn_cache)[:500]:
            del _gn_cache[k_]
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


def _gw_for_team(tid):
    """رقم الجولة بتاعة أقرب ماتش لسه ما لعبهوش النادي ده (مش بس "الجولة الجاية" العامة، لأن في جولات ميدويك بعضها لسه ما خلصش)."""
    try:
        fx = http_get_json(FPL + "fixtures/") or []
        nowu = datetime.now(timezone.utc)
        c = [f for f in fx if tid in (f.get("team_h"), f.get("team_a")) and f.get("event") and f.get("kickoff_time")
             and not f.get("finished") and not f.get("finished_provisional") and datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00")) > nowu - timedelta(hours=3)]
        if c:
            return min(c, key=lambda f: f["kickoff_time"])["event"]
    except Exception as e:
        log("جولة النادي: %s" % e)
    return _gw_hash()


# علامات إن المقال عن مؤتمر صحفي فعلًا (مش خبر إصابات عام): لازم المقال نفسه يقول كده
PRESS_MARKERS = ("press conference", "news conference", "pre-match", "post-match", "told reporters", "told the media", "told a news",
                 "told bbc", "told sky", "told the club", "speaking ahead", "speaking at", "speaking after", "speaking to the media",
                 "media duties", "presser", "told his press", "told journalists", "said at a press", "said in his press", "in his press")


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


BBC_SLUGS = {"Arsenal": "arsenal", "Aston Villa": "aston-villa", "Bournemouth": "afc-bournemouth", "Brentford": "brentford",
             "Brighton": "brighton-and-hove-albion", "Burnley": "burnley", "Chelsea": "chelsea", "Coventry City": "coventry-city",
             "Crystal Palace": "crystal-palace", "Everton": "everton", "Fulham": "fulham", "Hull City": "hull-city",
             "Ipswich Town": "ipswich-town", "Leeds": "leeds-united", "Liverpool": "liverpool", "Man City": "manchester-city",
             "Man Utd": "manchester-united", "Newcastle": "newcastle-united", "Nott'm Forest": "nottingham-forest",
             "Spurs": "tottenham-hotspur", "Sunderland": "sunderland", "West Ham": "west-ham-united", "Wolves": "wolverhampton-wanderers"}


POOL_FEEDS = [
    ("الجارديان", "https://www.theguardian.com/football/premierleague/rss"),
    ("بي بي سي سبورت", "https://feeds.bbci.co.uk/sport/football/premier-league/rss.xml"),
    ("سكاي سبورتس", "https://www.skysports.com/rss/12040"),
    ("ميرور", "https://www.mirror.co.uk/sport/football/?service=rss"),
    ("إندبندنت", "https://www.independent.co.uk/sport/football/rss"),
    ("ستاندرد", "https://www.standard.co.uk/sport/football/rss"),
    ("مانشستر إيفنينج نيوز", "https://www.manchestereveningnews.co.uk/sport/football/?service=rss"),
    ("إكسبريس", "https://www.express.co.uk/posts/rss/67/football"),
    ("توك سبورت", "https://talksport.com/football/feed/"),
    ("سبورتس مول", "https://www.sportsmole.co.uk/football/rss.xml"),
    ("90min", "https://www.90min.com/feed"),
    ("متشي", "https://metro.co.uk/sport/football/feed/"),
    ("ESPN", "https://www.espn.com/espn/rss/soccer/news"),
    ("ذا صن", "https://www.thesun.co.uk/sport/football/feed/"),
    ("ديلي ميل", "https://www.dailymail.co.uk/sport/premierleague/index.rss"),
    ("فانتازي فوتبول سكاوت", "https://www.fantasyfootballscout.co.uk/feed/"),
]
_pool_cache = [0, []]


def _league_pool():
    if time.time() - _pool_cache[0] < 300 and _pool_cache[1]:
        return _pool_cache[1]
    out, ok = [], []
    for n, u in POOL_FEEDS:
        try:
            its = fetch_feed(u)
        except Exception:
            its = []
        if its:
            ok.append(n)
        out += [(n, it) for it in its]
    _pool_cache[0], _pool_cache[1] = time.time(), out
    log("🎙️ فيدات المؤتمرات العامة: %d شغالة (%s)" % (len(ok), "، ".join(ok)))
    return out


def presser_content(item, tid, club_en):
    """بيدور على نص مقروء لمؤتمر النادي: لينك الخبر نفسه، وبعدين مقالات تانية من أخبار جوجل عن نفس النادي.
    بيرجع {"pts": {فئة: [(جملة، مصدر)]}، "srcs": [أسماء]} أو None لو مفيش محتوى حقيقي. مفيش اختراع: الجمل من نصوص المقالات بس."""
    hit = _pn_cache.get(tid)
    if hit and time.time() - hit[0] < (1500 if hit[1] else 600):
        return hit[1]
    cands = [(item["link"], item.get("source", ""))] if item.get("link") else []
    pubmap = {}
    if item.get("link"):
        pubmap[item["link"]] = item.get("pub")
    stat = {"bbc": 0, "bing": 0, "google": 0, "pool": 0}
    tname = next((t["name"] for t in fpl_cache["bs"]["teams"] if t["id"] == tid), "")
    fresh = lambda it: not (it.get("pub") and time.time() - it["pub"] > 30 * 3600)
    forced = item.get('forced')
    if forced:
        cands = [(u_, 'backfill') for u_ in forced]
        for u_ in forced:
            pubmap[u_] = item.get('pub')
    if not forced:
        # 1) بي بي سي: فيد الفريق المباشر (لينكات مباشرة، مش بتتحظر زي جوجل)
        tname = next((t["name"] for t in fpl_cache["bs"]["teams"] if t["id"] == tid), "")
        slug = BBC_SLUGS.get(tname)
        if slug:
            try:
                for it in fetch_feed("https://feeds.bbci.co.uk/sport/football/teams/%s/rss.xml" % slug)[:12]:
                    if fresh(it) and "/videos/" not in it["link"]:
                        cands.append((it["link"].split("?")[0], "بي بي سي سبورت"))
                        pubmap[it["link"].split("?")[0]] = it.get("pub")
                        stat["bbc"] += 1
            except Exception as e:
                log("بحث مؤتمر %s (BBC): %s" % (club_en, e))
        # 1b) فيدات الدوري العامة (جاردian، سكاي، ميرور، سبورتس مول...): بنفلتر العناوين بكلمات النادي. مش بتتحظر زي جوجل/بينج
        try:
            cwords = [w.lower() for w in CLUB_ALIASES.get(tname, ("", [club_en.lower()]))[1]]
            for pn, pit in _league_pool():
                tl_ = pit["title"].lower()
                if fresh(pit) and any(w in tl_ for w in cwords) and "/video" not in pit["link"] and "/live" not in pit["link"]:
                    cands.append((pit["link"].split("?")[0], pn))
                    pubmap[pit["link"].split("?")[0]] = pit.get("pub")
                    stat["pool"] = stat.get("pool", 0) + 1
        except Exception as e:
            log("بحث مؤتمر %s (فيدات عامة): %s" % (club_en, e))
        # 2) بينج نيوز RSS: اللينك الحقيقي جوه بارامتر url (مفيش فك جوجل)
        for q in ("%s+press+conference+team+news" % club_en.replace(" ", "+"), "%s+boss+injury+news+ahead+of" % club_en.replace(" ", "+")):
            try:
                for it in fetch_feed("https://www.bing.com/news/search?q=%s&format=rss&setlang=en-GB" % q)[:10]:
                    if not fresh(it):
                        continue
                    real = urllib.parse.parse_qs(urllib.parse.urlparse(it["link"]).query).get("url", [None])[0]
                    if real and real.startswith("http"):
                        host = urllib.parse.urlparse(real).netloc.replace("www.", "")
                        cands.append((real, it.get("src") or host))
                        pubmap[real] = it.get("pub")
                        stat["bing"] += 1
            except Exception as e:
                log("بحث مؤتمر %s (Bing): %s" % (club_en, e))
        # 3) أخبار جوجل (لو مش في راحة 429)
        for q in ("%s+press+conference+team+news+when:1d" % club_en.replace(" ", "+"),
                  "%s+injury+news+boss+says+when:1d" % club_en.replace(" ", "+"),
                  "%s+team+news+ahead+of+when:1d" % club_en.replace(" ", "+")):
            try:
                for it in fetch_feed(_GN % q)[:8]:
                    if not fresh(it):
                        continue
                    cands.append((it["link"], it.get("src") or "?"))
                    pubmap[it["link"]] = it.get("pub")
                    stat["google"] += 1
            except Exception as e:
                log("بحث مؤتمر %s: %s" % (club_en, e))
    _gcool = time.time() < max(_gn_cool[0], _feed_host_cool.get("news.google.com", 0))
    log("🎙️ مرشحين مؤتمر %s: BBC=%d فيدات=%d Bing=%d Google=%d%s" % (club_en, stat["bbc"], stat["pool"], stat["bing"], stat["google"], " (جوجل في راحة 429)" if _gcool else ""))
    cl = [w.lower() for w in CLUB_ALIASES.get(next((t["name"] for t in fpl_cache["bs"]["teams"] if t["id"] == tid), ""), ("", [club_en.lower()]))[1]]
    bs_ = fpl_cache["bs"]
    pts, srcs, tried, seen_l = {}, [], 0, set()
    raw_all = []
    for link, src in cands:
        if tried >= 22:
            break
        if any(b in src.lower() for b in BLOCK_SRC):
            continue
        real = link
        _pub = pubmap.get(link)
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
        _keyl = any("key lines from" in x_.lower() for x_ in sents)
        mine, others = _club_names(bs_, tid)
        if not _pc_pub_ok(tid, _pub):
            log("مقال مؤتمر %s قبل المؤتمر أو تاريخه مجهول: %s" % (club_en, real[:80]))
            continue
        _PCF[0] = bool(item.get('forced'))
        if not _pc_article_ok(tid, tl, sents):
            log("مقال مش مؤتمر (بدون علامة مؤتمر صحفي): %s" % real[:80])
            continue
        raw_all.append([x_ for x_ in sents if len(x_) < 600 and not x_.startswith("Published")])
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
    res = {"pts": pts, "srcs": srcs, "raw": raw_all} if pts else None
    if res is None and item.get("rows_fixed") and raw_all:
        res = {"pts": pts, "srcs": srcs or ["backfill"], "raw": raw_all}
    if res or time.time() >= max(_gn_cool[0], _feed_host_cool.get("news.google.com", 0)):
        _pn_cache[tid] = (time.time(), res)         # لو جوجل في راحة ما نخزّنش الفشل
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
    if any(w in t for w in ("nobody else", "no one else", "no other injur", "no new injur", "no injur", "no further injur", "everyone else", "no fresh injur", "no injury concern")):
        return None, ""                 # "مفيش إصابات تانية": مش حالة لاعيب
    reason = next((ar for en, ar in _BODY_AR if en in t), "")
    susp = any(w in t for w in ("suspen", "banned", "red card", "yellow cards", "dismissal", "sent off"))
    if susp and reason == "":
        reason = "إيقاف"
    neg = any(w in t for w in ("not be available", "won't be available", "unavailable", "ruled out", "remain out", "still out",
                               "will miss", "to miss", "misses", "missing", "sidelined", "absentee", "out for", "out until",
                               "will be without", "without ", "yet to feature", "still remains", "remains sidelined",
                               "won't play", "wont play", "will not play", "not play", "won't feature", "will not feature", "not feature",
                               "won't be involved", "will not be involved", "isn't available", "is not available", "aren't available",
                               "not fit", "unfit", "no chance", "is out", "are out", "he's out", "he is out", "out injured", "is injured",
                               "are injured", "remains injured", "still injured", "injured and", "not in the squad", "won't be in the squad",
                               "not part of", "set to miss", "set to be out", "long-term injury", "long term injury", "ruled him out",
                               "ruled out", "not travel", "won't travel", "will not travel", "season-ending", "surgery", "weeks out", "months out"))
    if re.search(r"\b(not|n't|never|unlikely|no chance)\b\W+(?:\w+\W+){0,4}(return\w*|play\w*|train\w*|fit|available|feature|involved|start\w*|make it)\b", t) and not any(w in t for w in ("whether", "yet to confirm", "had not confirmed", "not confirmed")):
        neg = True
    served = any(w in t for w in ("served", "available again", "available after", "returns from", "back from suspension",
                                  "completed his suspension", "has become available", "become available", "now available",
                                  "will be available", "is available", "are available", "back available", "available for", "fit and available", "fully fit", "is fit", "are fit", "fit to play"))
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


_PC_CL_SPLIT = re.compile(r"\s*(?:;|,\s*while\s|\swhile\s|,\s*but\s|\sbut\s|,\s*though\s|\sthough\s|\sdespite\s|\salthough\s)\s*", re.I)
_PC_DOUBT = re.compile(r"dead leg|should be available|sore\b|knock|hopeful|optimistic|touch and go|\bdoubts?\b|late decision|late fitness|could return|may return|might return|some part in|play some part|fitness test|\bassess", re.I)
_PC_OUT = re.compile(r"will miss|won'?t play|will not play|ruled out|remains? out|still out|absent|injured|injury|injuries|sidelined|suspended|suspension|\bout\b|miss\b", re.I)


def _pc_players(bs, tid):
    """مطابقات لاعيبة النادي: كلمة مفردة (≥4 حروف، فريدة) أو عبارة من كلمتين (Le Fee)."""
    single, phrase = {}, {}
    for el in bs["elements"]:
        if el["team"] != tid:
            continue
        for nm in {_norm(el["second_name"]).strip(), _norm(el["web_name"]).strip()}:
            nm = nm.lower()
            if " " in nm:
                if len(nm) >= 5 and all(p_.isalpha() for p_ in nm.split()):
                    phrase.setdefault(nm, []).append(el)
            elif len(nm) >= 4 and nm.isalpha() and nm not in STOP_SHORT:
                single.setdefault(nm, []).append(el)
    return single, phrase


def _pc_extract(bs, tid, raw_lists, src="?"):
    """كل لاعيب المدرب/المقال ذكره: جملة بجملة وعبارة بعبارة (while/but/though)، وجملة "Both remain doubts" بترجع للي قبلها.
    بيرجع {id: [حالة، سبب، مصدر، False، el]} (نفس شكل found). الأولوية: أول ذكر، والشك بيرفع 'رجوع' لـ'مشكوك'."""
    single, phrase = _pc_players(bs, tid)
    found = {}
    for sents in raw_lists:
        prev = []
        for sn in sents:
            for cl in _PC_CL_SPLIT.split(sn):
                n = " " + re.sub(r"[^a-z ]", " ", _norm(cl).lower()) + " "
                words = set(n.split())
                hit = {}
                for nm, es in single.items():
                    if nm in words and len(es) == 1:
                        hit[es[0]["id"]] = es[0]
                for ph, es in phrase.items():
                    if " " + ph + " " in n and len(es) == 1:
                        hit[es[0]["id"]] = es[0]
                low = cl.lower()
                st, why = _sent_status(cl)
                if not (any(w_ in low for w_ in ("no new injur", "nobody else", "no other injur", "everyone else"))):
                    if _PC_DOUBT.search(low) and not re.search(r"will miss|won'?t play|will not play|ruled out|remains? out", low):
                        st = "doubt"
                    elif st is None and re.search(r"back in (?:first-team |full |team |light )?training|returned to training|returns? to training", low):
                        st = "back"
                    elif st is None and _PC_OUT.search(low):
                        st = "out"
                        why = why or next((ar for en, ar in _BODY_AR if en in low), "") or ("إيقاف" if "suspen" in low else "")
                else:
                    st = None
                if not hit and st and prev and re.search(r"\b(both|all|they|these|each|those)\b", low):
                    hit = {e["id"]: e for e in prev}
                if hit:
                    prev = list(hit.values())
                if not hit or len(hit) > 12 or not st:
                    continue
                for pid, el in hit.items():
                    cur = found.get(pid)
                    if cur is None:
                        found[pid] = [st, why, src, False, el]
                    elif cur[0] == "back" and st in ("doubt", "out"):
                        cur[0], cur[1] = st, why or cur[1]
    return found


def presser_status_rows(bs, tid, res):
    """[(حالة، اسم اللاعيب، سبب)] من جمل المقالات (اللاعيب لازم يكون في فريق FPL للنادي) + FPL الرسمي للناقص. + سطر 'مفيش إصابات جديدة' لو اتقال."""
    els = {}
    for el in bs["elements"]:
        if el["team"] == tid:
            for nm in {_norm(el["second_name"]).strip(), _norm(el["web_name"]).strip()}:
                if len(nm) >= 4 and " " not in nm and nm.isalpha() and nm not in STOP_SHORT:
                    els.setdefault(nm, []).append(el)
    found, noinj = {}, False
    try:
        found = _pc_extract(bs, tid, res.get("raw") or [])
    except Exception as e_:
        log("استخراج المؤتمر: %s" % e_)
        found = {}
    for cat_sents in ([] if found else res["pts"].values()):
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
    for el in ([] if True else bs["elements"]):       # FPL الرسمي: لاعيبة النادي المصابين/المشكوك فيهم واللي المقالات ما ذكرتهمش
        if el["team"] == tid and el["id"] not in seen and el.get("status") in fplst and (el.get("news") or "").strip() \
                and float(el.get("selected_by_percent") or 0) >= 1.0:
            low = el["news"].lower()
            why = next((ar for en, ar in _BODY_AR if en in low), "") or ("إيقاف" if "suspen" in low else "")
            rows.append((fplst[el["status"]], el, why))
    order = {"out": 0, "doubt": 1, "back": 2}
    rows.sort(key=lambda r: (order[r[0]], -float(r[1].get("selected_by_percent") or 0)))
    return rows[:16], noinj



NAME_AR_EXTRA = {"McBurnie": "ماكبيرني", "Yirenkyi": "يرينكي", "Tomiyasu": "تومياسو", "Gudmundsson": "جودموندسون", "Bogle": "بوجل", "Kluivert": "كلويفرت", "Wharton": "وارتون", "Mitchell": "ميتشل", "Xhaka": "تشاكا", "E.Le Fée": "لو في", "Le Fée": "لو في", "Mukiele": "موكيلي", "Diarra": "ديارا", "Mundle": "موندال", "Brobbey": "بروبي", "Emersonn": "إيمرسون", "Gboho": "غبوهو", "Florentino": "فلورنتينو", "Davis": "ديفيس", "O'Shea": "أوشي",
                 "Mfuni": "مفوني", "van Ewijk": "فان إيويك", "Khalaili": "خليلي", "Acheampong": "أتشيامبونغ",
                 "Chavarria": "شافاريا", "Fofana": "فوفانا", "Cherif": "شريف", "Hamer": "هامر", "Tzolakis": "تزولاكيس",
                 "Stroud": "ستراود", "Ajayi": "أجايي", "Giles": "جايلز", "Johnson": "جونسون", "Kamara": "كامارا",
                 "Diouf": "ديوف", "Gomes": "غوميز", "Anthony": "أنتوني", "Hornicek": "هورنيتشيك", "Horníček": "هورنيتشيك",
                 "Osula": "أوسولا", "Dedić": "ديديتش", "Lukić": "لوكيتش", "Fatawu": "فتاو", "Maeda": "مايدا"}
_TR_DIG = [("sch", "ش"), ("tch", "تش"), ("sh", "ش"), ("ch", "تش"), ("th", "ث"), ("ph", "ف"), ("gh", "غ"), ("kh", "خ"), ("ck", "ك"),
           ("ng", "نغ"), ("tz", "تس"), ("ts", "تس"), ("dj", "ج"), ("ou", "و"), ("oo", "و"), ("ee", "ي"), ("ea", "ي"),
           ("ai", "اي"), ("ay", "اي"), ("ie", "ي"), ("ei", "اي"), ("au", "او"), ("ow", "او"), ("qu", "كو")]
_TR_C = dict(b="ب", c="ك", d="د", f="ف", g="غ", h="ه", j="ج", k="ك", l="ل", m="م", n="ن", p="ب", q="ك", r="ر", s="س",
             t="ت", v="ف", w="و", x="كس", z="ز")


def _translit_word(w):
    w = "".join(c for c in unicodedata.normalize("NFKD", w.lower()) if not unicodedata.combining(c))
    w = w.replace("ø", "o").replace("æ", "ae").replace("ß", "ss").replace("đ", "d").replace("ł", "l").replace("ı", "i")
    w = re.sub(r"[^a-z]", "", w)
    if len(w) > 3 and w.endswith("e") and w[-2] not in "aeiouy":
        w = w[:-1]                                  # e صامتة في الآخر
    out, i, first = [], 0, True
    while i < len(w):
        for dg, ar in _TR_DIG:
            if w.startswith(dg, i):
                out.append(ar); i += len(dg); break
        else:
            c = w[i]
            nxt = w[i + 1] if i + 1 < len(w) else ""
            if c in "aeiou":
                v = {"a": "ا", "e": "ي", "i": "ي", "o": "و", "u": "و"}[c]
                if first:
                    v = {"a": "أ", "e": "إ", "i": "إ", "o": "أ", "u": "أ"}[c]
                elif c in "ae" and nxt and nxt not in "aeiouy" and i + 1 != len(w) - 0 and out and out[-1] not in "اويأإ":
                    v = "" if c == "a" else "ي"        # حرف علة قصير في النص: نحذف a ونحتفظ بـ e كياء
                out.append(v); i += 1
            elif c == "y":
                out.append("ي"); i += 1
            elif c == "c" and nxt in ("e", "i", "y"):
                out.append("س"); i += 1
            elif c == "g" and nxt in ("e", "i", "y") and i + 1 < len(w) - 1:
                out.append("ج"); i += 1
            else:
                out.append(_TR_C.get(c, "")); i += 1
                if nxt == c:
                    i += 1                         # حرف مضاعف
        first = False
    r = "".join(out)
    return re.sub("(.)\\1{2,}", "\\1\\1", r)


_tr_cache = {}


def translit_ar(name):
    """نطق عربي تقريبي لاسم لاتيني (قاعدة مش ترجمة). بنشيل الحروف الأولى (M.) ونفصل الكلمات."""
    if name in _tr_cache:
        return _tr_cache[name]
    nm = re.sub(r"\b[A-Z]\.\s*|\s+[A-Z]\.$", " ", name).strip()
    nm = re.sub(r"(?i)^van den ", "فان دن ", nm)
    nm = re.sub(r"(?i)^van der ", "فان دير ", nm)
    nm = re.sub(r"(?i)^(van|von|de|di|da|dos|le|el) ", lambda m: {"van": "فان ", "von": "فون ", "de": "دي ", "di": "دي ", "da": "دا ", "dos": "دوس ", "le": "لو ", "el": "إل "}[m.group(1).lower()], nm)
    def _w(x):
        if re.fullmatch("[\u0600-\u06ff]+", x):
            return x
        if x.lower().startswith("mc") and len(x) > 3:
            return "ماك" + _translit_word(x[2:])
        return _translit_word(x)
    parts = [_w(x) for x in re.split(r"[\s\-']+", nm) if x]
    r = " ".join(p_ for p_ in parts if p_) or name
    _tr_cache[name] = r
    return r


def _name_pc(el):
    """اسم لاعيب في كارت المؤتمر: عربي من القاموس بس؛ لو مفيش تهجئة عربية معروفة، الاسم بالإنجليزي (طلب كريم)."""
    wn = el["web_name"]
    return NAME_AR_EXTRA.get(wn) or PLAYER_AR.get(wn) or wn


def _name_ar(el):
    """اسم عربي موثوق بس من القاموس (PLAYER_AR/الإضافي). مش متأكدين من التهجئة = الاسم الإنجليزي زي ما هو، ممنوع نطق متخمّن (قاعدة كريم)."""
    wn = el["web_name"]
    return NAME_AR_EXTRA.get(wn) or PLAYER_AR.get(wn) or wn


_PN_CACHE = {}


def card_status(title, sub, rows, note, source_line, foot="مصدر خارجي · الحالة من تقارير الصحف وFPL الرسمي"):
    """سطر لكل لاعيب: أيقونة حالة (❌ ⚠️ ✅ مرسومة) + الاسم + سبب قصير. زي كروت مؤتمرات القناة."""
    from PIL import ImageDraw
    rows = [r for r in rows if r and str(r[1]).strip()]          # مفيش صف فاضي
    n = max(len(rows), 1)
    rh = 84
    H = 170 + 45 + n * rh + (70 if note else 0) + 30 + 150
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
        why = why if (why and re.fullmatch(r"[\u0600-\u06ff ]{1,14}", str(why))) else ""
        txt = "\u200f" + (name + (" (%s)" % why if why else ""))
        if len(txt) > 30 and " & " in txt:
            _ls, _cur = [], ""
            for _w in txt.replace("\u200f", "").split(" "):
                if _cur and len(_cur) + len(_w) + 1 > 30:
                    _ls.append(_cur)
                    _cur = _w
                else:
                    _cur = (_cur + " " + _w).strip()
            _ls.append(_cur)
            _ls = _ls[:3]
            _lh = 34 if len(_ls) > 2 else 38
            _y0 = cy - (len(_ls) - 1) * _lh / 2
            for _k, _l in enumerate(_ls):
                _t(d, (925, int(_y0 + _k * _lh)), "\u200f" + _l, "b", 32 if len(_ls) > 2 else 36, C_WHITE, "rm")
        else:
            _t(d, (925, cy), txt, "b", _fit(txt, "b", 44, 860, 28), C_WHITE, "rm")
        y += rh
    if note:
        _t(d, (985, y + 30), "\u200f" + note, "r", 36, C_MUTE, "rm")
    img = _panel(img, (40, H - 130, 1040, H - 30))
    d = ImageDraw.Draw(img)
    _t(d, (1010, H - 95), source_line, "b", _fit(source_line, "b", 34, 940, 22), C_GREEN, "rm")
    _t(d, (1010, H - 55), foot, "r", 22, C_MUTE, "rm")
    return _png(img)


def publish_presser(item):
    if not PRESSER_OWN:
        return True                 # قرار كريم: المؤتمرات من القناة بس، مفيش كروت من كلام المدربين
    _pc_cur["tid"] = None
    r = _publish_presser(item)
    if r == "skip":
        # المؤتمر نزل قبل كده: أي خبر إصابة/غياب بعده بينزل نص عادي (اللاعيب ❌/⚠️)، مش كارت مؤتمر تاني
        try:
            if item.get("title"):
                leak_avail_post(item)
        except Exception as e:
            log("خبر بعد المؤتمر: %s" % e)
        return True
    if r:
        try:
            _pc_mark_posted(_pc_cur["tid"])
        except Exception as e:
            log("تسجيل المؤتمر: %s" % e)
    return r


def _publish_presser(item):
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
    _pc_cur["tid"] = tid
    if _pc_wait(tid):
        log("🎙️ مؤتمر %s لسه ما خلصش حسب الجدول، مستني" % club_en)
        return False
    res = presser_content(item, tid, club_en)
    if not res:
        return False
    if item.get("rows_fixed"):
        # تعويض مراجَع يدويًا: الصفوف اتكتبت من قراءة المقال، والكود بيتأكد إن اسم كل لاعيب موجود فعلًا في نص المقال اللي عدّى البوابة
        _txt = _norm(" ".join(" ".join(r_) for r_ in (res.get("raw") or []))).lower()
        prow, noinj = [], True
        for st_, wn_, why_ in item["rows_fixed"]:
            el_ = next((e_ for e_ in bs["elements"] if e_["team"] == tid and _norm(e_["web_name"]).lower() == _norm(wn_).lower()), None)
            if not el_ or not any(len(t_) >= 4 and t_ in _txt for t_ in (_norm(el_["second_name"]).lower().split() + _norm(el_["web_name"]).lower().split())):
                log("تعويض مؤتمر %s: %s مش موجود في النص، بلغي الكارت" % (club_en, wn_))
                return False
            prow.append((st_, el_, why_))
    else:
        prow, noinj = presser_status_rows(bs, tid, res)
    if not prow and not noinj:
        return False                       # مفيش حالة لاعيب مؤكدة من مصدر مقروء: ما ننزلش كارت فاضي
    club_ar = _tn(bs, tid)
    icon = {"out": "❌", "doubt": "⚠️", "back": "✅"}
    # طلب كريم: كارت المؤتمر بينزل بكل اللي اتقال فيه (غياب مستمر أو جديد)، مفيش فلترة "معلومة جديدة"
    prevd = state.setdefault("presser_prev", {}).setdefault(str(tid), {})
    rows = [(st, _name_pc(el), why) for st, el, why in prow]
    for st, el, _w in prow:
        prevd[str(el["id"])] = st
    # ما نكررش كارت نفس النادي النهارده: ننزل بس لو فيه لاعيب/حالة جديدة عن اللي نزل قبل كده
    sigd = state.setdefault("presser_sig", {})
    today_k = cairo_day()
    _now = time.time()
    # ذاكرة 72 ساعة لكل نادي (مش بس النهارده): كل توقيع "لاعب:حالة" اتنشر مرة ما بيتنشرش تاني
    team_sig = sigd.setdefault("t", {}).setdefault(str(tid), {})
    for k_ in [k_ for k_, ts_ in team_sig.items() if _now - ts_ > 72 * 3600]:
        del team_sig[k_]
    new_sigs = {"%s:%s" % (el["id"], st) for st, el, _w in prow}
    # مؤتمر واحد لكل نادي: أول ما ينزل، النادي ده بيتقفل 30 ساعة حتى لو المحتوى اتغير شوية أو الريستارت حصل
    pcl = state.setdefault("presser_club", {})
    for k_ in [k_ for k_, ts_ in pcl.items() if _now - ts_ > 30 * 3600]:
        del pcl[k_]
    if str(tid) in pcl or (new_sigs and new_sigs <= set(team_sig)):
        log("مؤتمر %s: نزل قبل كده، بتخطاه" % club_en)
        return "skip"
    try:
        pass                            # القفل بيتسجل بعد النشر الفعلي تحت: مفيش "اتسجل من غير ما ينزل" تاني
    except Exception:
        pass
    # "جاهزية باقي اللاعبين": بس لو 1-2 غايبين/مشكوك فيهم، والمصدر قال إن الباقي جاهز أو FPL مفيهوش حد تاني متعلّم
    n_bad = sum(1 for r in rows if r[0] != "back")
    shown = {el["id"] for _st, el, _w in prow}
    _PH = ("rest of the squad", "rest of the team", "everyone else", "all other players", "other players are fit",
           "otherwise fully fit", "otherwise a full", "full-strength", "full strength", "no other injur", "no other absen",
           "no further injur", "no new injur", "no fresh injur", "everybody else", "remaining players are fit", "rest are fit")
    src_says = any(w in sn.lower() for cat in res["pts"].values() for sn, _src in cat for w in _PH)
    fpl_clear = not any(el["team"] == tid and el.get("status") in ("i", "s", "d") and el["id"] not in shown for el in bs["elements"])
    note = "باقي اللاعبين جاهزين"          # طلب كريم: كل كارت مؤتمر بيخلص بالسطر ده
    gw = _gw_for_team(tid)
    srcs = ""
    def _continuing(el_):
        try:
            if el_.get("status") not in ("i", "u"):
                return False                      # الإيقاف الجديد مش "استمرار غياب"
            na = str(el_.get("news_added") or "")[:10]
            return bool(na) and na <= time.strftime("%Y-%m-%d", time.gmtime(time.time() + 2 * 3600 - 2 * 86400))
        except Exception:
            return False
    _cn = [_name_pc(el_) for st_, el_, w_ in prow if st_ == "out" and _continuing(el_)]
    if _cn:
        _nr, _dn = [], False
        for (st_, el_, w_), r_ in zip(prow, rows):
            if st_ == "out" and _continuing(el_):
                if not _dn:
                    _nr.append(("out", "استمرار غياب " + " & ".join(_cn), ""))
                    _dn = True
            else:
                _nr.append(r_)
        rows = _nr
    _out = [nm for st, nm, w in rows if st == "out"]
    _bk = [nm for st, nm, w in rows if st == "back"]
    _db = [nm for st, nm, w in rows if st == "doubt"]
    summ = []
    for _o in [x for x in _out if x.startswith("استمرار")]:
        summ.append(_o)
    _out = [x for x in _out if not x.startswith("استمرار")]
    if _out:
        summ.append("غياب: " + "، ".join(_out))
    if _db:
        summ.append("مشكوك: " + "، ".join(_db))
    if _bk:
        summ.append("عودة: " + "، ".join(_bk))
    cap = "🎩 مؤتمر %s" % club_ar + ((" · " + " | ".join(summ)) if summ else (" · " + note if note else ""))
    full = "🎩 مؤتمر %s\n" % club_ar + "\n".join("%s %s%s" % (icon[st], nm, (" (%s)" % w) if w else "") for st, nm, w in rows)
    if note:
        full += "\n" + note
    gw = _gw_for_team(tid)
    sub = ("الجولة %d" % gw) if gw else ""
    png = None
    try:
        _fmt = lambda r_: r_[1] + (" (%s)" % r_[2] if r_[2] and re.fullmatch(r"[\u0600-\u06ff ]{1,14}", str(r_[2])) else "")
        _outs = [r_ for r_ in rows if r_[0] == "out"]
        _dbs = [r_ for r_ in rows if r_[0] == "doubt"]
        _bks = [r_ for r_ in rows if r_[0] == "back"]
        card_rows = list(_outs)
        if _dbs:
            card_rows.append(("doubt", "مشكوك في: " + " & ".join(_fmt(r_) for r_ in _dbs), ""))
        if _bks:
            card_rows.append(("back", "جاهزين: " + " & ".join(_fmt(r_) for r_ in _bks), ""))
        if note:
            card_rows.append(("back", note, ""))
        png = card_status("مؤتمر %s الصحفي" % club_ar, sub, card_rows, "", "من المؤتمر الصحفي · مرة واحدة للنادي", foot="الحالة من كلام المدرب في المؤتمر")
    except Exception as e:
        log("كارت المؤتمر: %s" % e)
    if png:
        res_ = send_card_png(png, cap)      # طلب كريم: المؤتمر كارت صورة (❌ غائب ⚠️ مشكوك ✅ جاهز + سطر جاهزين)، مرة واحدة لكل نادي
    else:
        txt_ = club_ar + "\n" + "\n".join("%s %s %s" % (nm, icon[st], {"out": "غايب", "doubt": "مشكوك", "back": "جاهز"}[st]) for st, nm, w in rows if str(nm).strip())
        res_ = send(txt_)
    if not res_:
        return False                        # الإرسال فشل: منقفلش النادي ونحاول تاني
    pcl[str(tid)] = _now
    for k_ in new_sigs:
        team_sig[k_] = _now
    try:
        save_state()
        remote_backup(force=True)           # القفل بيتسجل بعد النشر الفعلي بس
    except Exception as e:
        log("حفظ المؤتمر: %s" % e)
    return True


_POS_ET = {"goalkeeper": 1, "keeper": 1, "centre-back": 2, "center-back": 2, "centre back": 2, "center back": 2,
           "full-back": 2, "full back": 2, "fullback": 2, "left-back": 2, "right-back": 2, "wing-back": 2, "wing back": 2,
           "defender": 2, "defence": 2, "midfielder": 3, "midfield": 3, "winger": 3,
           "striker": 4, "forward": 4, "centre-forward": 4, "centre forward": 4}
_POS_WORD_RE = re.compile(r"(?i)\b(goalkeeper|keeper|centre[\- ]back|center[\- ]back|full[\- ]?back|left[\- ]back|right[\- ]back|wing[\- ]back|defender|defence|midfielder|midfield|winger|striker|centre[\- ]forward|forward|star|ace|player)\b")


def _name_unnamed_injury(item):
    """طلب كريم: خبر الغياب/الإصابة لازم يسمي اللاعيب، مينفعش "مدافع تشيلسي". بيحدد اللاعيب من بيانات FPL
    (حالة/أخبار رسمية) ومن الأخبار الموثوقة، ولو مفيش لاعيب واحد بثقة بيرجع None = سكوت تام."""
    title = item.get("title", "")
    if item.get("transfer") or _arabic_ratio(title) > 0.5:
        return item
    if not _av_status(title):                            # مش خبر غياب/جاهزية
        return item
    bs = fpl_cache.get("bs")
    if not bs or _av_players(bs, title):
        return item                                      # اللاعيب مذكور بالفعل، أو مفيش بيانات نتأكد بيها
    ct = _club_tid(title, bs)
    if not ct:
        return item
    tid, club_en = ct
    pm = _POS_WORD_RE.search(title)
    pos = _POS_ET.get(re.sub(r"[\- ]{2,}", " ", pm.group(1).lower().replace("-", " ")).strip()) if pm else None
    team_els = [e for e in bs["elements"] if e["team"] == tid and (pos is None or e["element_type"] == pos)]
    fpl_c = {e["id"]: e for e in team_els
             if (e.get("news") or "").strip() or e.get("status") in ("i", "d", "s", "u", "n")
             or (e.get("chance_of_playing_next_round") is not None and e.get("chance_of_playing_next_round") < 100)}
    hits = {}
    try:
        its = fetch_feed(_GN % ('"%s"+(injury+OR+injured+OR+"ruled+out"+OR+"out+for"+OR+fitness+OR+doubt)+when:3d' % club_en.replace(" ", "+")))
    except Exception as e:
        log("بحث تأكيد المصاب (%s): %s" % (club_en, e))
        its = []
    for it2 in its[:15]:
        if _src_weak(it2.get("src")) and not any(dm in (it2.get("link") or "") for dm in CLUB_POTM_DOMAINS):
            continue                                     # مصادر موثوقة أو الموقع الرسمي للنادي بس
        for e in _av_players(bs, (it2.get("title") or "") + " " + (it2.get("desc") or "")):
            if e["team"] == tid and (pos is None or e["element_type"] == pos):
                hits[e["id"]] = e
    pick = None
    if len(hits) == 1 and (not fpl_c or set(hits) <= set(fpl_c)):
        pick = next(iter(hits.values()))                 # الأخبار سمّت لاعيب واحد، ومفيش تعارض مع FPL
    elif not hits and len(fpl_c) == 1:
        pick = next(iter(fpl_c.values()))                # FPL الرسمي عندُه غايب واحد بس في المركز ده
    if not pick:
        log("خبر غياب من غير اسم (%s): مفيش لاعيب واحد مؤكد (FPL: %d، أخبار: %d)، سكوت" % (club_en, len(fpl_c), len(hits)))
        return None
    full = (pick["first_name"] + " " + pick["second_name"]).strip()
    if pm:
        newt = title[:pm.end()] + " " + full + title[pm.end():]
    else:
        al = CLUB_ALIASES.get(next((t2["name"] for t2 in bs["teams"] if t2["id"] == tid), ""), (club_en, []))
        m2 = None
        for w in al[1]:
            m2 = re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", title.lower())
            if m2:
                break
        if not m2:
            return None
        newt = title[:m2.end()] + " " + full + title[m2.end():]
    log("خبر غياب من غير اسم: اتأكدنا إنه %s (%s)، هيتنشر بالاسم" % (full, club_en))
    item = dict(item)
    item["title"] = newt
    return item


def publish_news(item, tag, tag_emoji, transfer=False, coach=False):
    """بينزل الخبر كارت بالعربي. False = الترجمة فشلت (يتعاد بعدين). مفيش رابط ولا إنجليزي في الجروب."""
    if coach and item.get("presser") and (item.get("presser_only") or not is_manager_story(item["title"])):
        with _presser_lock:
            return publish_presser(item)      # مؤتمر حقيقي: لازم محتوى مقروء، مفيش عنوان لوحده
    try:
        _it = _name_unnamed_injury(item)
    except Exception as e:
        log("تأكيد اسم المصاب: %s" % e)
        return False                                     # مشكلة مؤقتة في التأكيد: الخبر يتعاد بعدين
    if _it is None:
        story_mark(item["title"])
        log("خبر غياب من غير اسم مؤكد: اتخطى بهدوء - %s" % item["title"][:80])
        return True                                      # الشك = سكوت، ويتسجّل عشان ما يتعادش
    item = _it
    if story_seen(item["title"]):
        log("خبر متكرر (نفس القصة نزلت قبل كده): %s" % item["title"][:70])
        return True
    ar = ar_or_none(item["title"])
    if not ar:
        return False
    imp_ = item.get("imp")
    if imp_ is None:
        imp_ = news_importance(item["title"])
    if imp_ >= 2:
        ar = "🚨 عاجل: " + ar
    quotes = []
    if coach:
        mode, quotes = presser_quotes_ar(item)
        if mode == "excerpt":
            quotes = [("", "مقتطف من التقرير (مش كلام المدير): " + quotes[0][1])]
    else:
        quotes = []                  # v56: مفيش نص مقال
    code = None
    if not coach:
        try:
            m = match_player(item["title"])
            code = m[1] if m else None
        except Exception as e:
            log("مطابقة اللاعيب: %s" % e)
    # v56: الخبر عنوان بس، من غير مصدر ولا تصنيف ولا هاشتاج. لو الكارت اتبعت، تحته ملخص قصير للي فيه.
    cap = ar
    for sp, q in quotes:
        cap += "\n• " + (("%s: «%s»" % (sp, q)) if sp else q)
    short = ar[:140]
    if _story_check_and_mark(item["title"]):
        log("خبر متكرر (نفس القصة نزلت قبل كده): %s" % item["title"][:70])
        return True
    send_item(ar, item["title"], True)       # v56: عنوان نص بس؛ صورة اللاعيب (لو الخبر عن لاعيب واحد واضح) والعنوان في الكابشن. مفيش كارت نص.
    return True


def _prune_stale(q):
    """بيشيل من الطابور أي خبر أقدم من النافذة (حتى لو اتحجز أثناء ماتش أو قبل ريستارت)."""
    lim = time.time() - max(FEED_MAX_AGE_H, LEAK_MAX_AGE_H) * 3600
    q[:] = [it for it in q if not (it.get("pub") and it["pub"] < lim)]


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
        return "", ""
    if item.get("presser"):
        return "", ""
    return "", ""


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
    if not _hist_ok():
        return 0                          # التاريخ مجهول: مفيش تسريبات/أخبار (الشك = سكوت)
    q = state.get("leak_queue")
    sent = 0
    if not q:
        return 0
    for _ in range(len(q)):
        if sent >= limit:
            break
        held = news_held()
        _prune_stale(q)

        def _sel(it):
            if not _due(it):
                return False
            if it.get("presser") and it.get("presser_only"):
                return True                         # مؤتمر حقيقي: دايمًا
            if not _news_send_ok(it):
                return False                        # تنضيف الطابور القديم: مفيش روتين/تكرار
            if not _news_gw_ok(it.get("title", "")):
                return False                        # ممنوع كلام عن الجولة الجاية قبل ما الحالية تخلص
            if not it.get("presser") and _leak_teams_started(it.get("title", "")):
                return False                        # تسريب عن ماتش بدأ/خلص: ممنوع (كريم 6 ديسمبر)
            if not it.get("transfer") and not it.get("presser") and leak_avail_rows(it.get("title", "")):
                return leak_window_open() and bool(_leak_relevant(it.get("title", "")))   # غياب/جاهزية: في الشباك وعن ماتش جاي بس
            if not it.get("transfer") and not it.get("presser") and it.get("imp") == 1 and not leak_window_open():
                return False
            if held:
                return bool((it.get("presser") and is_presser(it.get("title", ""))) or (it.get("imp") == 1 and not it.get("transfer") and leak_window_open()))
            return night_ok(it.get("imp", 1)) and news_gap_ok(it.get("imp", 1))
        idx = next((i for i, it in enumerate(q) if _sel(it)), None)
        if idx is None:
            break
        item = q.pop(idx)
        if not item.get("transfer") and not item.get("presser") and not _mute["on"]:
            try:
                if leak_avail_post(item):
                    note_recent(item["title"], item["link"], item["source"], False)
                    state["leak_last_sent"] = time.time()
                    sent += 1
                    continue
            except Exception as e:
                log("نص الغياب: %s" % e)
            if item.get("imp") == 0:
                continue                   # دخل الطابور بس عشان فيه غياب، والغياب اتفلتر: ما يتحولش خبر عادي
        if item.get("presser") and not item.get("presser_only") and not item.get("backfill") and is_manager_story(item["title"]):
            item["presser"], item["general"] = False, True      # كلام مدرب من تقرير صحفي مش مؤتمر: خبر عادي بعد الفلتر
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
        if not item.get("presser_only"):
            news_gap_mark()
        if not item.get("transfer"):
            state.setdefault("leak_recent", []).append({"title": item["title"], "link": item["link"],
                                                        "source": item["source"], "t": time.time()})
            del state["leak_recent"][:-40]
        sent += 1
    save_state()
    return sent


# ======================= v56: أخبار مختصرة، تسريبات نص ✅/❌، من غير مصدر =======================
_AV_BENCH = ("unlikely to start", "won't start", "wont start", "will not start", "not to start", "dropped", "benched", "left out",
             "on the bench", "rotated", "axed", "set to be dropped")
_AV_OUT = (" out ", "ruled out", "rule out", "out for", "to miss", "will miss", "misses", "sidelined", "suspended", "suspension", "banned",
           "unavailable", "absent", "surgery", "fracture", "season-ending", "out until", "withdrawn", "pulled out", "pulls out",
           "stretcher", "off injured", "weeks out", "months out", "out injured", " unfit", "not fit", "no chance", "will not play",
           "won't play", "out of the", "out of ", "injur", "hamstring", "thigh", "calf", "ankle", "knee", "groin", "muscle", "strain",
           "broken", "illness", "ill ", "sick", "lay-off", "layoff", "side-lined", "crutch", "walking boot", "not in the squad",
           "won't feature", "will not feature", "not feature", "miss out", "absence", "ineligible", "ruptured", "torn", "tear ",
           "operation", "weeks", "months", "no return", "return date", "long-term", "long term")
_AV_NEG_OK = re.compile(r"\b(not|n't|unlikely|no|without|delayed?|doubt\w*|unable|fail\w*|never)\b\W+(?:\w+\W+){0,4}(return\w*|start\w*|play\w*|fit|available|feature|involved|train\w*)", re.I)
_AV_DOUBT = ("doubt", "fitness test", "late test", "late fitness", "race against time", "concern", "scare", "fears", "fear ",
             "knock", "uncertain", "touch and go", "assessed", "assessment", "scan", "worry", "setback")
_AV_OK_RE = re.compile(r"\b(returns?|returning|fit|passed fit|declared fit|available|starts?|to start|will start|set to start|expected to start|recalled|boost|cleared|expected back|back in training|trained|in line to|back in the squad|back for)\b", re.I)
_AV_ICON = {"ok": "✅", "doubt": "⚠️", "out": "❌"}
_AV_WORD = {"ok": "هيلعب", "doubt": "مشكوك", "out": "مش هيلعب"}
# طلب كريم (4 ديسمبر): الصيغة "هيلعب ✅" / "مش هيلعب ❌" / "على الدكة"، و"غالبًا ..." لما الخبر بيرجّح، و"مشكوك" استثناء نادر (مفيش ترجيح)
_AV_DISP = {"ok": ("✅", "هيلعب"), "lean_ok": ("✅", "غالبًا هيلعب"), "doubt": ("⚠️", "مشكوك"), "bench": ("🪑", "على الدكة"),
            "lean_out": ("❌", "غالبًا مش هيلعب"), "out": ("❌", "مش هيلعب")}
_AV_NOTE = {}        # {id لاعيب: (note, وقت)}: bench / lean_ok / lean_out، بيتحط من leak_avail_rows أو القناة وبيتقري في avail_text (لمدة دقيقتين بس)
_av_lock = threading.Lock()      # فحص+تسجيل التكرار في خطوة واحدة عشان نفس الخبر من طابورين ما ينزلش مرتين
_AV_LEAN_OK = ("unlikely to miss", "not expected to miss", "unlikely to be out", "not expected to be out", "expected to play", "expected to start",
               "likely to play", "likely to start", "set to start", "set to play", "should play", "should start", "should be fit", "expected to be fit",
               "expected to be available", "optimistic", "hopeful", "good chance", "confident", "on track to", "in line to", "edging towards",
               "back in training", "returned to training", "trained", "trains ", "training today")
_AV_LEAN_OUT = ("unlikely to play", "unlikely to feature", "unlikely to be available", "unlikely to return", "not expected to play", "not expected to start",
                "set to miss", "likely to miss", "expected to miss", "major doubt", "serious doubt", "pessimistic", "little chance", "slim chance",
                "doubtful", "not likely", "not expected", "unlikely")


def _av_lean(txt):
    """ترجيح الخبر: 'ok' / 'out' / None (مفيش ترجيح واضح)."""
    l = " " + (txt or "").lower() + " "
    if any(w in l for w in _AV_LEAN_OK[:4]):
        return "ok"
    neg = any(w in l for w in _AV_LEAN_OUT)
    pos = any(w in l for w in _AV_LEAN_OK[4:])
    if neg and not pos:
        return "out"
    if pos and not neg:
        return "ok"
    return None


_AV_HARD_OUT = ("ruled out", "rule out", "out for", "will miss", "surgery", "fracture", "season-ending", "out until", "weeks", "months", "suspended",
                "suspension", "banned", "ruptured", "torn", "won't play", "will not play", "stretcher", "withdrawn", "pulled out", "ruled him out")


def _av_refine(txt, st, ctx=None):
    """(حالة، ملاحظة): مشكوك بترجيح -> ok/out + lean؛ غياب بسبب دكة بس -> bench. ctx = العنوان كله (لو اللاعيب الوحيد فيه) عشان الترجيح بيجي في جملة تانية."""
    l = " " + (txt or "").lower() + " "
    lc = ctx or txt
    if st == "out" and any(w in l for w in ("doubt", "fitness test", "knock", "concern", "scare")) and not any(w in l for w in _AV_HARD_OUT):
        st = "doubt"                      # "injury doubt" مش غياب مؤكد: بنشوف الترجيح
    if st == "doubt":
        ln = _av_lean(lc)
        if ln == "ok":
            return "ok", "lean_ok"
        if ln == "out":
            return "out", "lean_out"
        return "doubt", None
    if st == "out" and any(w in l for w in _AV_BENCH) and not any(w in l for w in _AV_OUT):
        return "out", "bench"
    return st, None


def _av_status(txt):
    l = " " + (txt or "").lower().replace("no doubt", "certain").replace("without doubt", "certain") + " "
    if any(w in l for w in _AV_BENCH) or any(w in l for w in _AV_OUT):
        return "out"
    if _AV_NEG_OK.search(l) and not any(w in l for w in ("no doubt", "without doubt")):
        return "out" if "not" in l or "n't" in l or "unlikely" in l or "unable" in l else "doubt"
    if any(w in l for w in _AV_DOUBT):
        return "doubt"
    if _AV_OK_RE.search(l):
        return "ok"
    return None


def _av_players(bs, text):
    """لاعيبة FPL المذكورين في النص بثقة (اسم العيلة بحرف كابيتال، ومش مشترك، أو اسم النادي موجود)."""
    nt = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ']", " ", _norm(text))) + " "
    orig = re.findall(r"[A-Za-zÀ-ÿ\-']+", text)
    caps = {re.sub(r"[^a-z0-9\-]", "", _norm(w)) for w in orig if w[:1].isupper()}
    idx = {}
    for el in bs["elements"]:
        for key in {re.sub(r"[^a-z0-9\- ]", "", _norm(el["second_name"])).strip(), re.sub(r"[^a-z0-9\- ]", "", _norm(el["web_name"])).strip()}:
            if len(key) >= 4 and key not in STOP_SHORT:
                idx.setdefault(key, []).append(el)
    out = {}
    for key, els in idx.items():
        if (" " + key + " ") not in nt or (" " not in key and key not in caps):
            continue
        if len(els) > 1:
            els = [e for e in els if any((" " + w + " ") in nt for w in _team_words(bs, e["team"]))]
            if len(els) != 1:
                continue
        out[els[0]["id"]] = els[0]
    return list(out.values())


def _recent_played_teams():
    """الفرق اللي ماتشها بدأ أو خلص في آخر ٦ ساعات: أي بوست حالة لاعبين عنها ممنوع (كريم 6 ديسمبر)."""
    try:
        return _started_teams()
    except Exception:
        return set()


def avail_text(bs, rows):
    """rows = [(el, status)]. سطر لكل فريق: هيلعب ✅ فوق، بعدين الباقي، ومش هيلعب ❌ تحت. الترجيح/الدكة من _AV_NOTE، أو من نسبة FPL لو الحالة مشكوك."""
    rp = _recent_played_teams()
    if rp:
        rows = [(el, st) for el, st in rows if el.get("team") not in rp]
        if not rows:
            return ""                  # كل اللاعيبة فرقهم خلصت: سكوت (كان بينزل "غالبًا هيلعب" بعد نهاية الماتش)
    order = ("ok", "lean_ok", "doubt", "bench", "lean_out", "out")
    now_ = time.time()
    byteam = {}
    for el, st in rows:
        nt = (_AV_NOTE.get(el["id"]) or (None, 0))
        k = st
        if nt[0] and now_ - nt[1] < 120 and ((nt[0] == "lean_ok" and st == "ok") or (nt[0] == "lean_out" and st == "out") or (nt[0] == "bench" and st == "out")):
            k = nt[0]
        elif st == "doubt":
            ch = el.get("chance_of_playing_next_round")
            if ch is not None and ch >= 75:
                k = "lean_ok"
            elif ch is not None and ch <= 25:
                k = "lean_out"
        byteam.setdefault(el["team"], {}).setdefault(k, [])
        nm = _name_ar(el)
        if nm not in byteam[el["team"]][k]:
            byteam[el["team"]][k].append(nm)
    blocks = []
    for tid, d in byteam.items():
        ls = [_tn(bs, tid)]
        for k in order:
            if d.get(k):
                ls.append(" & ".join(d[k]) + " " + _AV_DISP[k][0] + " " + _AV_DISP[k][1])
        blocks.append("\n".join(ls))
    return "\n\n".join(blocks)


_WEAK_SRC = ("bing", "google", "جوجل", "caughtoffside", "givemesport", "daily star", "the sun", "90min", "footballtransfers", "metro")
_STRONG_SRC = ("bbc", "sky sports", "guardian", "athletic", "espn", "telegraph", "the times", "fabrizio", "romano", "premier league",
               "fantasy football scout", "independent", "standard", "talksport", "manchester evening", "إكسبريس", "express")
_REPORT_RE = re.compile(r"\b\d{1,2}\s?[-–]\s?\d{1,2}\b|as it happened|player ratings|match report|\b(beat|beats|defeat|defeats|thrash\w*|hat-trick|brace|scores?|scored|equali[sz]er|winner)\b", re.I)


def _src_weak(src):
    sl = (src or "").lower()
    return not sl or any(w in sl for w in _WEAK_SRC) or not any(w in sl for w in _STRONG_SRC)


def _next_ko_hours(tid):
    try:
        now = datetime.now(timezone.utc)
        best = None
        for f in _fx_all():
            if f.get("finished") or not f.get("kickoff_time") or tid not in (f["team_h"], f["team_a"]):
                continue
            h = (datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00")) - now).total_seconds() / 3600.0
            if h > -2 and (best is None or h < best):
                best = h
        return best
    except Exception:
        return None


def leak_avail_rows(item_title, bs=None, source=None):
    bs = bs or fpl_cache.get("bs")
    if not bs or _arabic_ratio(item_title) > 0.5:
        return []
    if _REPORT_RE.search(item_title) and not re.search(r"injur|limp|stretcher|off injured|ruled out|suspended|red card|hamstring|knock", item_title, re.I):
        return []                         # تقرير ماتش/نتيجة: مش خبر غياب/جاهزية
    whole = _av_status(item_title)
    rows = []
    cls = re.split(r"[,;:|]| but | while | as | with | - | – | — | after ", item_title)     # ":" بيفصل العنوان العام (injury news:) عن الأسماء، فحالته ما تتوزعش على لاعيبة تانيين
    mg = []
    for c0 in cls:                         # " and " بيفصل بس لو الجهتين فيهم لاعيب وحالة لكل واحدة
        parts = re.split(r" and ", c0)
        cur = parts[0]
        for nx in parts[1:]:
            if _av_players(bs, cur) and _av_players(bs, nx) and _av_status(cur) and _av_status(nx):
                mg.append(cur)
                cur = nx
            else:
                cur = cur + " and " + nx
        mg.append(cur)
    cls = mg
    for cl in cls:
        pl = _av_players(bs, cl)
        if not pl:
            continue
        st = _av_status(cl)
        if not st and len(cls) == 1 and whole and len(pl) == 1:
            st = whole                      # ✅ ما بتتوارثش من باقي العنوان: لازم الجملة نفسها تقولها
        if st:
            st, nt_ = _av_refine(cl, st, item_title if len(_av_players(bs, item_title)) == 1 else None)
            rows += [(e, st, nt_) for e in pl]
    if not rows:
        pl = _av_players(bs, item_title)
        if whole and len(pl) == 1:         # أكتر من لاعيب في عنوان من غير حالة لكل واحد: ما نوزّعش حالة العنوان عليهم كلهم
            w_, nt_ = _av_refine(item_title, whole)
            rows = [(e, w_, nt_) for e in pl]
    seen, out = set(), []
    for e, st, nt_ in rows:
        if e["id"] in seen:
            continue
        seen.add(e["id"])
        # مطابقة مع FPL الرسمي: لو FPL مسجّله مصاب/موقوف، عنوان صحفي ما ينفعش يعلّمه ✅ (يتشال)؛ ولو مشكوك فيه ✅ بتبقى ⚠️
        ch = e.get("chance_of_playing_next_round")
        fit_fpl = e.get("status") == "a" and (ch is None or ch >= 100) and not (e.get("news") or "").strip()
        if st == "ok":
            if e.get("status") in ("i", "s", "u", "n") or ch == 0:
                continue
            if e.get("status") == "d" or (ch is not None and ch < 100):
                st = "doubt"
            h_ = _next_ko_hours(e["team"])
            if h_ is None or (h_ > 48 and nt_ != "lean_ok"):
                continue                  # ✅ بس لو ماتش الفريق خلال 48 ساعة، غير كده مش تشكيلة
        elif st == "doubt" and fit_fpl:
            pass                          # قرار كريم 4 ديسمبر: الاتجاه اللي الخبر بيرجّحه بس؛ مشكوك استثناء، فمفيش تحويل لمشكوك بسبب FPL
        if nt_:
            _AV_NOTE[e["id"]] = (nt_, time.time())
        out.append((e, st))
    return out[:8]


def _official_done_teams():
    """الفرق اللي نزلت تشكيلتها الرسمية (كريم 5 ديسمبر): أي تسريب/خبر تشكيلة عنها بعد كده ممنوع."""
    od = state.get("off_done") or {}
    if not od:
        return set()
    try:
        fx_all = _cached(("fxall_lu",), 300, lambda: http_get_json(FPL + "fixtures/") or [])
    except Exception:
        return set()
    out = set()
    for fx in fx_all:
        if str(fx.get("id")) in od:
            out.add(fx.get("team_h")); out.add(fx.get("team_a"))
    return out


def _started_teams():
    """الفرق اللي ماتشها بدأ فعلًا (القاعدة الدائمة: التسريبات بس للماتشات اللي لسه مبدأتش)."""
    try:
        fx_all = _cached(("fxall_lu",), 300, lambda: http_get_json(FPL + "fixtures/") or [])
    except Exception:
        return set()
    now = datetime.now(timezone.utc)
    out = set()
    for fx in fx_all:
        if not fx.get("kickoff_time"):
            continue
        try:
            k = _kick(fx)
        except Exception:
            continue
        if now - timedelta(hours=6) <= k <= now:        # ماتش بدأ من ٦ ساعات أو أقل (مش كل تاريخ الموسم)
            out.add(fx.get("team_h")); out.add(fx.get("team_a"))
    return out


def leak_avail_post(item):
    """True = اتنشر كنص ✅/❌ (أو متكرر ومتجاهل). False = مش خبر غياب/جاهزية للاعيب FPL."""
    bs = fpl_cache.get("bs")
    if not bs:
        return False
    rows = leak_avail_rows(item["title"], bs, item.get("source", ""))
    if not rows:
        return False
    odt = _official_done_teams() | _started_teams()
    rows = [(e, st) for e, st in rows if e["team"] not in odt]     # التشكيلة الرسمية نزلت أو الماتش بدأ: مفيش كلام تاني عن التشكيلة
    if not rows:
        return True
    sg = state.setdefault("av_sig", {})
    now = time.time()
    for k in [k for k, t in sg.items() if now - t > 7 * 86400]:
        del sg[k]
    def _dup_(e, st):
        ks = ["%s:%s" % (e["id"], st)]
        if st in ("out", "doubt"):
            ks = ["%s:out" % e["id"], "%s:doubt" % e["id"]]          # غياب/مشكوك لنفس اللاعيب = نفس الخبر (بوت أو قناة)
        return any(k_ in sg for k_ in ks)
    with _av_lock:
        new = [(e, st) for e, st in rows if not _dup_(e, st)]
        if not new:
            return True
        for e, st in new:
            sg["%s:%s" % (e["id"], st)] = now
    txt = avail_text(bs, new)
    if not txt:
        return True
    try:
        if any(st == "out" and float(e.get("selected_by_percent") or 0) >= 10 for e, st in new):
            txt = "🚨 عاجل\n" + txt
    except Exception:
        pass
    send(txt)
    story_mark(item["title"])
    return True


_IMP_URGENT = ("ruled out", "out for", "season-ending", "surgery", "fracture", "stretcher", "suspended", "banned", "sacked", "fired",
               "dismissed", "appointed", "new manager", "here we go", "done deal", "official:", "completes", "completed", "signs ",
               "sacking", "sack decision", "axing", "sack confirmed",
               "signed", "red card", "injury blow", "blow for", "withdrawn", "breaking", "confirmed:", "parts company", "resigns",
               "عاجل", "رسميا", "رسميًا", "إصابة", "غياب", "إيقاف", "إقالة", "تعاقد")
_IMP_NORMAL = ("injur", "doubt", "fitness", "team news", "line-up", "lineup", "starting xi", "predicted xi", "late fitness test",
               "back in training", "returns to training", "spotted in training", "miss the", "will miss", "unavailable", "sidelined")
_IMP_JUNK = ("how to watch", "live blog", "live:", "player ratings", "ratings", "tv channel", "kick-off time", "what time", "quiz",
             "ranked", "predictions", "betting", "odds", "tips:", "podcast", "gallery", "opinion", "column", "highlights",
             "match report", "talking points", "every club", "power rankings", "mailbag", "transfer gossip", "your say", "watch:",
             "fantasy football tips", "best fpl", "who to captain")


def news_importance(title, kind=""):
    """0 = متنزلش، 1 = مهم، 2 = عاجل جدًا (بس ده اللي ينزل بالليل)."""
    t = " " + (title or "").lower() + " "
    urgent = any(w in t for w in _IMP_URGENT)
    if any(w in t for w in _IMP_JUNK) and not urgent:
        return 0
    if urgent:
        return 2
    bs = fpl_cache.get("bs")
    if bs:
        try:
            if any(float(e.get("selected_by_percent") or 0) >= 10 and _av_status(title) for e in _av_players(bs, title)):
                return 2
        except Exception:
            pass
    if any(w in t for w in _IMP_NORMAL):
        return 1
    return 0


NEWS_GAP_MIN, NEWS_GAP_URGENT_MIN = 25, 0     # فاصل للأخبار الروتينية بس؛ العاجل جدًا (imp=2) بيعدّي من غير فاصل


def news_gap_ok(imp):
    gap = (NEWS_GAP_URGENT_MIN if (imp or 0) >= 2 else NEWS_GAP_MIN) * 60
    return time.time() - state.get("news_gap_t", 0) >= gap


def news_gap_mark():
    state["news_gap_t"] = time.time()


_STORY_STOP = {"the", "a", "an", "of", "to", "in", "on", "for", "and", "with", "after", "as", "at", "by", "is", "are", "be", "will", "has", "have",
               "his", "her", "their", "from", "following", "have", "had", "that", "this", "over", "into", "says", "say", "said", "premier", "league", "news", "latest"}


def _story_tokens(title):
    return sorted({w[:4] for w in re.findall(r"[a-z\u0600-\u06ff]{3,}", _norm(title)) if w not in _STORY_STOP})


def _story_topic(title):
    t = title.lower()
    if _av_status(title):
        return "avail"
    if any(w in t for w in TRANSFER_WORDS):
        return "transfer"
    return "other"


def _story_keys(title):
    bs = fpl_cache.get("bs")
    keys = []
    if bs:
        try:
            ids = sorted(e["id"] for e in _av_players(bs, title))[:3]
            if ids:
                keys.append("p:%s:%s" % (",".join(map(str, ids)), _story_topic(title)))
            else:
                tp = _story_topic(title)
                if tp == "avail":                # خبر غياب من غير اسم: نفس النادي/المدرب = نفس القصة (منع تكرار)
                    ct = _club_tid(title, bs)
                    if ct:
                        keys.append("c:%d:%s" % (ct[0], tp))
                    tl = " " + title.lower() + " "
                    mgr = next((k for k in PC_NAME if re.search(r"(?<![a-z])" + re.escape(k) + r"(?![a-z])", tl)), None)
                    if mgr:
                        keys.append("m:%s:%s" % (mgr, tp))
        except Exception:
            pass
    return keys


def story_seen(title):
    """true لو نفس الخبر نزل قبل كده: نفس اللاعيب+الموضوع، أو عنوان متشابه (Jaccard 0.6+). محفوظ في الجيست 7 أيام."""
    now = time.time()
    db = state.setdefault("story_seen", [])
    db[:] = [x for x in db if now - x["t"] < 7 * 86400]
    keys = set(_story_keys(title))
    tok = set(_story_tokens(title))
    for x in db:
        if keys & set(x.get("k", [])):
            return True
        xt = set(x.get("tok", []))
        if tok and xt and len(tok & xt) / float(len(tok | xt)) >= 0.7:
            return True
    return False


def story_mark(title):
    db = state.setdefault("story_seen", [])
    db.append({"k": _story_keys(title), "tok": _story_tokens(title)[:14], "t": time.time()})
    del db[:-300]


_story_lock = threading.Lock()


def _story_check_and_mark(title):
    """ذرّي: لو القصة متسجلة بيرجع True، غير كده يسجّلها ويرجع False — عشان نفس الخبر من طابورين في نفس اللحظة ما ينزلش مرتين."""
    with _story_lock:
        if story_seen(title):
            return True
        story_mark(title)
        if _story_evt_block(title):
            return True                # bo: نفس الحدث (كارت أحمر/هدف ملغي/إقالة) لفريق نزل قبل كده
        if _story_player_block(title):
            return True                # bp: نفس اللاعب + نفس نوع الخبر (عقد/انتقال/إصابة) في ٢٤ ساعة
        return False

# ----------------------- bo: قصة واحدة = بوست واحد + اسم عربي واحد لكل لاعيب -----------------------
STORY_EVT_TTL = 6 * 3600
_EVT_ONCE = {"red", "disallowed", "sacked", "appoint"}     # أحداث بتتكرر بصياغات: واحد بس لكل (حدث + فريق)
_AR_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ة": "ه", "ى": "ي", "ؤ": "و", "ئ": "ي",
                          "ـ": "", "ء": "", "ق": "ك", "ط": "ت", "ذ": "ز", "ظ": "ز", "ث": "س", "ص": "س", "ض": "د"})


def _evt_norm(t):
    """تطبيع للمقارنة: همزات وتاء مربوطة وحروف متقاربة، من غير تشكيل."""
    t = (t or "").lower().translate(_AR_FOLD)
    return re.sub(r"[\u064B-\u065F\u0670]", "", t)


_EVT_KINDS = (
    ("red", r"(كارت احمر|الكارت الاحمر|بطاقه حمرا|البطاقه الحمرا|طرد|مطرود|red card|sent off|sending off|second yellow)"),
    ("disallowed", r"(هدف ملغي|ملغي|الغاه|الغى|الغاء|يلغي|disallow\w*|chalked off|ruled out)"),
    ("contract", r"(عقد جديد|عقدا جديدا|عقدا|تمديد|يمدد|جديد حتى|new contract|new deal|extends|extension|until 20\d\d)"),
    ("sacked", r"(اقاله|الاقاله|اقيل|استقال|sacked|sacking|dismissed|parts company|axed)"),
    ("appoint", r"(مدرب جديد|تعيين|appointed|new manager|unveiled|takes charge)"),
    ("pen", r"(ضربه جزاء|ركله جزاء|penalty)"),
    ("transfer", r"(انتقال|ينتقل|صفقه|رحيل|يرحل|transfer|signs for|signing|joins)"),
    ("injury", r"(اصابه|مصاب|غياب|injur|ruled out for)"),
    ("award", r"(جايزه|افضل لاعب|افضل مدرب|award|player of the month|manager of the month)"),
)


_EVT_PAT = {}

_PRICE_PRED_RE = re.compile(r"(توقع|متوقع|توقعات|predicted|expected|likely|projection)[^.]{0,60}(سعر|أسعار|price)"
                            r"|(سعر|أسعار|price)[^.]{0,60}(هيرتفع|هينزل|ارتفاع|انخفاض|rise|rises|fall|drop)", re.I)


def _is_price_prediction(txt):
    """توقع سعر (مش تغيير فعلي): ممنوع (كريم 11 ديسمبر)."""
    return bool(_PRICE_PRED_RE.search(txt or ""))


def _evt_kinds(t):
    """أنواع الحدث في النص. الباترن بيتطبع بنفس تطبيع النص، فالهمزات/الطاء/القاف ما تفرقش."""
    t = _evt_norm(t)
    out = set()
    for k, p in _EVT_KINDS:
        fp = _EVT_PAT.get(p)
        if fp is None:
            fp = _EVT_PAT[p] = _evt_norm(p)
        if re.search(fp, t):
            out.add(k)
    return out


def _evt_teams(txt, bs):
    """أرقام الفرق المذكورة في النص (عربي أو إنجليزي). مفيش تخمين: اسم النادي بس."""
    out = set()
    t = " " + _evt_norm(txt) + " "
    for tm in (bs.get("teams") or []):
        hit = False
        ar = team_disp({"displayName": tm["name"], "shortDisplayName": tm["name"]})
        if ar and _AR.search(ar) and _evt_norm(ar) in t:
            hit = True
        if not hit:
            for w in [tm["name"]] + list((CLUB_ALIASES.get(tm["name"]) or (None, []))[1]):
                w = (w or "").lower()
                if w and re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", t):
                    hit = True
                    break
        if hit:
            out.add(tm["id"])
    return out


STORY_PLAYER_TTL = 24 * 3600
_PLAYER_STORY_KINDS = {"contract", "transfer", "injury"}


def _story_player_block(txt, bs=None):
    """نفس اللاعب + نفس نوع الخبر (عقد/انتقال/إصابة) في ٢٤ ساعة = بوست واحد (كريم 11 ديسمبر)."""
    bs = bs or fpl_cache.get("bs")
    if not bs or not txt:
        return False
    kinds = _evt_kinds(txt) & _PLAYER_STORY_KINDS
    if not kinds:
        return False
    ids = set()
    try:
        for _n, _c in _players_in_text(txt):
            el = next((e for e in bs["elements"] if str(e["code"]) == str(_c)), None)
            if el:
                ids.add(str(el["id"]))
    except Exception:
        pass
    if not ids:
        try:
            idx = _fk_name_index(bs)
            for w in set(re.findall(r"[\u0600-\u06FF]+", _ar_norm(txt))):
                if w in idx:
                    ids.add(str(idx[w]["id"]))
        except Exception:
            pass
    if not ids:
        return False
    now = time.time()
    db = state.setdefault("story_pl", [])
    db[:] = [x for x in db if now - x.get("t", 0) < STORY_PLAYER_TTL]
    for x in db:
        if (set(x.get("k") or []) & kinds) and (set(x.get("p") or []) & ids):
            return True
    db.append({"k": sorted(kinds), "p": sorted(ids), "t": now})
    return False


def _story_evt_block(txt, bs=None):
    """حدث واحد = بوست واحد: المفتاح على (نوع الحدث + الفريق) مش على صياغة النص.
    نفس الكارت الأحمر أو الهدف الملغي اللي بينزل بصياغتين في نفس الساعة = بوست واحد بس."""
    bs = bs or fpl_cache.get("bs")
    if not bs or not txt:
        return False
    kinds = _evt_kinds(txt) & _EVT_ONCE
    if not kinds:
        return False
    teams = _evt_teams(txt, bs)
    if not teams:
        return False
    now = time.time()
    db = state.setdefault("story_evt", [])
    db[:] = [x for x in db if now - x.get("t", 0) < STORY_EVT_TTL]
    for x in db:
        if (set(x.get("k") or []) & kinds) and (set(x.get("tm") or []) & teams):
            return True
    db.append({"k": sorted(kinds), "tm": sorted(teams), "t": now})
    return False


def _pl_relevant(txt, bs=None):
    """الخبر لازم يخص البريميرليج: نادي من أندية الدوري أو كلمة صريحة عنه. غير كده مفيش بوست (كريم 6 ديسمبر)."""
    bs = bs or fpl_cache.get("bs")
    if not bs or not txt:
        return False
    if _evt_teams(txt, bs):
        return True
    return bool(re.search(r"(بريميرليج|بريميرليغ|الدوري الانجليزي|فانتازي|premier league|fantasy|epl)", _evt_norm(txt)))


_AR_CANON = {"m": None}
_AR_COMMON = {"ضربة", "اصابة", "إصابة", "مباراة", "الدوري", "الفريق", "اللاعب", "لاعبين", "مدرب", "هدفين", "الاهداف",
              "التشكيل", "تشكيلة", "الانتقال", "انتقالات", "الموسم", "الجولة", "نقاط", "النتيجة", "الشوط", "الدقيقة"}


def _ar_key(w):
    """مفتاح تقريبي لاسم عربي: همزات وحروف متقاربة موحّدة، ومن غير حروف العلة المطوّلة."""
    w = _evt_norm(w)
    w = re.sub(r"[اويب]", "", w)
    w = re.sub(r"(.)\1+", r"\1", w)
    return w


def _ar_canon_map():
    if _AR_CANON["m"] is not None:
        return _AR_CANON["m"]
    m = {}
    for v in list(PLAYER_AR.values()) + list(NAME_AR_EXTRA.values()):
        v = (v or "").strip()
        if not v or not _AR.search(v):
            continue
        k = _ar_key(v)
        if len(k) < 3:
            continue
        if k in m and m[k] != v:
            m[k] = ""                  # أكتر من تهجئة لنفس المفتاح: مش بنغيّر حاجة
        else:
            m.setdefault(k, v)
    _AR_CANON["m"] = {k: v for k, v in m.items() if v}
    return _AR_CANON["m"]


def _ar_lev(a, b):
    """مسافة تعديل صغيرة على مفاتيح الأسماء العربية."""
    if a == b:
        return 0
    if not a or not b:
        return max(len(a), len(b))
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


_CLUB_SUFFIX = ("Albion", "United", "City", "Town", "Rovers", "Wanderers", "Athletic", "County", "Forest",
                "Wednesday", "Villa", "Palace", "Hotspur", "Rangers", "Orient", "Stanley", "Argyle")


def _latin_club(title):
    """اسم النادي بالإنجليزي من العنوان (زي ما هو): تسلسل كلمات كابيتال فيه لاحقة نادي معروفة.
    أي نادي بعد كلمة خصم (against/ahead of/clash...) مش نادي الخبر."""
    m0 = _OPP_RE.search(title or "")
    if m0:
        title = (title or "")[:m0.start()]
    for w in _CLUB_SUFFIX:
        for m in re.finditer(r"(?<![A-Za-z])((?:[A-Z][A-Za-z'\-]+\s+){0,2}" + w + r")\b", title or ""):
            cand = m.group(1).strip()
            if cand and cand != w:
                return cand
    m = re.search(r"\b(?:for|at|with|joins?|to|from)\s+((?:[A-Z][A-Za-z'\-]+)(?:\s+[A-Z][A-Za-z'\-]+){0,2})", title or "")
    if m:
        return m.group(1).strip()
    return ""


def _player_club_ar(title):
    """اسم نادي اللاعيب العربي من FPL (مصدر موثوق) لو العنوان فيه اسمه الكامل بالظبط."""
    bs = fpl_cache.get("bs")
    if not bs or not title:
        return ""
    tl = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ']", " ", _norm(title))) + " "
    for e in bs["elements"]:
        full = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\- ]", " ", _norm(e["first_name"] + " " + e["second_name"]))).strip()
        wn = re.sub(r"[^a-z0-9\- ]", "", _norm(e.get("web_name") or "")).strip()
        if (full and (" " + full + " ") in tl) or (wn and " " in wn and (" " + wn + " ") in tl):
            return team_disp({"displayName": next((t["name"] for t in bs["teams"] if t["id"] == e["team"]), ""),
                              "shortDisplayName": next((t["name"] for t in bs["teams"] if t["id"] == e["team"]), "")})
    return ""


def _club_ar(latin):
    """اسم النادي العربي من القاموس لو النادي ده في البريميرليج، وإلا "" (مفيش تخمين)."""
    bs = fpl_cache.get("bs")
    if not bs or not latin:
        return ""
    low = " ".join(latin.lower().split())
    for t in bs["teams"]:
        al = CLUB_ALIASES.get(t["name"]) or (None, [])
        names = {t["name"].lower(), (al[0] or "").lower()}
        if low in names or any(k and (k.startswith(low + " ") or low.startswith(k + " ")) for k in names):
            return team_disp({"displayName": t["name"], "shortDisplayName": t["name"]})
    return ""


def _news_names_fix(ar, title):
    """اسم اللاعب لازم يكون كامل وموثوق: عربي من القاموس لو معروف، واللاتيني زي ما هو لو مش في القاموس.
    ممنوع تخمين وممنوع اسم تاني مخترع (كريم 11 ديسمبر)."""
    if not ar:
        return ar
    el = _news_player_el(title)
    if el:
        arn = (NAME_AR_EXTRA.get(el["web_name"]) or PLAYER_AR.get(el["web_name"]) or "").strip()
        if arn:
            if arn in ar:
                return ar
            parts = [p for p in arn.split() if len(p) >= 3] or [arn]
            toks = re.findall(r"[\u0600-\u06FF]{3,}", ar)
            best, bestd = None, 99
            for t in toks:
                d = min(_ar_lev(_ar_key(t), _ar_key(p)) for p in parts)
                if d < bestd:
                    best, bestd = t, d
            if best and bestd <= 2:
                return ar.replace(best, arn, 1)
            return arn + " — " + ar
        full = (el.get("web_name") or (el["first_name"] + " " + el["second_name"])).strip()
        if full and full.lower() not in ar.lower():
            return full + " — " + ar
        return _ar_names_fix(ar)
    # مش لاعب FPL: الاسم اللاتيني الكامل زي ما هو (ممنوع تخمين عربي)، والعنوان يتكتب من غير أي جزء مخربط
    pre = ""
    mp = re.match(r"^(\s*(?:🚨\s*)?(?:عاجل|عاجلاً|breaking)\s*[:：]\s*)", ar, re.S)
    if mp:
        pre = mp.group(1)
    try:
        cands = [n for n in _wiki_player_names(title, fpl_cache.get("bs")) if len(n.split()) >= 2]
    except Exception:
        cands = []
    nm = " ".join(cands[0].split()[:2]) if cands else ""
    if not nm:
        return _ar_names_fix(ar)
    if nm.lower() in ar.lower():
        return _ar_names_fix(ar)                 # الاسم اللاتيني موجود فعلًا: مفيش حاجة تتصلح
    kinds = _evt_kinds(title)
    if "transfer" in kinds:
        club = _club_ar(_latin_club(title)) or _latin_club(title)      # الانتقال: النادي اللي بيروح له
    else:
        club = _player_club_ar(title) or _club_ar(_latin_club(title)) or _latin_club(title)
    if club:
        club = _club_ar(club) or club
    yr = re.search(r"\b(20\d\d)\b", title)
    if "contract" in kinds:
        return "📝 عقد جديد: %s%s%s" % (nm, (" مع " + club) if club else "", (" حتى " + yr.group(1)) if yr else "")
    if "injury" in kinds:
        return "🚑 إصابة: %s%s" % (nm, (" — " + club) if club else "")
    if "transfer" in kinds:
        return "🔄 انتقال: %s%s" % (nm, (" إلى " + club) if club else "")
    m = re.match(r"^\s*([^:：]{2,60})[:：]\s*(.+)$", ar[len(pre):], re.S)
    if m:
        return pre + nm + ": " + m.group(2).strip()
    return _ar_names_fix(ar)


def _ar_names_fix(txt):
    """اسم واحد لكل لاعيب: أي كلمة عربية بتطابق تقريبيًا اسم في القاموس بتتكتب بالتهجئة الرسمية.
    مش واضح = سايب زي ما هو (دoubt = سكوت، ممنوع تخمين)."""
    if not txt or not _AR.search(txt):
        return txt
    m = _ar_canon_map()

    def _sub(mo):
        w = mo.group(0)
        if len(w) < 5 or w in _AR_COMMON:
            return w                      # كلمة عادية مش اسم: ممنوع تتغيّر
        c = m.get(_ar_key(w))
        return c if (c and c != w) else w

    return re.sub(r"[\u0600-\u06FF]{3,}", _sub, txt)



def night_ok(imp):
    return (not _quiet_hours()) or (imp or 0) >= 2


def fpl_doubts_text(bs, key):
    lo = 1.0 if key == "avail" else 3.0
    rows = []
    for e in bs["elements"]:
        try:
            own = float(e.get("selected_by_percent") or 0)
        except ValueError:
            own = 0
        news = (e.get("news") or "").strip()
        if own < lo or not news or "joined" in news.lower() or "departed" in news.lower():
            continue
        ch = e.get("chance_of_playing_next_round")
        if e.get("status") in ("i", "s", "u", "n") or ch == 0:
            rows.append((own, e, "out"))
        elif e.get("status") == "d" or (ch is not None and ch < 100):
            rows.append((own, e, "doubt"))
    rows.sort(key=lambda x: -x[0])
    rows = rows[:16]
    if not rows:
        return None
    return avail_text(bs, [(e, st) for _o, e, st in rows])


def lineup_text(bs, fx, fx_all, official=None):
    parts = []
    el_ = {e["id"]: e for e in bs["elements"]}
    ctx = _news_ctx(bs, [fx["team_h"], fx["team_a"]]) if not official else None
    try:
        info = None if official else consensus_info(bs, fx)
    except Exception:
        info = None
    for tid in (fx["team_h"], fx["team_a"]):
        ls = [_tn(bs, tid)]
        if official and tid in official:
            xi = [(el_[i], None) for rr in official[tid]["rows"] for i in rr if i in el_]
            ls.append(" - ".join(_name_ar(e) for e, _p in xi) + " ✅")
        else:
            xi = predict_xi(bs, tid, fx_all, ctx, info)
            ok = [e for e, p in xi if p is None or p >= 60]
            dbt = [e for e, p in xi if p is not None and p < 60]
            if ok:
                ls.append(" & ".join(_name_ar(e) for e in ok) + " ✅")
            if dbt:
                ls.append(" & ".join(_name_ar(e) for e in dbt) + " ⚠️")
            xid = {e["id"] for e, _p in xi}
            out = [e for e in bs["elements"] if e["team"] == tid and e.get("status") in ("i", "s", "u") and e["id"] not in xid
                   and float(e.get("selected_by_percent") or 0) >= 1.0]
            out.sort(key=lambda e: -float(e.get("selected_by_percent") or 0))
            if out:
                ls.append(" & ".join(_name_ar(e) for e in out[:6]) + " ❌")
        parts.append("\n".join(ls))
    head = ("✅ التشكيلة الرسمية" if official else "📋 التشكيلة المتوقعة") + " · %s × %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]))
    return head + "\n\n" + "\n\n".join(parts)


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
    if not _hist_ok():
        return False                      # التاريخ مجهول: مفيش أخبار (الشك = سكوت)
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
    _hr = [t for t in (state.get("feed_hr") or []) if time.time() - t < 3600]
    state["feed_hr"] = _hr
    if len(_hr) >= FEED_PER_HOUR:
        return False                      # أقصى خبرين في الساعة
    _prune_stale(q)
    held = news_held()

    def _okq2(it):
        if not _due(it):
            return False
        if it.get("presser") and it.get("presser_only"):
            return True                          # المؤتمرات مستثناة من كتم الماتشات
        if held:
            return False                         # ممنوع أي خبر وأي ماتش شغال
        if not _news_send_ok(it):
            return False                         # تنضيف الطابور القديم: مفيش روتين
        if _leak_teams_started(it.get("title", "")):
            return False                         # خبر عن ماتش بدأ/خلص: ممنوع
        return _news_gw_ok(it.get("title", ""))  # ممنوع كلام الجولة الجاية قبل نهاية الحالية
    idx = next((i for i, it in enumerate(q) if _okq2(it)), None)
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
    state.setdefault("feed_hr", []).append(time.time())
    save_state()
    return True



BACKFILL_PRESSERS = False      # كان بيعيد مؤتمرات النهارده بعد ريستارت: اتقفل عشان مفيش إعادة نشر


def backfill_pressers():
    if not BACKFILL_PRESSERS:
        return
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


# ----------------------- جدول المؤتمرات الصحفية + نزول المؤتمر بعد ما يخلص -----------------------
PC_WAIT_MIN = 25      # المؤتمر بيتحسب خلص بعد بدايته بـ25 دقيقة؛ قبلها ما ننزلش حاجة للنادي ده
PC_EMOJI = {"🕊️": "Brighton", "🕊": "Brighton", "🔵": "Man City", "🍒": "Bournemouth", "🐯": "Hull City", "⭕": "Arsenal", "🐝": "Brentford",
            "🧿": "Chelsea", "🍬": "Everton", "🔴": "Liverpool", "🟣": "Aston Villa", "⚫": "Newcastle", "🩵": "Coventry City", "🪵": "Coventry City",
            "👹": "Man Utd", "🐈\u200d⬛": "Sunderland", "⚪️": "Leeds", "⚪": "Leeds", "🦅": "Crystal Palace", "🌳": "Nott'm Forest",
            "🚜": "Ipswich Town", "🐓": "Spurs", "⬜": "Fulham", "⬜️": "Fulham"}
PC_NAME = {"hurzeler": "Brighton", "hürzeler": "Brighton", "maresca": "Man City", "rose": "Bournemouth", "jakirovic": "Hull City",
           "arteta": "Arsenal", "andrews": "Brentford", "alonso": "Chelsea", "moyes": "Everton", "iraola": "Liverpool",
           "emery": "Aston Villa", "jaissle": "Newcastle", "lampard": "Coventry City", "pochettino": "Man Utd",
           "le bris": "Sunderland", "farke": "Leeds"}
_PC_AR_D = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
_PC_EN_D = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
_PC_RE = re.compile(r"(\S+)\s+(\d{1,2}(?:[.:]\d{2})?)\s?([ap]m)\s*[-–—]\s*([A-Z][A-Za-z'’\.\- ]{1,24}?)(?=\s+[^\w\s]|\s*$|\s+Looks|\s+[A-Z][a-z]+'s\s|\s+\d{1,2}[.:]?\d{0,2}\s?[ap]m|\s{2,}|\s+Likely|\s+PRESS|\s+Updates)")
_pc_last = {"bsky": 0, "ffs": 0}


def _pc_parse(text, base_dt):
    """بيقرا بلوكات "<يوم>'s FPL Press Conferences" ويرجع [(tid, epoch بداية, اسم المدرب, تاريخ)]. توقيت المصدر بريطاني."""
    from zoneinfo import ZoneInfo
    bs = fpl_cache.get("bs")
    if not bs:
        return []
    names = {t["name"]: t["id"] for t in bs["teams"]}
    uk = ZoneInfo("Europe/London")
    base = base_dt.astimezone(uk).date()
    out = []
    for hm in re.finditer(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[’']s\s+(?:FPL\s+)?(?:GW\s?\d+\s+)?press conferences", text, re.I):
        wd = _PC_EN_D.index(hm.group(1).lower())
        day = next((base + timedelta(days=o) for o in (0, -1, 1, -2, 2, 3, 4, 5, 6) if (base + timedelta(days=o)).weekday() == wd), base)
        blk = text[hm.end(): hm.end() + 900]
        nxt = re.search(r"(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)[’']s\s+(?:FPL\s+)?(?:GW\s?\d+\s+)?press conferences", blk, re.I)
        if nxt:
            blk = blk[:nxt.start()]
        for m in _PC_RE.finditer(blk):
            emo, hhmm, ap, mgr = m.group(1), m.group(2), m.group(3), m.group(4).strip()
            try:
                hh, mm = (hhmm.replace(":", ".").split(".") + ["0"])[:2]
                hh, mm = int(hh), int(mm)
            except ValueError:
                continue
            if ap == "pm" and hh < 12:
                hh += 12
            if ap == "am" and hh == 12:
                hh = 0
            team = PC_NAME.get(mgr.lower()) or PC_EMOJI.get(emo)
            if not team or team not in names:
                log("🎙️ جدول المؤتمرات: مدرب/نادي مش معروف (%s %s)" % (emo, mgr))
                continue
            start = datetime(day.year, day.month, day.day, hh, mm, tzinfo=uk)
            out.append((names[team], start.timestamp(), mgr, day.isoformat()))
    return out


def _pc_sources():
    """المصدر 1: بوستات فانتازي فوتبول سكاوت على Bluesky (API عام). المصدر 2: مقال الأخبار اللايف في موقعهم (نفس القايمة بالنص). مصدر بيفشل ما بيوقفش التاني."""
    got = []
    if time.time() - _pc_last["bsky"] > 15 * 60:
        _pc_last["bsky"] = time.time()
        try:
            d = http_get_json("https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?actor=ffscoutfpl.bsky.social&limit=30&filter=posts_no_replies") or {}
            for it in d.get("feed", []):
                r = it["post"]["record"]
                if "press conferences" in r.get("text", "").lower():
                    dt = datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00"))
                    got += [x + ("bluesky", dt.timestamp()) for x in _pc_parse(r["text"], dt)]
        except Exception as e:
            log("🎙️ مواعيد المؤتمرات (Bluesky): %s" % e)
    if time.time() - _pc_last["ffs"] > 45 * 60:
        _pc_last["ffs"] = time.time()
        try:
            items = fetch_feed("https://www.fantasyfootballscout.co.uk/feed/")
            for it in [i for i in items if "team-news" in i["link"] and ("live" in i["title"].lower() or "press" in i["title"].lower())][:2]:
                raw = http_get_text(it["link"]) if "http_get_text" in globals() else None
                if raw is None:
                    req = urllib.request.Request(it["link"], headers=UA)
                    with urllib.request.urlopen(req, timeout=25) as r_:
                        raw = r_.read()
                        if raw[:2] == b"\x1f\x8b":
                            raw = gzip.decompress(raw)
                        raw = raw.decode("utf-8", "replace")
                txt = _clean_html(re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S))
                txt = re.sub(r"\s+", " ", txt)
                base = datetime.fromtimestamp(it.get("pub") or time.time(), timezone.utc)
                got += [x + ("ffs", time.time()) for x in _pc_parse(txt, datetime.now(timezone.utc))]
        except Exception as e:
            log("🎙️ مواعيد المؤتمرات (FFS): %s" % e)
    return got


PC_AR_MGR = {"hurzeler": "هورزلر", "hürzeler": "هورزلر", "maresca": "ماريسكا", "rose": "روز", "jakirovic": "ياكيروفيتش", "arteta": "أرتيتا", "andrews": "أندروز",
             "alonso": "ألونسو", "moyes": "مويس", "iraola": "إيراولا", "emery": "إيمري", "jaissle": "جايسلي", "lampard": "لامبارد", "pochettino": "بوتشيتينو",
             "le bris": "لو بري", "farke": "فاركه", "o'neil": "أونيل", "glasner": "جلاسنر", "frank": "فرانك", "de zerbi": "دي زيربي", "arbeloa": "أربيلوا"}


def card_pc_schedule(bs, rows, day_iso, title="جدول المؤتمرات الصحفية", sub=None, foot="المؤتمر بينزل بعد ما يخلص"):
    """rows = [(tid, epoch|None, مدرب)] . كل نادي في سطر تحت بعض: الشعار + الاسم + المدرب + الساعة بتوقيت القاهرة (أو "تم")."""
    from PIL import ImageDraw
    cz = _ZI("Africa/Cairo")
    n = len(rows)
    rh = 92
    H = 300 + n * rh + 70
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), title, "b", 54, C_GREEN, "mm")
    if sub is None and rows and rows[0][1]:
        d0 = datetime.fromtimestamp(rows[0][1], cz)
        sub = "%s %s/%s · بتوقيت القاهرة" % (_PC_AR_D[d0.weekday()], d0.day, d0.month)
    _t(d, (540, 132), sub or "", "r", 32, C_MUTE, "mm")
    img = _panel(img, (30, 175, 1050, H - 30), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    for i, (tid, ep, mgr) in enumerate(rows):
        cy = 175 + 20 + i * rh + rh // 2 + 14
        if ep:
            dt = datetime.fromtimestamp(ep, cz)
            tx = "%d:%02d %s" % (dt.hour % 12 or 12, dt.minute, "ص" if dt.hour < 12 else "م")
        else:
            tx = "تم"
        t_ = next(x for x in bs["teams"] if x["id"] == tid)
        b = _badge(t_["code"], 60)
        if b:
            _paste(img, b, (985, cy), "mm")
        d = ImageDraw.Draw(img)
        nm = _tn(bs, tid)
        ma = PC_AR_MGR.get((mgr or "").lower(), "")
        _t(d, (940, cy - (13 if ma else 0)), nm, "b", _fit(nm, "b", 40, 480, 24), C_WHITE, "rm")
        if ma:
            _t(d, (940, cy + 24), ma, "r", 26, C_MUTE, "rm")
        _t(d, (90, cy), tx, "b", 42, C_GOLD if ep else C_GREEN, "lm")
        if i < n - 1:
            d.line((70, cy + rh // 2, 1010, cy + rh // 2), fill=(255, 255, 255, 40), width=2)
    _t(d, (540, H - 55), foot, "r", 26, C_MUTE, "mm")
    return _png(img)


PC_TEAM_EMOJI = {}
for _e, _n in PC_EMOJI.items():
    PC_TEAM_EMOJI.setdefault(_n, _e)


def pc_schedule_text(bs, rows):
    """نص زي بوست Fantasy Kings: سطر الصفارة، وبعدين سطر لكل مؤتمر: ايموجي النادي + الساعة (القاهرة) + اسم المدرب بالعربي، مرتب بالوقت."""
    cz = _ZI("Africa/Cairo")
    d0 = datetime.fromtimestamp(rows[0][1], cz)
    today = datetime.now(cz).date()
    when = "اليوم" if d0.date() == today else ("بكرة" if (d0.date() - today).days == 1 else "يوم " + _PC_AR_D[d0.weekday()])
    names = {t["id"]: t["name"] for t in bs["teams"]}
    out = ["🚨🚨 أوقات المؤتمرات الصحفية %s :" % when, ""]
    for tid, ep, mgr in rows:
        dt = datetime.fromtimestamp(ep, cz)
        tx = "%d:%02d %s" % (dt.hour % 12 or 12, dt.minute, "ص" if dt.hour < 12 else "م")
        ma = PC_AR_MGR.get((mgr or "").lower()) or (mgr if mgr else _tn(bs, tid))
        out.append("%s %s - %s" % (PC_TEAM_EMOJI.get(names.get(tid), "🎙️"), tx, ma))
    return "\n".join(out)


_pc_cur = {"tid": None}


def _pc_mark_posted(tid):
    bs = fpl_cache.get("bs")
    if not bs or tid is None:
        return
    gw = _gw_for_team(tid)
    pp = state.setdefault("pc_posted", {})
    lst = pp.setdefault(str(gw), [])
    if tid not in lst:
        lst.append(tid)
        save_state()


def poll_pc_close(bs):
    """كارت "انتهاء مؤتمرات الجولة N": مرة واحدة، بعد ما كل نادي بياخد ماتش في الجولة ده يكون إما نزل مؤتمره أو ماتشه بدأ، وآخر مؤتمر مجدول خلص ونزل."""
    pp = state.get("pc_posted") or {}
    done = state.setdefault("pc_close", {})
    pt = state.get("pc_times") or {}
    fx = None
    for g, tids in list(pp.items()):
        g = int(g)
        if g < MIN_GW or str(g) in done or len(tids) < 5 or _mute["on"]:
            continue
        if any(_pc_wait(t) or _pc_active(t) and t not in tids for t in map(int, pt)):
            continue
        fx = fx or (http_get_json(FPL + "fixtures/") or [])
        nowu = datetime.now(timezone.utc)
        first = {}
        for f in fx:
            if f.get("event") == g and f.get("kickoff_time"):
                for t in (f["team_h"], f["team_a"]):
                    first[t] = min(first.get(t, "9"), f["kickoff_time"])
        pend = [t for t, k in first.items() if t not in tids and datetime.fromisoformat(k.replace("Z", "+00:00")) > nowu]
        if pend:
            continue
        done[str(g)] = time.time()
        save_state()
        rows = [(t, None, (pt.get(str(t)) or {}).get("m")) for t in tids]
        rows.sort(key=lambda r: _tn(bs, r[0]))
        try:
            send("🏁 انتهاء مؤتمرات الجولة %d" % g)
            log("🏁 انتهاء مؤتمرات الجولة %d" % g)
        except Exception as e:
            log("كارت انتهاء المؤتمرات: %s" % e)


def poll_pc_times():
    """بيحدّث مواعيد المؤتمرات (state["pc_times"]) من المصدرين، وينزل كارت الجدول مرة لكل يوم."""
    bs = fpl_cache.get("bs")
    if not bs:
        return
    pt = state.setdefault("pc_times", {})
    for k_ in [k_ for k_, v in pt.items() if time.time() - v["t"] > 3 * 86400]:
        del pt[k_]
    got = _pc_sources()
    byday = {}
    for tid, st_, mgr, day, src, _ts in got:
        old = pt.get(str(tid))
        if not old or old.get("day") != day or old["t"] != st_:
            if old and old.get("day") == day and old.get("src") == "bluesky" and src != "bluesky":
                continue                       # المصدر الأول له الأولوية لنفس اليوم
            pt[str(tid)] = {"t": st_, "m": mgr, "day": day, "src": src}
        byday.setdefault(day, {})[tid] = st_
    done = state.setdefault("pc_card", {})
    for k_ in [k_ for k_ in done if time.time() - done[k_] > 5 * 86400]:
        del done[k_]
    for day, m in sorted(byday.items()):
        rows = sorted(m.items(), key=lambda kv: kv[1])
        mg = {k: (pt.get(str(k)) or {}).get("m") for k in m}
        if len(rows) < 3 or day in done:
            continue
        if time.time() > rows[0][1] + 45 * 60:        # القايمة قديمة (أول مؤتمر عدّى من 45 دقيقة): ما ننزلهاش بعد ريستارت
            done[day] = time.time()
            continue
        if _mute["on"] or PC_SCHED_FROM_CHANNEL:
            continue
        done[day] = time.time()
        save_state()
        try:
            send(pc_schedule_text(bs, [(t_, e_, mg.get(t_)) for t_, e_ in rows]))      # استثناء من "صور بس": الجدول نص زي قناة Fantasy Kings
            log("🎙️ نزل جدول المؤتمرات (%s): %d نادي" % (day, len(rows)))
        except Exception as e:
            log("كارت جدول المؤتمرات: %s" % e)
    save_state()


def _pc_wait(tid):
    """True لو لسه مؤتمر النادي ده ما خلصش (ميعاده معروف وفاضل على نهايته)."""
    v = (state.get("pc_times") or {}).get(str(tid))
    return bool(v and time.time() < v["t"] + PC_WAIT_MIN * 60 and time.time() > v["t"] - 36 * 3600)


def _pc_active(tid):
    v = (state.get("pc_times") or {}).get(str(tid))
    return bool(v and v["t"] + PC_WAIT_MIN * 60 <= time.time() <= v["t"] + 5 * 3600)


_PC_PAST = ("told reporters", "told the media", "told journalists", "told a news", "told a press", "told bbc", "told sky", "speaking at", "speaking after", "speaking ahead", "speaking to the media", "said at a press", "said in his press", "said in a press", "in his press conference", "in his pre-match", "at his press conference", "post-match press conference")
_PC_FUTURE = ("live", "what time", "when is", "how to watch", "coming up", "set to meet", "to face the media", "will speak", "to speak")


_PC_PREVIEW = ("predict", "preview", "line-up", "lineup", "line up", "could ", "expected", "talking point", "what we learned", "what to expect",
               "team news:", "fantasy", "fpl", "tips", "odds", "potential", "possible", "likely")


_PC_SAID = ("said", "says", "told", "confirmed", "revealed", "admitted", "insisted", "explained", "added", "stated", "announced", "responded", "speaking")
_PC_HELD = _PC_PAST + ("key lines from", "has been speaking", "was speaking", "speaking to", "news conference", "press conference:", "press conference -", "press conference |")


def _pc_next_opp_words(tid):
    """كلمات اسم الخصم في الماتش الجاي للنادي (أقرب ماتش لسه ما بدأش). None لو مش معروف."""
    try:
        bs = fpl_cache.get("bs")
        names = {t["id"]: t["name"] for t in bs["teams"]}
        best = None
        for f in _fx_all():
            if f.get("finished") or f.get("finished_provisional") or not f.get("kickoff_time"):
                continue
            if tid not in (f["team_h"], f["team_a"]):
                continue
            if best is None or f["kickoff_time"] < best["kickoff_time"]:
                best = f
        if not best:
            return None
        opp = best["team_a"] if best["team_h"] == tid else best["team_h"]
        return [w.lower() for w in CLUB_ALIASES.get(names[opp], ("", [names[opp].lower()]))[1]]
    except Exception:
        return None


def _pc_pub_ok(tid, pub):
    """المقال لازم يكون اتنشر بعد بداية المؤتمر (لو الميعاد معروف: بعد البداية بـ10 دقايق على الأقل، وفي حدود 10 ساعات)؛ لو الميعاد مجهول: لازم يكون من آخر ساعتين. تاريخ مجهول = مرفوض."""
    if not pub:
        return False
    v = (state.get("pc_times") or {}).get(str(tid))
    now = time.time()
    if v:
        return v["t"] + 10 * 60 <= pub <= now + 300 and now - pub < 10 * 3600
    return False                        # ميعاد المؤتمر مجهول = مفيش كارت (قاعدة كريم: لو في شك، مفيش كارت)


_PCF = [False]      # True أثناء تعويض مصادر راجعتها بنفسي: عنوان 'Team news:' مش بيرفض (باقي الشروط كلها شغالة)


def _pc_article_ok(tid, title_l, sents):
    """المؤتمر لازم يكون حصل فعلًا ويكون عن الماتش الجاي: (1) ميعاده لو معروف عدّى + PC_WAIT_MIN (2) مش عنوان برفيو/توقعات/لايف (3) المقال نقل كلام المدرب (said/confirmed/اقتباس أو key lines) (4) المقال بيذكر الخصم في الماتش الجاي (بيمنع مقالات مؤتمر الجولة اللي فاتت)."""
    allt = title_l + " " + " ".join(s_.lower() for s_ in sents)
    v = (state.get("pc_times") or {}).get(str(tid))
    if not v:
        return False                    # ميعاد المؤتمر مجهول: مفيش كارت
    if v and time.time() < v["t"] + PC_WAIT_MIN * 60:
        return False                    # ميعاد المؤتمر لسه ما جاش أو ما خلصش
    _mg = _norm(str(v.get("m") or "")).lower().split()
    if not _mg:
        return False                    # مدرب النادي مجهول: مفيش كارت
    _sn = _mg[-1]
    if not re.search(r"press conference|news conference|pre-match conference|media conference|media briefing|pre-match press|told reporters|told the media|told journalists|speaking (to|at|ahead)|key lines from", allt):
        return False                    # لازم صياغة مؤتمر صريحة
    _qq = ('"', "\u201c", "\u201d")
    _okq = False
    for _i, _s in enumerate(sents):
        _l = _norm(_s).lower()
        if any(q_ in _s for q_ in _qq) and (_sn in _l or (_i > 0 and _sn in _norm(sents[_i - 1]).lower() and re.search(r"\b(said|says|told|confirmed|revealed|admitted|insisted|explained|added)\b", _norm(sents[_i - 1]).lower()))):
            _okq = True
            break
    if not _okq:
        return False                    # لازم اقتباس مباشر منسوب للمدرب نفسه
    if not _PCF[0] and (any(f_ in title_l for f_ in _PC_FUTURE) or any(p_ in title_l for p_ in _PC_PREVIEW)):
        return False
    if any(w_ in allt for w_ in ("will speak", "to speak to", "will face the media", "will address the media", "is scheduled", "scheduled for")) and not any(m_ in allt for m_ in ("key lines from", "told reporters", "has been speaking")):
        return False
    if re.search(r"injur(y|ies) (list|update|news|round|latest|table)|return dates|suspension list|latest (team|injury) news|every word|ratings|how to watch", title_l):
        return False                    # تجميعة إصابات/ملخص مش مؤتمر
    if any(w_ in title_l for w_ in ("red card", "panel", "appeal", "after the game", "after the match", "loan", "terminate", "verdict", "charged", "fined", "post-match", "player ratings", "report")):
        return False                    # مش مؤتمر ما قبل الماتش
    strict = tuple(m_ for m_ in _PC_PAST if "post-match" not in m_ and "news conference on" not in m_ and "press conference on" not in m_) + ("key lines from", "has been speaking", "was speaking", "speaking to bbc", "speaking to the media", "speaking ahead")
    if re.search(r"after the (game|match)|full-time|full time|final whistle|post-match|post match", " ".join(s_.lower() for s_ in sents[:4]) + " " + title_l):
        return False                    # كلام بعد الماتش مش مؤتمر
    held = any(m_ in allt for m_ in strict) or bool(re.search(r"press conference: .{3,60} (vs|v) ", title_l)) \
        or bool(re.search(r"(has |had )?(confirmed|said|says|told|revealed|admitted|insisted|explained)\b", " ".join(s_.lower() for s_ in sents[:6])))
    if not held:
        return False
    if not any(q_ in allt for q_ in ('"', "\u201c", "\u201d")):
        return False                    # لازم اقتباس مباشر من كلام المدرب
    mgr = ((state.get("pc_times") or {}).get(str(tid)) or {}).get("m")
    if mgr:
        if _norm(str(mgr)).lower().split()[-1] not in _norm(allt).lower():
            return False                # المقال مش بيذكر مدرب النادي
    opp = _pc_next_opp_words(tid)
    if opp and not any(re.search(r"\b" + re.escape(w_) + r"\b", allt) for w_ in opp) and not re.search(r"\b(derby|this weekend|saturday|sunday|friday|monday|tuesday|midweek)\b", allt):
        return False                    # مقال مؤتمر قديم (ماتش تاني)
    return True


# ----------------------- تعويض مؤتمرات 3 ديسمبر (مرة واحدة): مصادر راجعتها بنفسي، البوابة الصارمة شغالة عليها -----------------------
PC_BACKFILL = {
    # club: (manager, source URL, [(status, FPL web_name, short Arabic reason)])
    "Hull City": ("Sergej Jakirovic", "https://www.bbc.com/sport/football/articles/cj3vge9gw9zqo", [("out", "McBurnie", "إيقاف")]),
    "Coventry City": ("Frank Lampard", "https://www.bbc.com/sport/football/articles/cr868vpnyz17o", [("doubt", "Yirenkyi", ""), ("out", "Wright", "")]),
    "Sunderland": ("Regis Le Bris", "https://www.bbc.com/sport/football/articles/c6zxv1negxzwo", [("doubt", "Mukiele", ""), ("doubt", "Brobbey", ""), ("doubt", "Diarra", "")]),
    "Bournemouth": ("Marco Rose", "https://www.bbc.com/sport/football/articles/c35y12vrz2w7o", [("doubt", "Scott", ""), ("back", "Kluivert", "")]),
    "Crystal Palace": ("Thomas Frank", "https://www.cpfc.co.uk/news/first-team/team-news-frank-updates-ahead-of-villa-park-trip/", [("doubt", "Mitchell", ""), ("back", "Wharton", ""), ("doubt", "Tomiyasu", "")]),
    "Leeds": ("Daniel Farke", "https://www.yorkshireeveningpost.co.uk/sport/football/leeds-united/leeds-united-gabi-gudmundsson-jayden-bogle-ipswich-town-daniel-farke-9386317", [("out", "James", "عضلة خلفية"), ("doubt", "Gudmundsson", ""), ("back", "Bogle", "")]),
}


def poll_pc_backfill():
    if state.get("pc_bf_v") == 1 or not bound_chat() or _mute["on"]:
        return
    bs = fpl_cache.get("bs") or fpl_bootstrap()
    if not bs:
        return
    done = state.setdefault("pc_bf_done", {})
    tries = state.setdefault("pc_bf_tries", {})
    byname = {}
    for t_ in bs["teams"]:
        byname[t_["name"]] = t_["id"]
    byname["Leeds"] = byname.get("Leeds", byname.get("Leeds United"))
    pt = state.setdefault("pc_times", {})
    for club, (mgr, url_, rows_) in PC_BACKFILL.items():
        tid = byname.get(club)
        if not tid or done.get(club) or tries.get(club, 0) >= 4:
            continue
        if str(tid) in (state.get("presser_club") or {}):
            done[club] = 1                      # كارت النادي نزل قبل كده
            continue
        now = time.time()
        old = pt.get(str(tid))
        pt[str(tid)] = {"t": now - 4 * 3600, "m": mgr, "day": cairo_day(), "src": "backfill"}
        _pn_cache.pop(tid, None)
        tries[club] = tries.get(club, 0) + 1
        ok = False
        try:
            with _presser_lock:
                ok = publish_presser({"link": url_, "title": "", "source": "backfill", "club_tid": tid, "presser": True,
                                      "presser_only": True, "pub": now - 2 * 3600, "forced": [url_], "rows_fixed": rows_})
        except Exception as e:
            log("تعويض مؤتمر %s: %s" % (club, e))
        finally:
            if old:
                pt[str(tid)] = old
            else:
                pt.pop(str(tid), None)
        log("🎙️ تعويض مؤتمر %s: %s" % (club, "نزل" if ok else "مفيش محتوى مؤكد"))
        if ok:
            done[club] = now
        save_state()
        time.sleep(1.5)
    if all(done.get(c) or tries.get(c, 0) >= 4 or not byname.get(c) for c in PC_BACKFILL):
        state["pc_bf_v"] = 1
        save_state()


# ----------------------- صعوبة الماتشات: أسهل وأصعب جدول لـ5 جولات جاية (FPL الرسمي)، مرة لكل جولة بعد ما اللي قبلها تخلص -----------------------
FDR_SPAN = 5


def poll_fdr():
    bs = fpl_cache.get("bs")
    if not bs or not bound_chat():
        return
    ev = next((e for e in bs["events"] if not e.get("finished")), None)
    if not ev:
        return
    if state.get("fdr_gw") is None:
        state["fdr_gw"] = ev["id"]              # أول تشغيل: تسجيل بس، مفيش نشر
        save_state()
        return
    if state["fdr_gw"] == ev["id"] or _mute["on"]:
        return
    prev = next((e for e in bs["events"] if e["id"] == ev["id"] - 1), None)
    if prev is not None and not prev.get("finished"):
        return                                  # الجولة اللي قبلها لسه ما خلصتش
    fx = _fx_all()
    last = min(ev["id"] + FDR_SPAN - 1, 38)
    sc = {}
    for f in fx:
        if f.get("event") and ev["id"] <= f["event"] <= last:
            sc.setdefault(f["team_h"], []).append(f["team_h_difficulty"])
            sc.setdefault(f["team_a"], []).append(f["team_a_difficulty"])
    rows = [(sum(v) / len(v), len(v), t) for t, v in sc.items() if v]
    if len(rows) < 10:
        return
    rows.sort(key=lambda r: (r[0], -r[1]))
    def line(i, r):
        return "%d. %s (%.1f)" % (i, _tn(bs, r[2]), r[0])
    easy = [line(i + 1, r) for i, r in enumerate(rows[:5])]
    hard = [line(i + 1, r) for i, r in enumerate(reversed(rows[-5:]))]
    txt = "📅 صعوبة الماتشات: الجولات %d إلى %d\n\n🟢 الأسهل:\n%s\n\n🔴 الأصعب:\n%s\n\n(متوسط صعوبة FPL الرسمية من 1 سهل لـ5 صعب)" % (ev["id"], last, "\n".join(easy), "\n".join(hard))
    if send(txt):
        state["fdr_gw"] = ev["id"]
        save_state()


SWEEP_EVERY_MIN = 3
SWEEP_AHEAD_H = 72
SWEEP_RETRY_MIN = 20      # نادي ملقيناش له محتوى لسه
SWEEP_DONE_MIN = 60       # نادي نزل له كارت: نشيك تاني بعد ساعة لو في جديد
_presser_lock = threading.Lock()


# ----------------------- لحظات تاريخية (رقم قياسي / إنجاز) -----------------------
HIST_EVERY_MIN = 8
HIST_MAX_AGE_H = 20
_HIST_KEY = re.compile(r"\b(record|records|historic|history|milestone|all-time|all time|become the first|becomes the first|became the first|youngest ever|oldest ever|fastest ever|most .{0,25} ever|joins .{0,30} club|breaks|broke|equals|equalled|surpass\w*|overtakes|overtook)\b", re.I)
_HIST_FUT = re.compile(r"\b(could|can|set to|chase|chasing|bid|eyes|eye|target|aim|aims|ahead of|will|would|needs?|poised|on course|on track|one away|just|close to|closing in|within|hopes?|hoping|may|might|prediction|predict\w*|preview|expected|if)\b", re.I)
_HIST_DONE = re.compile(r"\b(became|become|becomes|broke|breaks|moved|moves|scored|scores|equalled|equals|overtook|overtakes|reached|reaches|surpassed|passed|set a|sets a|has now|have now|now has|now have|is now|are now|made history|hit)\b", re.I)
_hist_state = {"boot": False, "last": 0}


def _hist_numbers(t):
    return set(re.findall(r"\d+", t))


def _hist_claim(sents, surnames):
    """جملة المقال اللي فيها الإنجاز: كلمة رقم قياسي + رقم محدد + اسم اللاعيب + صيغة ماضي/حاضر منجز، من غير 'ممكن/هيكسر'."""
    for sn in sents:
        if len(sn) > 330 or len(sn) < 30:
            continue
        low = sn.lower()
        if not _HIST_KEY.search(low) or not re.search(r"\d", sn):
            continue
        if _HIST_FUT.search(low) or not _HIST_DONE.search(low):
            continue
        if not any(nm in _norm(sn).lower() for nm in surnames):
            continue
        return sn
    return None


def poll_historic():
    """بيدور في فيدات الدوري على خبر إنجاز/رقم قياسي حصل فعلًا (المقال لازم يذكر الرقم)، وبينزله مرة واحدة: 🚨 تاريخي! + صورة اللاعيب."""
    if time.time() - _hist_state["last"] < HIST_EVERY_MIN * 60:
        return
    _hist_state["last"] = time.time()
    bs = fpl_cache.get("bs")
    if not bs or not bound_chat():
        return
    seen = state.setdefault("hist_seen", {})
    for k_ in [k_ for k_, ts_ in seen.items() if time.time() - ts_ > 14 * 86400]:
        del seen[k_]
    first = not _hist_state["boot"]
    _hist_state["boot"] = True               # أول دورة بعد التشغيل: تسجيل صامت، مفيش نشر من الموجود
    posted = 0
    for src, it in _league_pool():
        title, link = it.get("title", ""), it.get("link", "")
        if not title or not link:
            continue
        pub = it.get("pub")
        if not pub or time.time() - pub > HIST_MAX_AGE_H * 3600:
            continue                          # مفيش خبر قديم
        tl = title.lower()
        if not _HIST_KEY.search(tl) or _HIST_FUT.search(tl) or "/video" in link or "/live" in link:
            continue
        lk = link.split("?")[0]
        if lk in seen:
            continue
        if first:
            seen[lk] = time.time()
            continue
        pls = _players_in_text(title, 2)
        if not pls:
            continue
        try:
            if not _news_gw_ok(title, bs):
                continue                      # نفس بوابة الجولة: مفيش كلام عن الجاية قبل ما الحالية تخلص
        except Exception:
            pass
        try:
            atitle, sents = _read_sentences(lk)
        except Exception as e:
            log("لحظة تاريخية (قراءة): %s" % str(e)[:60])
            continue
        surn = [_norm(n_).lower().split()[-1] for n_, _c in pls if n_]
        claim = _hist_claim([atitle or ""] + list(sents), surn)
        if not claim:
            seen[lk] = time.time()            # مفيش رقم/إنجاز مؤكد في المقال: نسيبه
            continue
        nums = _hist_numbers(claim)
        big = sorted(x_ for x_ in nums if len(x_) >= 2 and x_ not in ("00", "20", "26", "27")) or sorted(nums)
        keys = ["%s|%s" % (pls[0][1], x_) for x_ in big]
        keys.append("p|%s" % pls[0][1])
        if any(k_ in seen for k_ in keys[:-1]) or time.time() - seen.get(keys[-1], 0) < 12 * 3600:
            seen[lk] = time.time()          # نفس اللاعيب ونفس الرقم اتنشر قبل كده (مقال تاني عن نفس الحدث)
            continue
        ar = translate_ar(claim)
        if not ar or not nums <= set(re.findall(r"\d+", ar.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))):
            log("لحظة تاريخية: الترجمة ناقصة أو الأرقام مش مطابقة، مش هنزلها (%s)" % title[:60])
            continue
        text = "🚨 تاريخي!\n\n" + ar.strip()
        res = send_photo(pls[0][1], text) if pls[0][1] else None
        if not (res and res.get("ok")):
            res = send(text)
        if not res:
            continue
        seen[lk] = time.time()
        for k_ in keys:
            seen[k_] = time.time()
        save_state()
        log("🚨 لحظة تاريخية: %s" % title[:80])
        posted += 1
        if posted >= 2:
            break
    if first:
        save_state()


def poll_presser_sweep():
    """لوب مستقل للمؤتمرات (مش معتمد على عنوان الخبر ولا على الترجمة ولا على لوبات الأخبار/الإحصائيات).
    لكل نادي عنده ماتش خلال 72 ساعة: يدور ويقرا المقالات وينزل كارت ❌⚠️✅ لو لقى كلام حقيقي. مفيش سقف للأندية في الدورة."""
    now = time.time()
    if now - state.get("ps_last", 0) < SWEEP_EVERY_MIN * 60:
        return
    state["ps_last"] = now
    bs = fpl_cache.get("bs") or fpl_bootstrap()
    if not bs:
        log("🎙️ فحص المؤتمرات: مفيش بيانات FPL")
        return
    try:
        poll_pc_times()
    except Exception as e:
        log("جدول المؤتمرات: %s" % e)
    try:
        poll_pc_close(bs)
    except Exception as e:
        log("انتهاء المؤتمرات: %s" % e)
    ev = next((e for e in bs["events"] if not e.get("finished")), None)
    if not ev:
        return
    fx = list(http_get_json(FPL + "fixtures/?event=%d" % ev["id"]) or [])
    ev_nx = next((e for e in bs["events"] if e["id"] > ev["id"] and not e.get("finished")), None)
    if ev_nx:
        fx += list(http_get_json(FPL + "fixtures/?event=%d" % ev_nx["id"]) or [])   # المؤتمرات تنزل عادي حتى للجولة الجاية
    due = {}
    for f in fx:
        try:
            ko = time.mktime(time.strptime(f["kickoff_time"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
        except Exception:
            continue
        if f.get("finished") or f.get("finished_provisional") or ko - now > SWEEP_AHEAD_H * 3600 or ko < now - 3600:
            continue
        for t in (f["team_h"], f["team_a"]):
            due[t] = min(due.get(t, 1e18), ko)
    tries = state.setdefault("ps_try", {})
    names = {x["id"]: x["name"] for x in bs["teams"]}
    todo = [t for t in sorted(due, key=lambda t: due[t]) if CLUB_ALIASES.get(names.get(t, ""))
            and now - tries.get(str(t), {}).get("t", 0) > tries.get(str(t), {}).get("wait", 0) * 60]
    posted = skipped = nothing = 0
    for t in todo:
        _beat()
        try:
            with _presser_lock:
                ok = publish_presser({"link": "", "title": "", "source": "", "club_tid": t, "presser": True, "presser_only": True})
        except Exception as e:
            log("🎙️ فحص مؤتمر %s: %s" % (names.get(t), e))
            ok = False
        cooling = time.time() < max(_gn_cool[0], _feed_host_cool.get("news.google.com", 0))
        tries[str(t)] = {"t": time.time(), "wait": SWEEP_DONE_MIN if ok else (4 if cooling else (SWEEP_EVERY_MIN if _pc_active(t) else SWEEP_RETRY_MIN))}
        if ok:
            posted += 1
        else:
            nothing += 1
        time.sleep(1.5)
        save_state()
    log("🎙️ صحة المؤتمرات: أندية عندها ماتش=%d، اتفحص=%d، نزل/اتخطّى=%d، لسه مفيش محتوى=%d" % (len(due), len(todo), posted, nothing))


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
        if not (0 < left <= 24 * 3600) or state.get("cap_posted_gw") == gw or cur_gw_open(bs):
            return
        cands = _cap_candidates(bs, gw)
        if len(cands) < 2:
            return
        opts = [c["label"] for c in cands] + ["حد تاني"]
        res = tg_call("sendPoll", {"chat_id": bound_chat(), "question": "©️ مين الكابتن في الجولة %d؟" % gw,
                                   "options": opts, "is_anonymous": bool(is_channel()), "allows_multiple_answers": False})
        state["cap_posted_gw"] = gw
        if res and res.get("ok"):
            p = res["result"]
            state["cap_poll"] = {"gw": gw, "msg_id": p["message_id"], "poll_id": p["poll"]["id"],
                                 "cands": cands, "votes": {}, "chan": bool(is_channel())}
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
    sp = None
    try:
        sp = tg_call("stopPoll", {"chat_id": bound_chat(), "message_id": cp["msg_id"]})
    except Exception:
        pass
    cp["posted_result"] = True
    if cp.get("chan"):
        # قناة: مفيش أسماء مصوّتين، بناخد العدد من نتيجة stopPoll
        try:
            ops = sp["result"]["options"]
            for i, o in enumerate(ops[:len(cp["cands"]) + 1]):
                for j in range(int(o.get("voter_count", 0) or 0)):
                    cp["votes"]["c%d_%d" % (i, j)] = {"opt": i, "name": "عضو"}
        except Exception:
            pass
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
                                                            (" (" + "، ".join(names) + ")") if names and not cp.get("chan") else ""))
        if names and (best is None or p > best[0]):
            best = (p, i, names)
    if tally.get(len(cands)):
        lines.append("• حد تاني: %d صوت" % len(tally[len(cands)]) + ("" if cp.get("chan") else " (%s)" % "، ".join(tally[len(cands)])))
    if best:
        lines.append("🏅 أحسن اختيار كابتن %s: %s%s بـ %d نقطة" % (
            "في القناة" if cp.get("chan") else "في الجروب", cands[best[1]]["label"].split(" ضد ")[0],
            "" if cp.get("chan") else " (%s)" % "، ".join(best[2]), best[0] * 2))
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
        send_feed_item()        # الغياب والتشكيلة والإصابات بتنزل حتى أثناء الماتشات؛ باقي الأخبار محجوزة جوه _send_feed_one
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
                _k = "%s:%d:%s" % (tid, i, cur[i])
                _ss = state.setdefault("sp_sent", {})
                for _o in [_o for _o, _t0 in _ss.items() if time.time() - _t0 > 3 * 86400]:
                    del _ss[_o]
                if _k in _ss:
                    continue                     # نفس التغيير اتنزل قبل كده (ما يتكررش لو الترتيب رجع يتقلب)
                _ss[_k] = time.time()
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
        poll_v50_extras(bs, None if cur_gw_open(bs) else nxt)
        if FPL_PRICES:                    # طلب كريم: الأسعار (فعلية وتوقع) بتنزل فورًا في أي وقت، حتى وقت لايف وبعد الريستارت (من غير كتم)
            price_tick(bs)
        try:
            _sp_fresh = not state.get("sp_seeded")      # حالة جديدة (ريستارت/مسح): الكروت الدورية بتتسجّل بصمت مش بتنزل تاني
            spm = None if (_quiet_hours() or news_held()) else setpiece_changes(bs)
            if spm:
                send(spm)
        except Exception as e:
            log("الضربات الثابتة: %s" % e)
        # 1) ملخص بعد الجولة: مرة واحدة لكل جولة، بعد ما النقط تتأكد
        fin = [e for e in bs["events"] if e.get("finished") and e.get("data_checked")]
        if fin and not _quiet_hours() and not news_held():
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
        # 2) إصابات وفورمة للجولة الجاية (بس بعد ما الجولة الحالية تخلص)
        if nxt and not cur_gw_open(bs):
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
                if dl and state.get("sp_gw") != gw and _sp_fresh:
                    state["sp_gw"] = gw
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
    now = time.time()
    # ماتش "شغال" من أكتر من 4 ساعات = بيانات قديمة (البوت كان نايم): ما نعتبرهوش لايف عشان الأخبار متتكتمش للأبد
    return sum(1 for v in state.get("matches", {}).values()
               if not v.get("done") and v.get("phase") in ("in1", "in2", "ht")
               and now - (v.get("kick") or now) < 4 * 3600)


def news_held():
    """طلب كريم: ممنوع أي خبر (أخبار/تسريبات/انتقالات/إصابات) وأي ماتش شغال؛ المحجوز بينزل لوحده بعد ما الماتشات تخلص. المؤتمرات الصحفية مستثناة (بتنزل فورًا زي ما هي)."""
    return live_count() > 0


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

def _self_ping_loop():
    """Render المجاني بيطفي الخدمة بعد ~15 دقيقة من غير ترافيك: بينج ذاتي كل 10 دقايق يخليها صاحية حتى لو مفيش مراقب خارجي."""
    url = os.environ.get("RENDER_EXTERNAL_URL") or ""
    if not url:
        return
    while True:
        try:
            req = urllib.request.Request(url.rstrip("/") + "/", headers={"User-Agent": "koora-keepalive"})
            urllib.request.urlopen(req, timeout=15).read()
        except Exception as e:
            log("بينج ذاتي: %s" % e)
        time.sleep(600)


def start_web():
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer as HTTPServer

    class H(BaseHTTPRequestHandler):
        timeout = 10

        def _ok(self, body=True):
            data = b"koora bot ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if body:
                self.wfile.write(data)

        def do_GET(self):
            if self.path.split("?")[0].rstrip("/") in ("/build", "/version"):
                data = ("build=%s\n" % BUILD_SIG).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self._ok()

        def do_HEAD(self):
            self._ok(False)

        def log_message(self, *a):
            pass
    port = int(os.environ.get("PORT") or 10000)
    srv = HTTPServer(("0.0.0.0", port), H)
    srv.daemon_threads = True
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
    if not silent and not leak_window_open(bs):
        return 0                     # خارج شباك التسريبات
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
        strong = [n_ for n_ in srcs if not _src_weak(n_)]
        fpl_flag = el.get("status") in ("i", "d", "s", "u", "n") or (el.get("news") or "").strip() or (el.get("chance_of_playing_next_round") not in (None, 100))
        # لازم: FPL الرسمي نفسه معلّم اللاعيب، أو 3 مصادر قوية على الأقل (من غير Bing/جوجل/مواقع ضعيفة)
        # قرار كريم: أي تسريب من أي مصدر (من غير شرط FPL ولا مصدر قوي)
        posted[key] = now
        if silent:
            continue
        sg_ = state.setdefault("av_sig", {})
        if "%s:out" % el["id"] in sg_ or "%s:doubt" % el["id"] in sg_:
            continue                       # نفس الخبر نزل قبل كده (بوت أو قناة): مفيش تكرار
        sg_["%s:doubt" % el["id"]] = now
        t_ = avail_text(bs, [(el, "doubt")])
        if not t_:
            continue
        send(t_)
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
    if not leak_window_open(bs):
        out = []                     # خارج الشباك: بيتسجل بس، مش بيتنشر ولا بيتأجل
    for own, el in out[:6]:
        ch = el.get("chance_of_playing_next_round")
        st_ = "out" if (el.get("status") in ("i", "s", "u", "n") or ch == 0) else "doubt" if (el.get("status") == "d" or (ch is not None and ch < 100)) else "ok"
        t_ = avail_text(bs, [(el, st_)])
        if not t_:
            continue
        send(t_ + ((" (%d%%)" % ch) if ch is not None and st_ == "doubt" else ""))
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


def post_today_matches(bs):
    """بوست الصبح "مباريات اليوم" مرة في اليوم، في أيام فيها ماتشات بس. بعد 9 الصبح بتوقيت القاهرة. الحالة في الجيست."""
    now = datetime.now(CAIRO)
    if now.hour < 9:
        return
    day = cairo_day(now)
    if state.get("md_day") == day:
        return
    rows = []
    for f in _fx_all():
        ko = f.get("kickoff_time")
        if not ko or f.get("event") is None or f.get("finished"):
            continue
        try:
            dt = datetime.fromisoformat(ko.replace("Z", "+00:00")).astimezone(CAIRO)
        except Exception:
            continue
        if cairo_day(dt) == day:
            rows.append((dt, f))
    if not rows:
        return
    rows.sort(key=lambda r: r[0])
    if rows[-1][0] < now - timedelta(hours=3):
        return                              # كل ماتشات النهارده خلصت: مفيش داعي
    gws = sorted({f["event"] for _d, f in rows})
    head = "📅 مباريات اليوم · " + " و".join("الجولة %d" % g for g in gws)
    lines = [head, ""]
    for dt, f in rows:
        lines.append("⏰ %s  %s × %s" % (dt.strftime("%H:%M"), _tn(bs, f["team_h"]), _tn(bs, f["team_a"])))
    lines.append("")
    lines.append("(المواعيد بتوقيت القاهرة)")
    state["md_day"] = day
    try:
        save_state()
        remote_backup(force=True)
    except Exception as e:
        log("حفظ مباريات اليوم: %s" % e)
    send("\n".join(lines))


def poll_v50_extras(bs, nxt):
    try:
        post_today_matches(bs)
    except Exception as e:
        log("مباريات اليوم: %s" % e)
    try:
        fpl_injury_alert(bs)        # v56: فورًا في أي وقت، حتى أثناء الماتشات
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


# ----------------------- كروت الفانتازي المجدولة (v52): كلها من FPL API بس، من غير أي رقم متألف -----------------------
def _prev_gw(bs):
    fin = [e for e in bs["events"] if e.get("finished")]
    return fin[-1]["id"] if fin else None


def _live_all(gw):
    d = http_get_json(FPL + "event/%d/live/" % gw) or {}
    return {r["id"]: (r.get("stats") or {}) for r in d.get("elements", [])}


def _mil(e):
    return "%.1f مليون" % (e["now_cost"] / 10.0)


def card_price_changes(bs, gw):
    ch = [e for e in bs["elements"] if e.get("cost_change_event")]
    up = sorted([e for e in ch if e["cost_change_event"] > 0], key=lambda e: -float(e["selected_by_percent"]))[:5]
    dn = sorted([e for e in ch if e["cost_change_event"] < 0], key=lambda e: -float(e["selected_by_percent"]))[:5]
    els = up + dn
    if not els:
        return None
    return card_list(bs, gw, "تغيّر الأسعار", els, lambda e: (("%+.1f" % (e["cost_change_event"] / 10.0)), "%s · تملّك %s%%" % (_mil(e), e["selected_by_percent"])), C_GOLD)


def best_xi_points(bs, pts):
    forms = [(d, m, f) for d in range(3, 6) for m in range(2, 6) for f in range(1, 4) if d + m + f == 10]
    by = {t: sorted([e for e in bs["elements"] if e["element_type"] == t and pts.get(e["id"], {}).get("minutes", 0) > 0],
                    key=lambda e: -pts[e["id"]].get("total_points", 0)) for t in (1, 2, 3, 4)}
    best = None
    for fm in forms:
        pl = by[1][:1] + by[2][:fm[0]] + by[3][:fm[1]] + by[4][:fm[2]]
        if len(pl) != 11:
            continue
        tot = sum(pts[e["id"]]["total_points"] for e in pl)
        if best is None or tot > best[0]:
            best = (tot, fm, pl)
    return best


def card_last_xi(bs, gw):
    pts = _live_all(gw)
    b = best_xi_points(bs, pts)
    if not b:
        return None
    tot, fm, pl = b
    return card_xi(bs, gw, (tot, fm, pl, sum(e["now_cost"] for e in pl) / 10.0), title="أفضل تشكيلة في الجولة %d" % gw,
                   ptsfn=lambda e: float(pts[e["id"]]["total_points"]), sub="الجولة %d · %d-%d-%d · مجموع النقاط: %d" % (gw, fm[0], fm[1], fm[2], tot),
                   foot="الرقم تحت الاسم: نقاط اللاعب في الجولة · C = الأعلى نقاطًا")


def card_fdr(bs, gw):
    from PIL import ImageDraw
    fx = http_get_json(FPL + "fixtures/") or []
    evs = list(range(gw, gw + 5))
    teams = {t["id"]: t for t in bs["teams"]}
    row = {t: {g: [] for g in evs} for t in teams}
    for f in fx:
        if f.get("event") in evs:
            row[f["team_h"]][f["event"]].append((teams[f["team_a"]]["short_name"], "H", f["team_h_difficulty"]))
            row[f["team_a"]][f["event"]].append((teams[f["team_h"]]["short_name"], "A", f["team_a_difficulty"]))
    def avg(t):
        v = [d for g in evs for (_o, _h, d) in row[t][g]]
        return sum(v) / len(v) if v else 9
    order = sorted(teams, key=avg)
    rh, H = 62, 270 + 20 * 62 + 70
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "جدول صعوبة المباريات", "b", 56, C_GREEN, "mm")
    _t(d, (540, 140), "من الجولة %d لـ %d · الأسهل فوق" % (gw, gw + 4), "r", 30, C_MUTE, "mm")
    img = _panel(img, (24, 180, 1056, H - 30), outline=C_GREEN, radius=30)
    d = ImageDraw.Draw(img)
    cols = {1: (0, 150, 70), 2: (80, 200, 110), 3: (150, 150, 165), 4: (255, 140, 60), 5: (220, 40, 70)}
    for k, g in enumerate(evs):
        _t(d, (60 + 85 * k + 40, 218), "GW%d" % g, "b", 24, C_MUTE, "mm")
    for i, t in enumerate(order):
        cy = 250 + i * rh + rh // 2
        b = _badge(teams[t]["code"], 42)
        if b:
            _paste(img, b, (1010, cy), "mm")
        d = ImageDraw.Draw(img)
        nm = _tn(bs, t)
        _t(d, (975, cy), nm, "b", _fit(nm, "b", 30, 520, 20), C_WHITE, "rm")
        for k, g in enumerate(evs):
            x0 = 60 + 85 * k
            fl = row[t][g]
            if not fl:
                d.rounded_rectangle((x0, cy - 24, x0 + 80, cy + 24), 8, fill=(60, 60, 70))
                _t(d, (x0 + 40, cy), "-", "b", 24, C_MUTE, "mm")
            else:
                w = 80 // len(fl)
                for j, (o, hh, df) in enumerate(fl):
                    xa = x0 + j * w
                    d.rounded_rectangle((xa, cy - 24, xa + w - 2, cy + 24), 8, fill=cols.get(df, (120, 120, 120)))
                    _t(d, (xa + w // 2, cy - 7), o, "b", 17 if len(fl) > 1 else 22, (20, 10, 30) if df in (2, 3) else C_WHITE, "mm")
                    _t(d, (xa + w // 2, cy + 13), hh, "r", 14 if len(fl) > 1 else 16, (20, 10, 30) if df in (2, 3) else C_WHITE, "mm")
    _t(d, (540, H - 52), "الأرقام: صعوبة FPL الرسمية · H = ملعبه · A = بره", "r", 24, C_MUTE, "mm")
    return _png(img)


def card_doubts(bs, gw, hours_left):
    els = sorted([e for e in bs["elements"] if e.get("status") in ("d", "i") and e.get("chance_of_playing_next_round") is not None
                  and 0 < e["chance_of_playing_next_round"] < 100 and float(e["selected_by_percent"]) >= 3.0],
                 key=lambda e: -float(e["selected_by_percent"]))[:8]
    if not els:
        return None
    return card_list(bs, gw, "لاعيبة مشكوك فيهم قبل الديدلاين", els,
                     lambda e: ("%d%%" % e["chance_of_playing_next_round"], "فرصة اللعب · تملّك %s%%" % e["selected_by_percent"]), (255, 170, 70))


def card_captain_alts(bs, gw_prev, gw_next):
    ev = next((e for e in bs["events"] if e["id"] == gw_prev), {})
    mc = ev.get("most_captained")
    el = next((e for e in bs["elements"] if e["id"] == mc), None)
    if not el:
        return None
    pts = _live_all(gw_prev)
    alts = sorted([e for e in bs["elements"] if e.get("status") == "a" and e["id"] != mc and e["now_cost"] <= max(70, el["now_cost"] - 30)
                   and e["element_type"] == el["element_type"] and e["minutes"] >= 300 and _ep(e) > 0], key=lambda e: -_ep(e))[:5]
    els = [el] + alts
    def vf(e):
        if e["id"] == mc:
            return ("%d" % pts.get(mc, {}).get("total_points", 0), "الأكثر كابتن في الجولة %d · %s" % (gw_prev, _mil(e)))
        return ("%.1f" % _ep(e), "بديل أرخص · %s · نقط متوقعة" % _mil(e))
    return card_list(bs, gw_next, "الأكثر كابتن وبدائل أرخص", els, vf, C_GOLD)


def card_review(bs, gw):
    pts = _live_all(gw)
    top = sorted([e for e in bs["elements"] if e["id"] in pts], key=lambda e: -pts[e["id"]].get("total_points", 0))[:5]
    flops = sorted([e for e in bs["elements"] if pts.get(e["id"], {}).get("minutes", 0) >= 60 and float(e["selected_by_percent"]) >= 10.0],
                   key=lambda e: pts[e["id"]].get("total_points", 0))[:5]
    els = top + flops
    return card_list(bs, gw, "مراجعة الجولة", els,
                     lambda e: ("%d" % pts[e["id"]]["total_points"], ("الأعلى نقاطًا" if e in top else "خيّب الآمال") + " · تملّك %s%%" % e["selected_by_percent"]), C_GREEN)


def _yellow_limit(gw):
    return 5 if gw <= 19 else 10 if gw <= 32 else 15


def card_suspension(bs, gw):
    lim = _yellow_limit(gw)
    els = sorted([e for e in bs["elements"] if e.get("yellow_cards", 0) == lim - 1 and e["minutes"] > 0 and e.get("status") != "s"],
                 key=lambda e: -float(e["selected_by_percent"]))[:8]
    if not els:
        return None
    return card_list(bs, gw, "قريبين من الإيقاف", els, lambda e: ("%d" % e["yellow_cards"], "إنذارات · الإيقاف عند %d · تملّك %s%%" % (lim, e["selected_by_percent"])), (255, 220, 70))


def card_value(bs, gw, worst=False):
    c = [e for e in bs["elements"] if e["minutes"] >= 450]
    def v(e):
        return e["total_points"] / (e["now_cost"] / 10.0)
    if worst:
        els = sorted([e for e in c if e["now_cost"] >= 60 and float(e["selected_by_percent"]) >= 5.0], key=v)[:8]
        return card_list(bs, gw, "أسوأ قيمة (مرشحين للبيع)", els, lambda e: ("%.1f" % v(e), "نقطة لكل مليون · %s · %d نقطة" % (_mil(e), e["total_points"])), C_PINK)
    els = []
    for t in (1, 2, 3, 4):
        els += sorted([e for e in c if e["element_type"] == t], key=lambda e: -v(e))[:2]
    return card_list(bs, gw, "أفضل قيمة لكل مركز", els, lambda e: ("%.1f" % v(e), "نقطة لكل مليون · %s · %s" % (_mil(e), {1: "حارس", 2: "مدافع", 3: "وسط", 4: "هجوم"}[e["element_type"]])), C_GREEN)


def card_form5(bs, gw):
    els = sorted([e for e in bs["elements"] if e["minutes"] >= 300 and e.get("status") == "a"], key=lambda e: -float(e.get("form") or 0))[:8]
    return card_list(bs, gw, "أفضل لاعيبة من ناحية الفورم", els, lambda e: (e["form"], "متوسط نقاطه في آخر 5 ماتشات · %s" % _mil(e)), C_GREEN)


def card_xgxa(bs, gw_prev, gw):
    pts = _live_all(gw_prev)
    def g(e, k):
        try:
            return float(pts.get(e["id"], {}).get(k) or 0)
        except Exception:
            return 0.0
    xg = sorted(bs["elements"], key=lambda e: -g(e, "expected_goals"))[:4]
    xa = sorted(bs["elements"], key=lambda e: -g(e, "expected_assists"))[:4]
    els = xg + xa
    return card_list(bs, gw, "الـxG والـxA في الجولة %d" % gw_prev, els,
                     lambda e: (("%.2f" % g(e, "expected_goals")) if e in xg else ("%.2f" % g(e, "expected_assists")),
                                "أهداف متوقعة xG" if e in xg else "أسيست متوقعة xA"), (120, 190, 255))


def _fmt_k(v):
    return ("%.0fK" % (v / 1000.0)) if v < 1000000 else ("%.2fM" % (v / 1e6))


# ----------------------- الكروت الجديدة (قرار كريم 4 ديسمبر): ملخص قبل الديدلاين بـ3 ساعات + اتباعوا/اتشالوا + الفخ + المفاجأة + أحسن وأسوأ فورمة آخر 4 جولات -----------------------
# كلها أرقام FPL الرسمية بس، مرة واحدة في الجولة (مفاتيح fx_sched)، وبترجع None لو الداتا ناقصة فما ينزلش كارت.


def card_predl_summary(bs, gw):
    """ملخص قبل الديدلاين بحوالي 3 ساعات: وقت القفل بتوقيت القاهرة + الأكثر شراءً وبيعًا + أهم المشكوك فيهم."""
    from PIL import ImageDraw
    ev = next((e for e in bs["events"] if e["id"] == gw), None)
    if not ev or not ev.get("deadline_time"):
        return None
    dl = datetime.fromisoformat(ev["deadline_time"].replace("Z", "+00:00")).astimezone(CAIRO)
    els_in = sorted(bs["elements"], key=lambda e: -(e.get("transfers_in_event") or 0))[:3]
    els_out = sorted(bs["elements"], key=lambda e: -(e.get("transfers_out_event") or 0))[:3]
    if not els_in or not els_out or (els_in[0].get("transfers_in_event") or 0) <= 0 or (els_out[0].get("transfers_out_event") or 0) <= 0:
        return None
    doubts = sorted([e for e in bs["elements"] if e.get("chance_of_playing_next_round") is not None
                     and 0 < e["chance_of_playing_next_round"] < 100 and float(e.get("selected_by_percent") or 0) >= 5.0],
                    key=lambda e: -float(e["selected_by_percent"]))[:2]
    teams = {t["id"]: t for t in bs["teams"]}
    rows = [("in", e) for e in els_in] + [("out", e) for e in els_out] + [("dbt", e) for e in doubts]
    rh = 96
    H = 260 + len(rows) * rh + 60
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    title = "ملخص ما قبل الديدلاين"
    _t(d, (540, 70), title, "b", _fit(title, "b", 52, 900, 30), C_GOLD, "mm")
    _t(d, (540, 128), "الجولة %d · الديدلاين الساعة %s" % (gw, dl.strftime("%I:%M %p").replace("AM", "ص").replace("PM", "م")), "r", 30, C_MUTE, "mm")
    img = _panel(img, (30, 170, 1050, H - 40), outline=C_GOLD)
    d = ImageDraw.Draw(img)
    for i, (kind, e) in enumerate(rows):
        cy = 170 + 25 + i * rh + rh // 2
        ph = _photo(str(e["code"]), (60, 76))
        if ph:
            _paste(img, ph, (995, cy), "mm")
            d = ImageDraw.Draw(img)
        b = _badge(teams[e["team"]]["code"], 42)
        if b:
            _paste(img, b, (920, cy), "mm")
            d = ImageDraw.Draw(img)
        nm = _name_ar(e)
        _t(d, (885, cy), nm, "b", _fit(nm, "b", 34, 380, 22), C_WHITE, "rm")
        if kind == "in":
            val, lab, colr = _fmt_k(e.get("transfers_in_event") or 0), "الأكثر شراءً", C_GREEN
        elif kind == "out":
            val, lab, colr = _fmt_k(e.get("transfers_out_event") or 0), "الأكثر بيعًا", C_PINK
        else:
            val, lab, colr = "%d%%" % e["chance_of_playing_next_round"], "فرصة اللعب · مشكوك", (255, 170, 70)
        _t(d, (80, cy - 18), val, "b", 36, colr, "lm")
        _t(d, (80, cy + 22), lab, "r", 26, C_MUTE, "lm")
    return _png(img)


def card_gw_transfers(bs, gw):
    """أكتر لاعيبة اتباعوا واتشالوا في الجولة اللي خلصت (نفس أرقام FPL الرسمية، بتنزل بعد نهاية الجولة)."""
    els_in = sorted(bs["elements"], key=lambda e: -(e.get("transfers_in_event") or 0))[:4]
    els_out = sorted(bs["elements"], key=lambda e: -(e.get("transfers_out_event") or 0))[:4]
    if not els_in or not els_out or (els_in[0].get("transfers_in_event") or 0) <= 0 or (els_out[0].get("transfers_out_event") or 0) <= 0:
        return None                      # الأرقام اتحدّثت للجولة الجديدة أو ناقصة: ما ينزلش
    els = els_in + els_out

    def vf(e):
        if e in els_in:
            return (_fmt_k(e.get("transfers_in_event") or 0), "اتشرى في الجولة · تملّك %s%%" % e["selected_by_percent"])
        return (_fmt_k(e.get("transfers_out_event") or 0), "اتباع في الجولة · تملّك %s%%" % e["selected_by_percent"])
    return card_list(bs, gw, "أكتر لاعيبة اتباعوا واتشالوا", els, vf, C_GOLD)


def card_trap(bs, gw):
    """فخ الجولة: لاعيبة متملّكين جدًا (20%+) لعبوا (45+ دقيقة) وجابوا نقطتين أو أقل."""
    pts = _live_all(gw)
    if not pts:
        return None
    els = sorted([e for e in bs["elements"] if float(e.get("selected_by_percent") or 0) >= 20.0
                  and pts.get(e["id"], {}).get("minutes", 0) >= 45 and pts.get(e["id"], {}).get("total_points", 0) <= 2],
                 key=lambda e: (pts[e["id"]].get("total_points", 0), -float(e.get("selected_by_percent") or 0)))[:5]
    if not els:
        return None
    return card_list(bs, gw, "فخ الجولة", els,
                     lambda e: ("%d" % pts[e["id"]]["total_points"], "نقط بس · تملّك %s%%" % e["selected_by_percent"]), C_PINK)


def card_surprise(bs, gw):
    """مفاجآت الجولة: لاعيبة تملّكهم 3% أو أقل وجابوا 8 نقط أو أكتر."""
    pts = _live_all(gw)
    if not pts:
        return None
    els = sorted([e for e in bs["elements"] if float(e.get("selected_by_percent") or 0) <= 3.0
                  and pts.get(e["id"], {}).get("total_points", 0) >= 8],
                 key=lambda e: -pts[e["id"]].get("total_points", 0))[:5]
    if not els:
        return None
    return card_list(bs, gw, "مفاجآت الجولة", els,
                     lambda e: ("%d" % pts[e["id"]]["total_points"], "تملّك %s%% بس" % e["selected_by_percent"]), C_GREEN)


def card_form4(bs, gw):
    """أحسن وأسوأ فورمة في آخر 4 جولات (مجموع نقط الجولات الأربع من بيانات FPL اللايف الرسمية). الأسوأ من المتملّكين 10%+ بس عشان يبقى له معنى."""
    if gw < 4:
        return None
    agg, ok = {}, 0
    for g in range(gw - 3, gw + 1):
        pts = _live_all(g)
        if not pts:
            continue
        ok += 1
        for pid, st in pts.items():
            a = agg.setdefault(pid, [0, 0])
            a[0] += int(st.get("total_points") or 0)
            a[1] += int(st.get("minutes") or 0)
    if ok < 4:                           # لازم الأربع جولات كاملين وإلا ما ينزلش
        return None

    def p_of(e):
        return agg.get(e["id"], [0, 0])[0]

    def m_of(e):
        return agg.get(e["id"], [0, 0])[1]
    played = [e for e in bs["elements"] if m_of(e) >= 120]
    best = sorted(played, key=lambda e: -p_of(e))[:4]
    worst = sorted([e for e in played if float(e.get("selected_by_percent") or 0) >= 10.0], key=p_of)[:4]
    if not best or not worst:
        return None
    els = best + worst
    return card_list(bs, gw, "أحسن وأسوأ فورمة · آخر 4 جولات", els,
                     lambda e: ("%d" % p_of(e), ("أحسن فورمة" if e in best else "أسوأ فورمة") + " · %d دقيقة · تملّك %s%%" % (m_of(e), e["selected_by_percent"])),
                     C_GOLD)


def card_compare(bs, gw):
    from PIL import ImageDraw
    a, b = _cap_picks(bs, 2)
    H = 980
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "مين كابتنك؟", "b", 58, C_GOLD, "mm")
    _t(d, (540, 140), "مقارنة بين أفضل اختيارين · الجولة %d" % gw, "r", 30, C_MUTE, "mm")
    img = _panel(img, (30, 180, 1050, H - 30), outline=C_GOLD)
    d = ImageDraw.Draw(img)
    for x, e in ((800, a), (280, b)):
        ph = _photo(str(e["code"]), (170, 215))
        if ph:
            _paste(img, ph, (x, 330), "mm")
        d = ImageDraw.Draw(img)
        nm = _name_ar(e)
        _t(d, (x, 480), nm, "b", _fit(nm, "b", 42, 400, 26), C_WHITE, "mm")
    rows = [("النقط المتوقعة", lambda e: "%.1f" % _ep(e)), ("السعر", lambda e: _mil(e)), ("الفورم", lambda e: e["form"]),
            ("متوسط النقاط للماتش", lambda e: e["points_per_game"]), ("إجمالي النقاط", lambda e: str(e["total_points"])),
            ("نسبة التملّك", lambda e: e["selected_by_percent"] + "%")]
    for i, (lab, fn) in enumerate(rows):
        cy = 560 + i * 62
        _t(d, (540, cy), lab, "r", 26, C_MUTE, "mm")
        va, vb = fn(a), fn(b)
        _t(d, (800, cy), va, "b", 34, C_GREEN, "mm")
        _t(d, (280, cy), vb, "b", 34, C_GREEN, "mm")
    return _png(img)


def card_cheap15(bs, gw):
    c = [e for e in bs["elements"] if e.get("status") == "a" and e["minutes"] >= 450]
    need = {1: 2, 2: 5, 3: 5, 4: 3}
    pick, per = [], {}
    for t in (1, 2, 3, 4):
        for e in sorted([x for x in c if x["element_type"] == t], key=lambda x: (x["now_cost"], -x["total_points"])):
            if sum(1 for p in pick if p["element_type"] == t) >= need[t]:
                break
            if per.get(e["team"], 0) >= 3:
                continue
            pick.append(e)
            per[e["team"]] = per.get(e["team"], 0) + 1
    if len(pick) != 15:
        return None
    tot = sum(e["now_cost"] for e in pick) / 10.0
    return card_list(bs, gw, "أرخص 15 لاعيب (لعبوا فعلاً)", pick, lambda e: (_mil(e), "%d نقطة · %s" % (e["total_points"], {1: "حارس", 2: "مدافع", 3: "وسط", 4: "هجوم"}[e["element_type"]])), C_GREEN)


def card_dgw(bs, gw_from):
    fx = http_get_json(FPL + "fixtures/") or []
    cnt = {}
    for f in fx:
        ev = f.get("event")
        if ev and gw_from <= ev <= gw_from + 7:
            for t in (f["team_h"], f["team_a"]):
                cnt.setdefault(ev, {}).setdefault(t, 0)
                cnt[ev][t] += 1
    nteams = len(bs["teams"])
    rows = []
    for ev in sorted(cnt):
        dbl = [t for t, n in cnt[ev].items() if n >= 2]
        blank = [t["id"] for t in bs["teams"] if t["id"] not in cnt[ev]]
        if dbl:
            rows.append(("دبل جيم ويك", ev, dbl))
        if blank and len(blank) < nteams:
            rows.append(("بلانك", ev, blank))
    if not rows:
        return None
    return rows


def card_dgw_img(bs, rows):
    from PIL import ImageDraw
    H = 280 + sum(110 + 40 * (len(r[2]) // 3) for r in rows)
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "تنبيه الجولات الخاصة", "b", 56, C_GOLD, "mm")
    _t(d, (540, 140), "فكّر في الشيبس (وايلدكارد / بنش بوست) من دلوقتي", "r", 28, C_MUTE, "mm")
    img = _panel(img, (30, 180, 1050, H - 30), outline=C_GOLD)
    d = ImageDraw.Draw(img)
    y = 215
    for lab, ev, tl in rows:
        _t(d, (1010, y + 25), "%s · الجولة %d" % (lab, ev), "b", 38, C_GREEN if lab != "بلانك" else C_PINK, "rm")
        nm = "، ".join(_tn(bs, t) for t in tl)
        _t(d, (1010, y + 80), nm, "r", _fit(nm, "r", 28, 960, 18), C_WHITE, "rm")
        y += 110 + 40 * (len(tl) // 3)
    return _png(img)


def card_engage(bs, gw):
    from PIL import ImageDraw
    outs = sorted(bs["elements"], key=lambda e: -e["transfers_out_event"])[:3]
    caps = _cap_picks(bs, 3)
    H = 1000
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "الجولة %d · رأيك؟" % gw, "b", 58, C_GREEN, "mm")
    img = _panel(img, (30, 140, 1050, H - 30), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    for blk, (title, els, accent) in enumerate((("مين كابتنك؟", caps, C_GOLD), ("مين هتطيّره؟", outs, C_PINK))):
        y0 = 180 + blk * 400
        _t(d, (540, y0 + 20), title, "b", 46, accent, "mm")
        for i, e in enumerate(els):
            cx = 190 + i * 350
            ph = _photo(str(e["code"]), (120, 150))
            if ph:
                _paste(img, ph, (cx, y0 + 135), "mm")
            d = ImageDraw.Draw(img)
            nm = _name_ar(e)
            _t(d, (cx, y0 + 250), nm, "b", _fit(nm, "b", 32, 320, 20), C_WHITE, "mm")
            _t(d, (cx, y0 + 288), (_mil(e)), "r", 24, C_MUTE, "mm")
    return _png(img)


def card_live_top(bs, gw):
    pts = _live_all(gw)
    top = sorted([e for e in bs["elements"] if pts.get(e["id"], {}).get("minutes", 0) > 0], key=lambda e: -pts[e["id"]].get("total_points", 0))[:8]
    if not top:
        return None
    return card_list(bs, gw, "الأعلى نقاطًا الآن", top, lambda e: ("%d" % pts[e["id"]]["total_points"], "نقطة · %s دقيقة" % pts[e["id"]].get("minutes", 0)), C_GREEN)


FX_MAX_PER_HOUR = 6
FX_MIN_GAP_MIN = 10          # فاصل بين الكروت المجدولة العادية (اللي مواعيدها متحددة قبل كده بتنزل في ميعادها زي ما هي وبتسجل وقتها هنا)
FX_POST_GAP_MIN = 30         # كروت بعد الجولة (مراجعة / أفضل تشكيلة / xG): كارت كل نص ساعة


def _mark_sched():
    state["sched_last"] = time.time()
# (مفتاح، نوع، فتح، قفل (ساعات قبل الديدلاين)، بانّي الكارت، كابشن)
def card_availability(bs, gw):
    """جدول الجاهزية: 4 أندية في كل صورة (5 صور للدوري). لكل نادي 3 أعمدة: متاح (الأعلى تملّكًا) / مشكوك / غائب (إصابة أو إيقاف)."""
    from PIL import ImageDraw
    C_Y, C_R = (255, 195, 40), (235, 60, 60)
    clubs = sorted(bs["teams"], key=lambda t: _tn(bs, t["id"]))
    per = 4
    groups = [clubs[i:i + per] for i in range(0, len(clubs), per)]
    out = []
    LINES, RH, BH = 5, 42, 330
    for gi, grp in enumerate(groups):
        H = 175 + len(grp) * BH + 20
        img = _canvas(1080, H)
        d = ImageDraw.Draw(img)
        title = "جاهزية اللاعبين · الجولة %d" % gw
        _t(d, (540, 62), title, "b", _fit(title, "b", 52, 800, 30), C_GREEN, "mm")
        _t(d, (540, 120), "%d/%d" % (gi + 1, len(groups)), "r", 26, C_MUTE, "mm")
        y = 160
        for t in grp:
            img = _panel(img, (30, y, 1050, y + BH - 14), outline=C_GREEN)
            d = ImageDraw.Draw(img)
            els = [e for e in bs["elements"] if e["team"] == t["id"]]
            own = lambda e: float(e.get("selected_by_percent") or 0)
            fit = sorted([e for e in els if e.get("status") == "a" and (e.get("chance_of_playing_next_round") in (None, 100)) and e.get("minutes", 0) > 0], key=lambda e: -own(e))
            dbt = sorted([e for e in els if e.get("status") == "d" and own(e) >= 0.5], key=lambda e: -own(e))
            gone = sorted([e for e in els if e.get("status") in ("i", "s", "u") and own(e) >= 1.0], key=lambda e: -own(e))
            _t(d, (1025, y + 34), _tn(bs, t["id"]), "b", 38, C_WHITE, "rm")
            cols = [("متاح", C_GREEN, fit, 1020), ("مشكوك", C_Y, dbt, 700), ("غائب", C_R, gone, 380)]
            for hd, colr, lst, rx in cols:
                _t(d, (rx - 4, y + 82), hd, "b", 28, colr, "rm")
                shown = lst[:LINES - (1 if len(lst) > LINES else 0)]
                yy = y + 122
                for e in shown:
                    txt = "\u200f" + _name_ar(e)
                    if hd == "غائب":
                        low = (e.get("news") or "").lower()
                        why = next((ar for en, ar in _BODY_AR if en in low), "") or ("إيقاف" if "suspen" in low else "")
                        if why:
                            txt += " · " + why
                    _t(d, (rx - 4, yy), txt, "r", _fit(txt, "r", 30, 300, 20), C_WHITE, "rm")
                    yy += RH - 4
                if len(lst) > len(shown):
                    _t(d, (rx - 4, yy), ("\u200f+%d متاحين آخرين" if hd == "متاح" else "\u200f+%d آخرين") % (len(lst) - len(shown)), "r", 24, C_MUTE, "rm")
                elif not lst:
                    _t(d, (rx - 4, yy), "\u200f—", "r", 28, C_MUTE, "rm")
            y += BH
        out.append(_png(img))
    return out


def card_season_leaders(bs, key, title):
    top = sorted(bs["elements"], key=lambda e: -e.get(key, 0))[:8]
    return card_tops_rows(bs, title, "الموسم الحالي", [(e, "%d" % e.get(key, 0), e.get(key, 0)) for e in top], "الدوري الإنجليزي الممتاز")


def card_best_managers(bs, gw):
    """أفضل مديرين في الجولة من أول 10K: نقاط الجولة من جدول الدوري العام (event_total) بعد ما الجولة تخلص."""
    from PIL import ImageDraw
    import concurrent.futures as cf

    def page(pn):
        r = http_get_json(FPL + "leagues-classic/314/standings/?page_standings=%d" % pn, tries=2)
        return (r or {}).get("standings", {}).get("results", [])
    allr = []
    with cf.ThreadPoolExecutor(4) as ex:
        for lst in ex.map(page, range(1, TOPS_PAGES + 1)):
            allr += lst
    if len(allr) < 5000:
        return None
    top = sorted(allr, key=lambda x: -x.get("event_total", 0))[:6]
    if top[0].get("event_total", 0) <= 0:
        return None
    H = 190 + 40 + len(top) * 100 + 40 + 80
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), "أفضل مديرين الجولة %d" % gw, "b", 52, C_GREEN, "mm")
    lab = "10K" if len(allr) >= 9800 else format(len(allr) // 100 * 100, ",")
    _t(d, (540, 128), "بين توب %s" % lab, "r", 28, C_MUTE, "mm")
    img = _panel(img, (30, 170, 1050, H - 90), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    for i, x in enumerate(top):
        cy = 170 + 28 + i * 100 + 50
        d.ellipse((960, cy - 30, 1020, cy + 30), fill=C_GOLD if i == 0 else (95, 65, 135))
        _t(d, (990, cy), str(i + 1), "b", 36, (25, 10, 45) if i == 0 else C_WHITE, "mm")
        nm = _glyph_safe(x.get("player_name", "")) or "-"
        tm = _glyph_safe(x.get("entry_name", "")) or "-"
        _t(d, (930, cy - 16), nm, "b", _fit(nm, "b", 36, 560, 22), C_WHITE, "rm")
        _t(d, (930, cy + 22), tm, "r", _fit(tm, "r", 26, 560, 18), C_MUTE, "rm")
        _t(d, (340, cy), "%d نقطة" % x["event_total"], "b", 42, C_GOLD, "rm")
    _t(d, (540, H - 50), "العينة: %s مدير" % format(len(allr), ","), "r", 24, C_MUTE, "mm")
    return _png(img)


FX_PLAN = [
    # (مفتاح، نوع، يفتح قبل الديدلاين بكام ساعة، يقفل، بانّي الكارت، كابشن). كل كارت له خانته ومرة واحدة في الجولة، والفاصل بينهم 10 دقايق على الأقل
    ("dgw", "pre", 24, 20, lambda bs, g, p: (lambda r: card_dgw_img(bs, r) if r else None)(card_dgw(bs, g)), "⚠️ تنبيه جولة خاصة (دبل/بلانك)"),
    ("value", "pre", 22, 19, lambda bs, g, p: card_value(bs, g), "💎 أفضل قيمة لكل مركز"),
    ("form", "pre", 19, 16, lambda bs, g, p: card_form5(bs, g), "🔥 الأفضل فورم"),
    ("capalts", "pre", 16, 13, lambda bs, g, p: card_captain_alts(bs, p, g) if p else None, "©️ الأكثر كابتن وبدائل"),
    ("cheap15", "pre", 13, 10, lambda bs, g, p: card_cheap15(bs, g), "🪙 أرخص 15 لاعيب"),
    ("worst", "pre", 10, 7, lambda bs, g, p: card_value(bs, g, worst=True), "🧯 مرشحين للبيع"),
    ("susp", "pre", 7, 4.5, lambda bs, g, p: card_suspension(bs, g), "🟨 قريبين من الإيقاف"),
    ("doubt3", "pre", 4, 2.3, lambda bs, g, p: card_doubts(bs, g, 3), "🩺 مشكوك فيهم · الجولة %d"),
    ("predl", "pre", 3.6, 2.6, lambda bs, g, p: card_predl_summary(bs, g), "⏳ ملخص ما قبل الديدلاين · الجولة %d"),
    ("avail", "pre", 2.0, 1.0, lambda bs, g, p: card_availability(bs, g), "🩺 جاهزية لاعبين الدوري · الجولة %d"),
    ("doubt1", "pre", 0.8, 0.2, lambda bs, g, p: card_doubts(bs, g, 1), "⏰ آخر فرصة: مشكوك فيهم"),
    ("review", "post", 0, 0, lambda bs, g, p: card_review(bs, p) if p else None, "📋 مراجعة الجولة %d"),
    ("lastxi", "post", 0, 0, lambda bs, g, p: card_last_xi(bs, p) if p else None, "🏆 أفضل تشكيلة في الجولة %d"),
    ("xgxa", "post", 0, 0, lambda bs, g, p: card_xgxa(bs, p, g) if p else None, "📈 xG و xA الجولة %d"),
    ("tsum", "post", 0, 0, lambda bs, g, p: card_gw_transfers(bs, p) if p else None, "🔁 أكتر لاعيبة اتباعوا واتشالوا في الجولة %d"),
    ("trap", "post", 0, 0, lambda bs, g, p: card_trap(bs, p) if p else None, "🪤 فخ الجولة %d"),
    ("surp", "post", 0, 0, lambda bs, g, p: card_surprise(bs, p) if p else None, "🎁 مفاجآت الجولة %d"),
    ("form4", "post", 0, 0, lambda bs, g, p: card_form4(bs, p) if p else None, "📈 أحسن وأسوأ فورمة · آخر 4 جولات (لحد الجولة %d)"),
]


# ----------------------- التشكيلة المتوقعة (من بيانات FPL الحقيقية بس) -----------------------
_psum_cache = {}
_BAND = [(80, (0, 200, 110), "80% فأكثر"), (60, (255, 205, 60), "60 - 79%"), (40, (255, 140, 40), "40 - 59%"), (0, (235, 60, 60), "أقل من 40%")]


def _band_col(p):
    return next(c for lo, c, _l in _BAND if p >= lo)


def _team_played(tid):
    fx = http_get_json(FPL + "fixtures/") or []
    return sum(1 for f in fx if f.get("finished") and tid in (f.get("team_h"), f.get("team_a")))


def _news_ctx(bs, tids):
    """مدخلات الأخبار: حالات المؤتمرات (آخر 36 ساعة) + تقارير الصحف (آخر 30 ساعة). بترجع (pst, reps)."""
    pst = {}
    for tid in tids:
        hit = _pn_cache.get(tid)
        if hit and hit[1] and time.time() - hit[0] < 36 * 3600:
            try:
                prow, _n = presser_status_rows(bs, tid, hit[1])
                for st_, el_, _w in prow:
                    pst[el_["id"]] = st_
            except Exception as e:
                log("حالات المؤتمر %s: %s" % (tid, e))
    reps = {}
    for r in state.get("reports", []):
        if time.time() - r["t"] < 30 * 3600:
            reps.setdefault(r["pid"], []).append(r)
    return pst, reps


# ====================== توقع التشكيلة بالإجماع من أكتر من مصدر ======================
_src_cache = {}
LRM = "\u200e"


def _nrm(t):
    t = unicodedata.normalize("NFKD", str(t or ""))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.lower().replace("ø", "o").replace("æ", "ae").replace("ß", "ss").replace("đ", "d").replace("ł", "l")
    return re.sub(r"[^a-z0-9 ]+", " ", t).split()


def _team_index(bs, tid):
    """مفاتيح الاسم -> لاعيب FPL في النادي ده. بنقبل التطابق الفريد بس."""
    idx = {}
    for e in bs["elements"]:
        if e["team"] != tid:
            continue
        keys = set()
        for nm in (e.get("web_name"), e.get("second_name"), (e.get("first_name") or "") + " " + (e.get("second_name") or "")):
            tk = _nrm(nm)
            if tk:
                keys.add(" ".join(tk))
                keys.add(tk[-1])
                if len(tk) > 1:
                    keys.add(tk[0] + " " + tk[-1])
        for k in keys:
            idx.setdefault(k, set()).add(e["id"])
    return idx


def _match_name(idx, name):
    tk = _nrm(name)
    if not tk:
        return None
    for k in (" ".join(tk), tk[0] + " " + tk[-1] if len(tk) > 1 else None, tk[-1], tk[0]):
        if k and k in idx and len(idx[k]) == 1:
            return next(iter(idx[k]))
    return None


def _team_keys(bs, tid):
    t = next(t for t in bs["teams"] if t["id"] == tid)
    ks = {" ".join(_nrm(t["name"])), " ".join(_nrm(t.get("short_name")))}
    al = CLUB_ALIASES.get(t["name"])
    if al:
        ks.add(" ".join(_nrm(al[0])))
    return {k for k in ks if k}


def _same_team(bs, tid, other):
    o = " ".join(_nrm(other))
    return any(k == o or (len(k) > 4 and (k in o or o in k)) for k in _team_keys(bs, tid))


def _cached(key, ttl, fn):
    c = _src_cache.get(key)
    if c and time.time() - c[0] < ttl:
        return c[1]
    try:
        v = fn()
    except Exception as e:
        log("مصدر %s فشل: %s" % (key, e))
        v = None
    _src_cache[key] = (time.time(), v)
    return v


def _http_text(url, tries=2):
    for _i in range(tries):
        _beat()
        try:
            req = urllib.request.Request(url, headers=dict(UA, Accept="text/html,*/*"))
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return raw.decode("utf-8", "replace")
        except Exception:
            time.sleep(1)
    return None


def _365_day(date_s):
    u = ("https://webws.365scores.com/web/games/allscores/?appTypeId=5&langId=1&timezoneName=Africa/Cairo&userCountryId=21"
         "&sports=1&startDate=%s&endDate=%s" % (date_s, date_s))
    return http_get_json(u, tries=2) or {}


def src_365(bs, fx):
    """{tid: {"xi": set(ids), "doubt": set(ids), "form": "4-2-3-1"}} من 365Scores (تشكيلة متوقعة)."""
    def go():
        ko = datetime.strptime(fx["kickoff_time"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=2)
        ds = ko.strftime("%d/%m/%Y")
        games = [g for g in (_365_day(ds).get("games") or []) if g.get("competitionDisplayName") == "Premier League"]
        out = {}
        for g in games:
            h, a = g["homeCompetitor"]["name"], g["awayCompetitor"]["name"]
            if not (_same_team(bs, fx["team_h"], h) and _same_team(bs, fx["team_a"], a)):
                continue
            gd = http_get_json("https://webws.365scores.com/web/game/?appTypeId=5&langId=1&timezoneName=Africa/Cairo&userCountryId=21&gameId=%s&matchupId=&topBookmaker=14" % g["id"], tries=2) or {}
            gm = gd.get("game") or {}
            names = {m["id"]: m.get("name") for m in ((gm.get("members") or []) + (gd.get("members") or [])) if m.get("id")}
            for side, tid in (("homeCompetitor", fx["team_h"]), ("awayCompetitor", fx["team_a"])):
                lu = (gm.get(side) or {}).get("lineups") or {}
                idx = _team_index(bs, tid)
                xi, db = set(), set()
                for m in lu.get("members") or []:
                    nm = names.get(m.get("id")) or m.get("name")
                    eid = _match_name(idx, nm)
                    if not eid:
                        continue
                    if m.get("status") == 1:
                        xi.add(eid)
                        if m.get("isDoubtful"):
                            db.add(eid)
                if xi:
                    out[tid] = {"xi": xi, "doubt": db, "form": lu.get("formation"), "n": len(lu.get("members") or [])}
            break
        return out or None
    return _cached(("365", fx["id"]), 1800, go)


def src_smole(bs, fx):
    """{tid: set(ids)} من مقالات Sports Mole (possible starting lineup)."""
    def go():
        lst = _http_text("https://www.sportsmole.co.uk/football/premier-league/") or ""
        links = set(re.findall(r'href="(/football/[^"]+/preview/[^"]+prediction-team-news-lineups[^"]+\.html)"', lst))
        for ln in links:
            slug = ln.rsplit("/", 1)[-1].replace("-", " ")
            if not (_same_team(bs, fx["team_h"], slug.split(" vs ")[0].split("preview")[-1]) if " vs " in slug else False):
                # slug بيحتوي أسماء الفريقين: بنتأكد إن الاتنين موجودين
                pass
            if not (any(k in slug for k in _team_keys(bs, fx["team_h"])) and any(k in slug for k in _team_keys(bs, fx["team_a"]))):
                continue
            html = _http_text("https://www.sportsmole.co.uk" + ln) or ""
            txt = re.sub(r"<[^>]+>", " ", html)
            txt = re.sub(r"\s+", " ", txt)
            parts = re.split(r"possible starting lineup\s*:", txt, flags=re.I)
            if len(parts) < 3:
                continue
            res = {}
            # parts[0] ينتهي باسم الفريق الأول، parts[1] ينتهي باسم التاني
            for tid, chunk, before in ((fx["team_h"], parts[1], parts[0]), (fx["team_a"], parts[2], parts[1])):
                seg = chunk[:260]
                idx = _team_index(bs, tid)
                ids = []
                for nm in re.split(r"[;,]", seg):
                    eid = _match_name(idx, nm.strip().split(" ")[-1] if nm.strip() else "")
                    if eid and eid not in ids:
                        ids.append(eid)
                    if len(ids) >= 11:
                        break
                if len(ids) >= 9:
                    res[tid] = set(ids)
            if res:
                return res
        return None
    return _cached(("smole", fx["id"]), 1800, go)


def src_injuries(bs):
    """{eid: "out"|"doubt"} من premierinjuries.com (جدول الإصابات)."""
    def go():
        html = _http_text("https://www.premierinjuries.com/injury-table.php")
        if not html:
            return None
        txt = re.sub(r"<[^>]+>", "|", html)
        txt = re.sub(r"\s*\|\s*(\|\s*)*", "|", txt)
        out = {}
        for t in bs["teams"]:
            pass
        by_team = {t["id"]: _team_index(bs, t["id"]) for t in bs["teams"]}
        names = {}
        for m in re.finditer(r"\|Player\|([^|]{3,40})\|Reason\|([^|]{2,60})\|(?:Further Detail\|[^|]*\|)?Potential Return\|([^|]*)\|Condition\|([^|]*)\|(?:[^|]*\|){0,3}?Status\|([^|]*)\|", txt):
            names[m.group(1).strip()] = (m.group(5).strip().lower(), m.group(4).strip().lower())
        if not names:
            return None
        for e in bs["elements"]:
            idx = by_team[e["team"]]
            for nm, (stt, cond) in names.items():
                if _match_name(idx, nm) == e["id"]:
                    out[e["id"]] = "out" if ("out" in stt or "ruled" in stt or "out" in cond) else "doubt"
        return out
    return _cached(("inj",), 3600, go)


def consensus_info(bs, fx):
    a = src_365(bs, fx)
    b = src_smole(bs, fx)
    c = src_injuries(bs)
    log("🧮 مصادر التشكيلة %s-%s: 365=%s SportsMole=%s Injuries=%s" % (
        _tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]),
        ("%d/%d" % tuple(len(a.get(t, {}).get("xi", ())) for t in (fx["team_h"], fx["team_a"]))) if a else "x",
        ("%d/%d" % tuple(len(b.get(t, ())) for t in (fx["team_h"], fx["team_a"]))) if b else "x",
        len(c) if c else "x"))
    return {"365": a, "smole": b, "inj": c}


def predict_xi(bs, tid, fx_all=None, ctx=None, info=None):
    """[(element, نسبة%)] 11 لاعيب. النسبة = 0.4 × نسبة البدء في الموسم + 0.6 × نسبة البدء في آخر 5 ماتشات (element-summary)، × فرصة اللعب لو FPL معلّم شك. إصابة/إيقاف/غياب = مستبعد."""
    played = max(1, sum(1 for f in (fx_all or []) if f.get("finished") and tid in (f.get("team_h"), f.get("team_a"))))
    els = [e for e in bs["elements"] if e["team"] == tid and e.get("starts", 0) > 0]
    els.sort(key=lambda e: -e.get("minutes", 0))
    pst, reps = ctx if ctx else _news_ctx(bs, [tid])
    res = []
    cand = list(els[:18])
    have = {e["id"] for e in cand}
    for typ in (1, 2, 3, 4):
        for e in [x for x in els if x["element_type"] == typ][:2]:
            if e["id"] not in have:
                cand.append(e); have.add(e["id"])
    if info:
        extra = set(((info.get("365") or {}).get(tid) or {}).get("xi", ())) | set((info.get("smole") or {}).get(tid, ()))
        for e in bs["elements"]:
            if e["team"] == tid and e["id"] in extra and e["id"] not in have:
                cand.append(e); have.add(e["id"])
    for e in cand:
        ps = pst.get(e["id"])
        if (e.get("status") in ("i", "s", "u", "n") and not (ps == "back" and e.get("status") != "s")) or ps == "out":
            continue
        cp = e.get("chance_of_playing_next_round")
        if cp is not None and cp <= 0 and ps != "back":
            continue
        season = min(1.0, e["starts"] / played)
        recent = None
        c = _psum_cache.get(e["id"])
        if not c or time.time() - c[0] > 6 * 3600:
            sm = http_get_json(FPL + "element-summary/%d/" % e["id"])
            time.sleep(0.3)
            c = (time.time(), (sm or {}).get("history") or [])
            _psum_cache[e["id"]] = c
        h = c[1][-5:]
        if len(h) >= 3:
            recent = sum(1 for x in h if x.get("starts")) / len(h)
        p = season if recent is None else 0.4 * season + 0.6 * recent
        if cp is not None and cp < 100 and ps != "back":
            p *= cp / 100.0
        if ps == "doubt":
            p *= 0.5
        if info:
            ws, sc = 1.0, 1.0 * p
            s3 = (info.get("365") or {}).get(tid)
            if s3:
                ws += 3.0; sc += 3.0 * (1.0 if e["id"] in s3["xi"] else 0.0)
                if e["id"] in s3["doubt"]:
                    sc *= 0.8
            s2 = (info.get("smole") or {}).get(tid)
            if s2:
                ws += 2.0; sc += 2.0 * (1.0 if e["id"] in s2 else 0.0)
            p = sc / ws
            ij = (info.get("inj") or {}).get(e["id"])
            if ij == "out" and ps != "back":
                continue
            if ij == "doubt":
                p *= 0.6
        rr = reps.get(e["id"], [])
        if rr and ps != "back":
            p *= (0.4 if len({r["src"] for r in rr}) >= 2 else 0.6) if any(r["typ"] == "inj" for r in rr) else 0.6
        res.append((e, int(round(p * 100))))
    gk = sorted([r for r in res if r[0]["element_type"] == 1], key=lambda r: -r[1])[:1]
    rest = sorted([r for r in res if r[0]["element_type"] != 1], key=lambda r: -r[1])
    pick, cnt = list(gk), {2: 0, 3: 0, 4: 0}
    need_map = {2: 3, 3: 2, 4: 1}
    s3x = ((info or {}).get("365") or {}).get(tid)
    if s3x and len(s3x["xi"]) == 11:
        tp = {e["id"]: e["element_type"] for e in bs["elements"] if e["team"] == tid}
        cc = {2: 0, 3: 0, 4: 0}
        for i_ in s3x["xi"]:
            if tp.get(i_) in cc:
                cc[tp[i_]] += 1
        if sum(cc.values()) == 10 and cc[2] >= 3 and cc[4] >= 1:
            need_map = cc
    for typ, need in ((2, need_map[2]), (3, need_map[3]), (4, need_map[4])):
        for r in [r for r in rest if r[0]["element_type"] == typ][:need]:
            pick.append(r)
            cnt[typ] += 1
    cap = dict(need_map) if sum(need_map.values()) == 10 and need_map != {2: 3, 3: 2, 4: 1} else {2: 5, 3: 5, 4: 3}
    for r in rest:
        if len(pick) >= 11:
            break
        if r in pick or cnt[r[0]["element_type"]] >= cap[r[0]["element_type"]]:
            continue
        pick.append(r)
        cnt[r[0]["element_type"]] += 1
    return pick


def fixtures_gw(bs):
    """الجولة الحالية: لو ديدلاين الجاية عدّى نعتبرها هي الحالية."""
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    cur = next((e for e in bs["events"] if e.get("is_current")), None)
    if nxt and nxt.get("deadline_time") and datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) <= datetime.now(timezone.utc):
        return nxt["id"]
    return (cur or nxt or {}).get("id")


def card_fixtures(bs, gw, fx_all):
    """جدول ماتشات الجولة بتوقيت القاهرة، متجمعة باليوم، بالشعارات."""
    from PIL import ImageDraw
    fxs = sorted([f for f in fx_all if f.get("event") == gw and f.get("kickoff_time")], key=lambda f: f["kickoff_time"])
    cz = _ZI("Africa/Cairo")
    days = {}
    for f in fxs:
        days.setdefault(_kick(f).astimezone(cz).date(), []).append(f)
    AR_D = ["الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
    AR_M = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    RH, HH = 74, 62
    H = 190 + sum(HH + RH * len(v) + 14 for v in days.values()) + 70
    W = 1080
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), "ماتشات الجولة %d" % gw, "b", 56, C_GREEN, "mm")
    _t(d, (540, 128), "بتوقيت القاهرة", "r", 28, C_MUTE, "mm")
    teams = {t["id"]: t for t in bs["teams"]}
    y = 172
    for day, lst in days.items():
        img = _panel(img, (24, y, W - 24, y + HH + RH * len(lst) + 6), radius=26)
        d = ImageDraw.Draw(img)
        _t(d, (540, y + HH / 2), "%s %d %s" % (AR_D[day.weekday()], day.day, AR_M[day.month - 1]), "b", 32, C_GOLD, "mm")
        yy = y + HH
        for f in lst:
            cy = yy + RH / 2
            tm = _kick(f).astimezone(cz).strftime("%I:%M").lstrip("0")
            ap = "م" if _kick(f).astimezone(cz).hour >= 12 else "ص"
            _t(d, (540, cy), "%s %s" % (tm, ap), "b", 32, C_WHITE, "mm")
            for tid, side in ((f["team_h"], 1), (f["team_a"], -1)):
                xb = 540 + side * 105
                try:
                    b = _badge(teams[tid]["code"], 52)
                    if b:
                        img.alpha_composite(b, (int(xb + side * 0 - 26 + side * 0), int(cy - 26))) if img.mode == "RGBA" else img.paste(b, (int(xb - 26), int(cy - 26)), b)
                except Exception as e:
                    log("شعار: %s" % e)
                d = ImageDraw.Draw(img)
                nm = _tn(bs, tid)
                _t(d, (xb + side * 40, cy), nm, "b", _fit(nm, "b", 30, 330, 20), C_WHITE, "lm" if side == 1 else "rm")
            yy += RH
        y += HH + RH * len(lst) + 20
    return _png(img)


def official_xi_fk(bs, fx):
    """مصدر سريع إضافي (كريم 5 ديسمبر): نص بوست القناة العامة. بنأخد أسماء الأساسيين بس كحقايق ونطابقها على قاموس الأسماء الموثوق لفريق الماتش بالظبط:
    لازم بوست واحد حديث فيه اسم الفريقين و11 اسم مؤكد لكل فريق (وجون واحد)، غير كده بنسكت (الشك = سكوت). مننسخش نصهم ولا صورتهم ولا بنشير ليهم: بنرندر كارتنا إحنا."""
    now = time.time()
    idx = _fk_name_index(bs)
    if not idx:
        return None
    th, ta = fx["team_h"], fx["team_a"]
    nh, na = _ar_norm(_tn(bs, th)), _ar_norm(_tn(bs, ta))
    els = {e["id"]: e for e in bs["elements"] if e["team"] in (th, ta)}
    try:
        posts = _fk_posts() or []
    except Exception:
        return None
    for pid, ts, txt, ph in reversed(posts):
        if not txt or not ts or now - ts > 75 * 60 or ts > _kick(fx).timestamp() + 600:
            continue
        nt = _ar_norm(txt)
        if nh not in nt or na not in nt:
            continue
        padded = " " + " ".join(re.findall(r"[ء-ي]+", nt)) + " "          # حروف عربية خالصة بحدود واضحة (الفواصل بتتشال)
        res = {}
        ok = True
        for tid in (th, ta):
            ids = set()
            for w, e in idx.items():
                if e["team"] == tid and (" " + w + " ") in padded:
                    ids.add(e["id"])
            if len(ids) != 11:
                ok = False
                break
            xi = [els[i] for i in ids if i in els]
            if len([e for e in xi if e["element_type"] == 1]) != 1:
                ok = False
                break
            rows = []
            for typ in (4, 3, 2, 1):
                rows.append([e["id"] for e in sorted((x for x in xi if x["element_type"] == typ), key=lambda x: -x.get("minutes", 0))])
            form = "-".join(str(len(r_)) for r_ in rows[1::-1])
            res[tid] = {"rows": rows, "form": form}
        if ok and len(res) == 2:
            log("📡 التشكيلة الرسمية اتأكدت من نص القناة (%d اسم مطابق): %s - %s" % (sum(len(r_) for t_ in res.values() for r_ in t_["rows"]), _tn(bs, th), _tn(bs, ta)))
            return res
    return None


def official_xi_365(bs, fx):
    """التشكيلة الرسمية من 365Scores لما الحالة Confirmed للفريقين. بيرجع {tid: {"rows": [[eid,...]...] من الهجوم للجون، "form": "4-3-3"}} أو None."""
    ko = datetime.strptime(fx["kickoff_time"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=2)
    ds = ko.strftime("%d/%m/%Y")
    games = [g for g in (_365_day(ds).get("games") or []) if g.get("competitionDisplayName") == "Premier League"]
    for g in games:
        if not (_same_team(bs, fx["team_h"], g["homeCompetitor"]["name"]) and _same_team(bs, fx["team_a"], g["awayCompetitor"]["name"])):
            continue
        gd = http_get_json("https://webws.365scores.com/web/game/?appTypeId=5&langId=1&timezoneName=Africa/Cairo&userCountryId=21&gameId=%s&matchupId=&topBookmaker=14" % g["id"], tries=2) or {}
        gm = gd.get("game") or {}
        names = {m["id"]: m.get("name") for m in (gm.get("members") or []) if m.get("id")}
        out = {}
        for side, tid in (("homeCompetitor", fx["team_h"]), ("awayCompetitor", fx["team_a"])):
            lu = (gm.get(side) or {}).get("lineups") or {}
            if lu.get("status") != "Confirmed":
                return None
            st = [m for m in (lu.get("members") or []) if m.get("status") == 1]
            if len(st) != 11:
                return None
            idx = _team_index(bs, tid)
            lines = {}
            miss = 0
            for m in st:
                eid = _match_name(idx, names.get(m.get("id")) or m.get("name"))
                if not eid:
                    miss += 1
                    continue
                yf = m.get("yardFormation") or {}
                lines.setdefault(yf.get("line", 0), []).append((yf.get("fieldSide", 50), eid))
            if miss > 1:
                return None
            rows = [[e for _s, e in sorted(v)] for _l, v in sorted(lines.items(), reverse=True)]    # الهجوم أول، الجون آخر
            out[tid] = {"rows": rows, "form": lu.get("formation") or "-".join(str(len(r)) for r in rows[1:-1][::-1])}
        return out
    return None


_PL_API = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api"
_PL_H = {"Origin": "https://www.premierleague.com", "Referer": "https://www.premierleague.com/"}


def _pl_get(path):
    for _i in range(2):
        _beat()
        try:
            req = urllib.request.Request(_PL_API + path, headers=dict(UA, **_PL_H))
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
                if raw[:2] == b"\x1f\x8b":
                    raw = gzip.decompress(raw)
                return json.loads(raw.decode("utf-8"))
        except Exception:
            time.sleep(1)
    return None


def official_xi_pl(bs, fx):
    """التشكيلة الرسمية من API الدوري الإنجليزي نفسه (الأساسي). الربط بالـ opta_code بتاع FPL."""
    ko = datetime.strptime(fx["kickoff_time"], "%Y-%m-%dT%H:%M:%SZ")
    season = ko.year if ko.month >= 7 else ko.year - 1
    ms = _cached(("plm", season, fx.get("event")), 3600, lambda: (_pl_get("/v2/matches?competition=8&season=%d&matchweek=%d" % (season, fx["event"])) or {}).get("data"))
    if not ms:
        return None
    mid = None
    for m in ms:
        if _same_team(bs, fx["team_h"], m["homeTeam"]["name"]) and _same_team(bs, fx["team_a"], m["awayTeam"]["name"]):
            mid = m["matchId"]
            break
    if not mid:
        return None
    d = _pl_get("/v3/matches/%s/lineups" % mid)
    if not d:
        return None
    opta = {str(e.get("opta_code") or "").lstrip("p"): e for e in bs["elements"]}
    out = {}
    for side, tid in (("home_team", fx["team_h"]), ("away_team", fx["team_a"])):
        t = d.get(side) or {}
        fm = t.get("formation") or {}
        lines = fm.get("lineup") or []
        if sum(len(l_) for l_ in lines) != 11:
            return None
        rows, miss = [], 0
        for ln in lines:
            r_ = []
            for pid in ln:
                e = opta.get(str(pid))
                if e and e["team"] == tid:
                    r_.append(e["id"])
                else:
                    miss += 1
            rows.append(r_)
        if miss > 1:
            return None
        rows = [r_ for r_ in rows[::-1] if r_]            # الهجوم أول، الجون آخر
        out[tid] = {"rows": rows, "form": str(fm.get("formation") or "-".join(str(len(r_)) for r_ in rows[1::-1]))}
    return out


def official_xi_espn(bs, fx):
    """مصدر تالت: ESPN (rosters لما التشكيلة تتأكد). بنقبل 11 أساسي بالظبط للفريقين + خطة مكتوبة، ومن غير كده null (مفيش متوقعة)."""
    ko = datetime.strptime(fx["kickoff_time"], "%Y-%m-%dT%H:%M:%SZ")
    sb = None
    for dd in {ko.strftime("%Y%m%d"), (ko + timedelta(hours=2)).strftime("%Y%m%d")}:
        sb = _cached(("espnsb", dd), 300, lambda dd=dd: http_get_json("https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard?dates=" + dd, 1))
        evs = (sb or {}).get("events") or []
        ev = None
        for e in evs:
            comp = (e.get("competitions") or [{}])[0]
            hm = [c for c in comp.get("competitors", []) if c.get("homeAway") == "home"]
            aw = [c for c in comp.get("competitors", []) if c.get("homeAway") == "away"]
            if hm and aw and _same_team(bs, fx["team_h"], hm[0]["team"]["displayName"]) and _same_team(bs, fx["team_a"], aw[0]["team"]["displayName"]):
                ev = e
                break
        if ev:
            break
    if not ev:
        return None
    d = http_get_json("https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/summary?event=%s" % ev["id"], 1)
    out = {}
    for side, tid in (("home", fx["team_h"]), ("away", fx["team_a"])):
        r = [x for x in (d or {}).get("rosters", []) if x.get("homeAway") == side]
        if not r:
            return None
        r = r[0]
        st = [p for p in (r.get("roster") or []) if p.get("starter")]
        form = str(r.get("formation") or "")
        if len(st) != 11 or not re.match(r"^\d(-\d){1,4}$", form):
            return None
        nums = [int(x) for x in form.split("-")]
        if sum(nums) != 10:
            return None
        idx = _team_index(bs, tid)
        gk, outf, miss = None, [], 0
        for p in st:
            ab = ((p.get("position") or {}).get("abbreviation") or "").upper()
            eid = _match_name(idx, (p.get("athlete") or {}).get("displayName"))
            if not eid:
                miss += 1
                continue
            if ab == "G":
                gk = eid
                continue
            if ab == "SW" or ab.startswith("CD") or ab.endswith("B"):
                rank = 1
            elif ab.startswith("DM"):
                rank = 2
            elif ab.startswith("CM"):
                rank = 3
            elif ab in ("LM", "RM") or ab.startswith("LM") or ab.startswith("RM"):
                rank = 4
            elif ab.startswith("AM"):
                rank = 4.5
            elif ab == "F":
                rank = 7
            else:
                rank = 6                                   # CF / LW / RW / LF / RF
            side_ = 0 if (ab.endswith("-L") or ab.startswith("L")) else 2 if (ab.endswith("-R") or ab.startswith("R")) else 1
            outf.append((rank, side_, eid))
        if miss or gk is None:
            return None
        outf.sort(key=lambda t: (t[0], t[1]))
        rows, i = [], 0
        for n in nums:
            rows.append([e for _r, _s, e in outf[i:i + n]])
            i += n
        if sum(len(x) for x in rows) != len(outf) or len(outf) != 10:
            return None
        rows = rows[::-1] + [[gk]]                       # الهجوم أول، الجون آخر
        out[tid] = {"rows": rows, "form": form}
    return out


CLUB_SITE = {"Arsenal": "arsenal.com", "Aston Villa": "avfc.co.uk", "Bournemouth": "afcb.co.uk", "Brentford": "brentfordfc.com",
             "Brighton": "brightonandhovealbion.com", "Chelsea": "chelseafc.com", "Coventry City": "ccfc.co.uk",
             "Crystal Palace": "cpfc.co.uk", "Everton": "evertonfc.com", "Fulham": "fulhamfc.com", "Hull City": "wearehullcity.co.uk",
             "Ipswich Town": "itfc.co.uk", "Leeds": "leedsunited.com", "Liverpool": "liverpoolfc.com", "Man City": "mancity.com",
             "Man Utd": "manutd.com", "Newcastle": "newcastleunited.com", "Nott'm Forest": "nottinghamforest.co.uk",
             "Spurs": "tottenhamhotspur.com", "Sunderland": "safc.com"}
_CLUB_XI_TITLE = re.compile(r"(confirmed|line[- ]?ups?|starting (xi|11|eleven)|team news:?\s*(confirmed|.*line))", re.I)
_CLUB_XI_BAD = re.compile(r"(predicted|possible|probable|how to watch|preview|press conference|every word|women|u21|u18|u19|u23|academy|three to watch|view from)", re.I)


def _club_xi_lines(text):
    """أسطر 'Starting XI: أسامي بفواصل' من نص صفحة النادي."""
    out = []
    for m in re.finditer(r"(?im)starting\s+(?:xi|11|eleven|line-?up)\s*[:\-]\s*([^\n]{30,600})", text):
        out.append(m.group(1))
    return out


def _club_xi_for_team(bs, tid, lines):
    idx = _team_index(bs, tid)
    for ln in lines:
        names = [re.sub(r"\(.*?\)", "", n).strip(" .") for n in re.split(r",|;| and ", ln)]
        names = [n for n in names if n]
        if len(names) != 11:
            continue
        ids = []
        for n in names:
            e = _match_name(idx, n)
            if not e:
                break
            ids.append(e)
        if len(ids) == 11 and len(set(ids)) == 11:
            return ids
    return None


def _club_page_text(url):
    def _get():
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read()
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        h = raw.decode("utf-8", "replace")
        h = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
        h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>", "\n", h)
        import html as _hm
        return _hm.unescape(re.sub(r"<[^>]+>", " ", h))
    return _cached(("clubpage", url), 40, _get)


def official_xi_club(bs, fx):
    """مصدر رابع: صفحة 'Confirmed line-ups' على موقع النادي الرسمي (بالبحث في Bing). لازم 11 اسم مؤكد مربوط بلاعيبة FPL لكل فريق، وإلا null.
    الخطة بتتحسب من مراكز FPL (مش مكتوبة في الصفحة)."""
    kick = _kick(fx)
    now = datetime.now(timezone.utc)
    if not (-10 <= (kick - now).total_seconds() / 60.0 <= OFFICIAL_WIN_MIN + 10):
        return None
    teams = {t["id"]: t["name"] for t in bs["teams"]}
    lines_all = []
    for tid in (fx["team_h"], fx["team_a"]):
        dom = CLUB_SITE.get(teams.get(tid))
        if not dom:
            continue
        opp = teams.get(fx["team_a"] if tid == fx["team_h"] else fx["team_h"])
        q = 'site:%s ("confirmed line-ups" OR "confirmed line-up" OR "starting XI")' % dom

        def _srch(q=q):
            return fetch_feed("https://www.bing.com/news/search?q=%s&format=rss&setlang=en-GB" % urllib.parse.quote(q))
        items = _cached(("clubsearch", dom), 45, _srch) or []
        for it in items:
            title = it["title"]
            link = it["link"]
            m = re.search(r"[?&]url=([^&]+)", link)
            if m:
                link = urllib.parse.unquote(m.group(1))
            if dom not in link or not _CLUB_XI_TITLE.search(title) or _CLUB_XI_BAD.search(title):
                continue
            if not it.get("pub") or abs(it["pub"] - kick.timestamp()) > 3 * 3600 or it["pub"] > kick.timestamp() + 600:
                continue                                            # لازم مقال نزل في الساعات اللي قبل الماتش ده
            if not (_same_team(bs, fx["team_h"], title) or _same_team(bs, fx["team_a"], title) or opp.lower() in title.lower()):
                continue
            try:
                txt = _club_page_text(link)
            except Exception as e:
                log("صفحة النادي: %s" % e)
                continue
            if txt:
                lines_all.extend(_club_xi_lines(txt))
    if not lines_all:
        return None
    out = {}
    for tid in (fx["team_h"], fx["team_a"]):
        ids = _club_xi_for_team(bs, tid, lines_all)
        if not ids:
            return None
        pos = {e["id"]: e["element_type"] for e in bs["elements"]}
        g = [i for i in ids if pos.get(i) == 1]
        d = [i for i in ids if pos.get(i) == 2]
        m_ = [i for i in ids if pos.get(i) == 3]
        f = [i for i in ids if pos.get(i) == 4]
        if len(g) != 1 or not f:
            return None
        rows = [r_ for r_ in (f, m_, d, g) if r_]
        out[tid] = {"rows": rows, "form": "-".join(str(len(r_)) for r_ in (d, m_, f) if r_)}
    return out


def official_xi(bs, fx):
    """مصادر متعددة بالترتيب: API الدوري الرسمي، 365Scores، ESPN، صفحة النادي الرسمية. أول واحد (بالترتيب) يرجّع تشكيلة كاملة يكسب.
    بنفحص كل المصادر في كل مرة وبنسجّل في اللوج أول مصدر رجّع التشكيلة وبعد قد إيه من الماتش، عشان نعرف مين الأسرع."""
    res = None
    first = state.setdefault("xi_first", {}).setdefault(str(fx["id"]), {})
    mins = (_kick(fx) - datetime.now(timezone.utc)).total_seconds() / 60.0
    for nm, fn in (("FK", official_xi_fk), ("365", official_xi_365), ("PL", official_xi_pl), ("ESPN", official_xi_espn), ("CLUB", official_xi_club)):
        try:
            r = fn(bs, fx)
        except Exception as e:
            log("تشكيلة رسمية (%s): %s" % (nm, e))
            r = None
        if r and len(r) == 2 and all(sum(len(rr) for rr in (r[t].get("rows") or [])) == 11 for t in r):
            if nm not in first:
                first[nm] = round(mins, 1)
                log("📡 مصدر التشكيلة %s رجّع تشكيلة كاملة قبل الماتش بـ %.1f دقيقة: %s - %s (ترتيب الظهور: %s)" % (
                    nm, mins, _tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]), ", ".join(first.keys())))
            res = r
            break                       # أول مصدر يرجّع تشكيلة كاملة يكسب فورًا: بننشر من غير ما نستنى باقي المصادر
    return res


def card_captain_cands(bs, gw, fx_all, n=8):
    """مرشحين الكابتن قبل الديدلاين: أعلى نقاط متوقعة (ep_next من FPL) بين اللاعيبة المتاحين في ماتشات الجولة."""
    playing = set()
    for f in fx_all:
        if f.get("event") == gw:
            playing.add(f["team_h"]); playing.add(f["team_a"])
    pool = []
    for e in bs["elements"]:
        if e["team"] not in playing or e.get("status") in ("i", "s", "u", "n"):
            continue
        cp = e.get("chance_of_playing_next_round")
        if cp is not None and cp < 75:
            continue
        try:
            ep = float(e.get("ep_next") or 0)
        except Exception:
            ep = 0
        if ep > 0:
            pool.append((ep, e))
    pool.sort(key=lambda x: -x[0])
    rows = [(e, "%.1f" % ep, ep) for ep, e in pool[:n]]
    if len(rows) < 4:
        return None
    return card_tops_rows(bs, "مين كابتنك؟", "مرشحين الكابتن · الجولة %d" % gw, rows, "الرقم = النقاط المتوقعة في الجولة")


_POTMW_BAD = ("nominat", "vote:", "who was", "who will", "nominee", "poll")
_POTMW_OK = ("voted", "crowned", "named", "wins ", "win ", "winner", "claims", "scoops", "takes")


def _potmw_find(bs, title):
    tl = title.lower()
    if "player of the matchweek" not in tl or any(b in tl for b in _POTMW_BAD) or not any(w in tl for w in _POTMW_OK):
        return None
    words = set(re.findall(r"[a-z\u00e0-\u017f'\-]{3,}", unicodedata.normalize("NFKC", title).lower()))
    cands = []
    for e in bs["elements"]:
        if e.get("minutes", 0) <= 0:
            continue
        keys = {" ".join(_nrm(e["web_name"])), " ".join(_nrm(e["second_name"]))} | set(_nrm(e["second_name"]))
        keys = {k for k in keys if len(k) >= 4}
        if any(k in " ".join(_nrm(title)) for k in keys):
            club = CLUB_ALIASES.get(next((t["name"] for t in bs["teams"] if t["id"] == e["team"]), ""), ("", []))[1]
            cands.append((1 if any(c in tl for c in club) else 0, e["minutes"], e))
    if not cands:
        return None
    cands.sort(key=lambda x: (-x[0], -x[1]))
    if len(cands) > 1 and cands[0][0] == cands[1][0] and cands[0][2]["second_name"] != cands[1][2]["second_name"]:
        return None                    # غامض: ما نخمنش
    return cands[0][2]


def potmw_scan(bs):
    """لاعب الأسبوع: بنقرا عناوين الصحف والفيدات (أخبار الدوري نفسه بتتحظر من سيرفرات الاستضافة). مرة واحدة لكل جولة."""
    srcs = []
    for q in ("%22Player+of+the+Matchweek%22+Premier+League", "Premier+League+Player+of+the+Matchweek+voted"):
        try:
            srcs += [("Bing", it) for it in fetch_feed("https://www.bing.com/news/search?q=%s&format=rss&setlang=en-GB" % q)]
        except Exception:
            pass
    try:
        srcs += _league_pool()
    except Exception:
        pass
    if time.time() >= max(_gn_cool[0], _feed_host_cool.get("news.google.com", 0)):
        try:
            srcs += [("Google", it) for it in fetch_feed(_GN % "%22Player+of+the+Matchweek%22+Premier+League+when:2d")]
        except Exception:
            pass
    for _n, it in srcs:
        if it.get("pub") and time.time() - it["pub"] > 3 * 86400:
            continue
        el = _potmw_find(bs, it["title"])
        if el:
            m = re.search(r"(?i)match\s*week\s*(\d+)|\bMW\s*(\d+)", it["title"] + " " + (it.get("desc") or ""))
            return el, (int(m.group(1) or m.group(2)) if m else None)
    return None


def card_potmw(bs, el, gw):
    from PIL import ImageDraw
    W, H = 1080, 1240
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), "لاعب الأسبوع", "b", 58, C_GREEN, "mm")
    _t(d, (540, 130), "الجولة %d · جائزة الدوري الإنجليزي" % gw, "r", 30, C_MUTE, "mm")
    img = _panel(img, (60, 175, 1020, 1150), outline=C_GOLD, radius=40)
    d = ImageDraw.Draw(img)
    ph = _photo(str(el["code"]), (520, 660))
    if ph:
        _paste(img, ph, (540, 520), "mm")
    else:
        _t(d, (540, 520), (_name_ar(el).strip() or "؟")[0], "b", 300, C_WHITE, "mm")
    d = ImageDraw.Draw(img)
    nm = _name_ar(el)
    _t(d, (540, 900), nm, "b", _fit(nm, "b", 70, 860, 40), C_GOLD, "mm")
    tm = _tn(bs, el["team"])
    _t(d, (540, 975), tm, "r", 38, C_WHITE, "mm")
    try:
        b = _badge(next(t["code"] for t in bs["teams"] if t["id"] == el["team"]), 72)
        if b:
            _paste(img, b, (540, 1060), "mm")
    except Exception:
        pass
    # أرقام الجولة من FPL لو متاحة
    try:
        sm = http_get_json(FPL + "element-summary/%d/" % el["id"], tries=1) or {}
        hs = [h for h in sm.get("history", []) if h.get("round") == gw]
        if hs:
            g_ = sum(h.get("goals_scored", 0) for h in hs); a_ = sum(h.get("assists", 0) for h in hs); pt = sum(h.get("total_points", 0) for h in hs)
            bits = []
            if g_:
                bits.append("%d جول" % g_ if g_ == 1 else "%d أهداف" % g_)
            if a_:
                bits.append("%d أسيست" % a_)
            bits.append("%d نقطة فانتازي" % pt)
            _t(d, (540, 1125), " · ".join(bits), "b", 30, C_GREEN, "mm")
    except Exception as e:
        log("لاعب الأسبوع (أرقام): %s" % e)
    return _png(img)


MIN_GW = 13   # أول جولة بتنزل منها حاجات؛ أي حاجة للجولة 12 وأقدم متتجاهلش


def recap_boot(bs):
    """أول تشغيل بعد التحديث: كل ريكاب لجولة خلصت بيتعلّم "نزل"، فمفيش قديم ينزل أبدًا. بعدها كل ريكاب مرة واحدة بس.
    العلامة بتتحفظ في الجيست. (لو الحالة اتمسحت من غير جيست، التعليم بيتعمل تاني: الأسلم إنه يفوّت مش يكرر.)"""
    if state.get("recap_boot") or not bs or not bs.get("events"):
        return
    now_ = time.time()
    fin = [e["id"] for e in bs["events"] if e.get("finished")]
    pd_ = state.setdefault("potmw_done", {})
    td_ = state.setdefault("tops_done", {})
    mc_ = state.setdefault("mc_done", {})
    fs_ = state.setdefault("fx_sched", {"done": {}, "posts": [], "boot": False})
    for g in fin:
        pd_.setdefault(str(g), now_)
        td_.setdefault(str(g), now_)
        for k_ in ("c:%d" % g, "bm:%d" % g, "sl:%d" % g, "t:%d" % g):
            mc_.setdefault(k_, now_)
        for key, kind, _o, _c, _f, _cap in FX_PLAN:
            if kind == "post":
                fs_["done"].setdefault("%d:%s" % (g + 1, key), now_)
    state["recap_boot"] = now_
    save_state()
    remote_backup(force=True)


def poll_potmw(bs):
    recap_boot(bs)
    """كل 15 دقيقة بيدور على إعلان لاعب الأسبوع، وينزل كارت واحد لكل جولة."""
    if _mute["on"] or time.time() - state.get("potmw_last", 0) < 900:
        return
    state["potmw_last"] = time.time()
    done = state.setdefault("potmw_done", {})
    for _g in range(0, MIN_GW):                  # كل اللي قبل الجولة 13 متعلّم كمنزّل: مفيش قديم
        done.setdefault(str(_g), 0)
    last_fin = max([e["id"] for e in bs["events"] if e.get("finished")] or [0])
    if not last_fin:
        return
    r = potmw_scan(bs)
    if not r:
        return
    el, mw = r
    gw = mw or last_fin
    if gw < MIN_GW or str(gw) in done or gw > last_fin + 1:
        return
    done[str(gw)] = time.time()
    save_state()
    remote_backup(force=True)          # يتسجل في الجيست قبل الإرسال
    send_card_png(card_potmw(bs, el, gw), "🏅 لاعب الأسبوع · الجولة %d" % gw)
    log("🏅 لاعب الأسبوع: %s (الجولة %d)" % (el["web_name"], gw))


def card_official_v(bs, fx, official):
    """التشكيلة الرسمية: الفريقين فوق بعض (البيت فوق، الضيف تحت)، الجون عند الطرف، الهجوم ناحية النص."""
    from PIL import ImageDraw, Image as _I
    W, H = 1080, 1620
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 62), "التشكيلة الرسمية", "b", 52, C_GREEN, "mm")
    _t(d, (540, 118), "%s VS %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])), "r", 30, C_MUTE, "mm")
    teams = {t["id"]: t for t in bs["teams"]}
    _el = {e["id"]: e for e in bs["elements"]}
    R = 36
    for side, tid in enumerate((fx["team_h"], fx["team_a"])):
        y0 = 150 + side * 700
        y1 = y0 + 680
        img = _panel(img, (16, y0, W - 16, y1), outline=C_GREEN, radius=30)
        try:
            bg = _badge(teams[tid]["code"], 420)
            if bg:
                bg = bg.copy()
                bg.putalpha(bg.split()[-1].point(lambda v: int(v * 0.12)))
                img.alpha_composite(bg, (int(W / 2 - bg.width / 2), int((y0 + y1) / 2 - bg.height / 2)))
        except Exception as e:
            log("خلفية الشعار: %s" % e)
        d = ImageDraw.Draw(img)
        rows = [[_el[i] for i in rr if i in _el] for rr in official[tid]["rows"]]       # الهجوم أول، الجون آخر
        rows = [r for r in rows if r]
        form = "-".join(re.findall(r"\d", str(official[tid]["form"])))
        _t(d, (W - 50, y0 + 38), _tn(bs, tid), "b", 38, C_GOLD, "rm")
        _t(d, (50, y0 + 38), form, "b", 30, C_WHITE, "lm")
        n = len(rows)
        top, bot = y0 + 100, y1 - 70
        for ri, row in enumerate(rows):
            # البيت: الجون فوق والهجوم تحت. الضيف: العكس
            k_ = (n - 1 - ri) if side == 0 else ri
            y = top + (bot - top) * k_ / max(1, n - 1)
            k = len(row)
            for ci, e in enumerate(row):
                x = 40 + (W - 80) * (ci + 0.5) / k
                disk = _I.new("RGBA", (2 * R, 2 * R), (45, 20, 75, 255))
                ph = _photo(str(e["code"]), (2 * R - 6, 2 * R + 8))
                nm = _name_ar(e)
                if ph:
                    disk.alpha_composite(ph, (R - ph.width // 2, 2 * R - 4 - ph.height if ph.height < 2 * R else 2))
                else:
                    _t(ImageDraw.Draw(disk), (R, R), (nm.strip() or "؟")[0], "b", 36, C_WHITE, "mm")
                mask = _I.new("L", (2 * R, 2 * R), 0)
                ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
                img.paste(disk, (int(x - R), int(y - R)), mask)
                d = ImageDraw.Draw(img)
                d.ellipse((x - R, y - R, x + R, y + R), outline=C_GREEN, width=6)
                _t(d, (x, y + R + 22), nm, "b", _fit(nm, "b", 24, int((W - 80) / max(k, 4)) - 6, 14), C_WHITE, "mm")
    _t(d, (540, H - 40), "التشكيلة الأساسية المعلنة", "b", 28, C_GREEN, "mm")
    return _png(img)


def card_predicted(bs, fx, fx_all, official=None):
    """فريقين جنب بعض على صورة واحدة: تشكيلة على الملعب، صور لاعيبة، حلقة ملونة + نسبة البدء، شعار النادي باهت في الخلفية."""
    from PIL import ImageDraw, Image as _I
    W, H = 1080, 1180
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 62), "التشكيلة الرسمية" if official else "التشكيلة المتوقعة", "b", 52, C_GREEN, "mm")
    _t(d, (540, 118), "%s VS %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])), "r", 30, C_MUTE, "mm")
    teams = {t["id"]: t for t in bs["teams"]}
    ctx = _news_ctx(bs, [fx["team_h"], fx["team_a"]])
    try:
        info = None if official else consensus_info(bs, fx)
    except Exception as e:
        log("إجماع المصادر فشل: %s" % e)
        info = None
    img = _panel(img, (16, 150, 1064, H - 110), outline=C_GREEN, radius=30)
    R = 33
    for side, tid in enumerate((fx["team_h"], fx["team_a"])):
        x0 = 1064 - 16 - 524 * (side + 1) - 0 if side == 0 else 16
        x0 = 540 if side == 0 else 16          # البيت يمين، الضيف شمال
        x1 = x0 + 524
        try:
            bg = _badge(teams[tid]["code"], 380)
            if bg:
                bg = bg.copy()
                a_ = bg.split()[-1].point(lambda v: int(v * 0.13))
                bg.putalpha(a_)
                img.alpha_composite(bg, (int((x0 + x1) / 2 - bg.width / 2), int(560 - bg.height / 2))) if img.mode == "RGBA" else img.paste(bg, (int((x0 + x1) / 2 - bg.width / 2), int(560 - bg.height / 2)), bg)
        except Exception as e:
            log("خلفية الشعار: %s" % e)
        d = ImageDraw.Draw(img)
        if official and tid in official:
            _el = {e["id"]: e for e in bs["elements"]}
            rows = [[(_el[i], None) for i in rr if i in _el] for rr in official[tid]["rows"]]
            rows = [r for r in rows if r]
            xi = [r for rr in rows for r in rr]
        else:
            xi = predict_xi(bs, tid, fx_all, ctx, info)
            rows = [[r for r in xi if r[0]["element_type"] == t] for t in (4, 3, 2, 1)]       # هجوم فوق، جون تحت
            rows = [r for r in rows if r]
        form = ("-".join(re.findall(r"\d", str(official[tid]["form"]))) if official and tid in official else "-".join(str(sum(1 for r in xi if r[0]["element_type"] == t_)) for t_ in (2, 3, 4)))
        _t(d, ((x0 + x1) / 2, 185), _tn(bs, tid), "b", 34, C_GOLD, "mm")
        _t(d, ((x0 + x1) / 2, 222), form, "b", 26, C_WHITE, "mm")
        n = len(rows)
        for ri, row in enumerate(rows):
            y = 300 + (880 - 300) * ri / max(1, n - 1) if n > 1 else 600
            k = len(row)
            for ci, (e, pr) in enumerate(row):
                x = x0 + 524 * (ci + 0.5) / k
                col = _band_col(pr) if pr is not None else C_GREEN
                disk = _I.new("RGBA", (2 * R, 2 * R), (45, 20, 75, 255))
                ph = _photo(str(e["code"]), (2 * R - 6, 2 * R + 8))
                if ph:
                    disk.alpha_composite(ph, (R - ph.width // 2, 2 * R - 4 - ph.height if ph.height < 2 * R else 2))
                else:
                    _dd = ImageDraw.Draw(disk)
                    _t(_dd, (R, R), (_name_ar(e).strip() or "؟")[0], "b", 34, C_WHITE, "mm")
                mask = _I.new("L", (2 * R, 2 * R), 0)
                ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
                img.paste(disk, (int(x - R), int(y - R)), mask)
                d = ImageDraw.Draw(img)
                d.ellipse((x - R, y - R, x + R, y + R), outline=col, width=6)
                if pr is not None:
                    d.rounded_rectangle((x - 24, y + R - 11, x + 24, y + R + 11), radius=11, fill=col)
                if pr is not None:
                    _t(d, (x, y + R), "%d%%" % pr, "b", 19, (25, 10, 45), "mm")

                nm = _name_ar(e)
                _t(d, (x, y + R + 30), nm, "b", _fit(nm, "b", 22, int(524 / max(k, 4)) - 6, 13), C_WHITE, "mm")
    if official:
        _t(d, (540, H - 60), "التشكيلة الأساسية المعلنة", "b", 28, C_GREEN, "mm")
    else:
        x = 1040
        for lo, col, lab in _BAND:
            d.ellipse((x - 16, H - 82, x, H - 66), fill=col)
            _t(d, (x - 24, H - 74), lab, "r", 22, C_WHITE, "rm")
            x -= 250
        _t(d, (540, H - 32), "النسبة = احتمال البدء أساسي · توقع مش رسمي", "r", 21, C_MUTE, "mm")
    return _png(img)


_pred_lock = threading.Lock()


def lineup_claim(kind, fid):
    """حجز بوست التشكيلة لماتش واحد (المفتاح رقم الماتش بس، مش المحتوى). kind: pred_done أو off_done.
    1) قفل ذرّي جوه البرنامج. 2) بيقرا الجيست الأول: لو نسخة تانية (وقت الديبلوي) حجزته قبل كده بيرفض.
    3) بيرفع الحجز للجيست قبل الإرسال. المتوقعة ما بتنزلش لو الرسمية نزلت."""
    key = str(fid)
    with _pred_lock:
        d = state.setdefault(kind, {})
        if key in d:
            return False
        if kind == "pred_done" and key in state.get("off_done", {}):
            return False
        try:
            rs = remote_restore()
        except Exception:
            rs = None
        if rs:
            if key in (rs.get(kind) or {}) or (kind == "pred_done" and key in (rs.get("off_done") or {})):
                d[key] = (rs.get(kind) or {}).get(key) or time.time()
                return False
        d[key] = time.time()
        try:
            save_state()
            remote_backup(force=True)
        except Exception as e:
            log("حفظ التشكيلة: %s" % e)
    return True


def pred_claim(fid):
    return lineup_claim("pred_done", fid)


def card_pred_poster(bs, fx, fx_all, official=None):
    """بوستر لكل ماتش. الرسمية (كريم 5 ديسمبر): ملعبين جنب بعض، فريق لكل ملعب والجون ظاهر في الآخر، من غير بانل غايبين ولا أسماء مصابين.
    المتوقعة: ملعب بالتشكيلتين (صور وأسماء) + عمود جانبي بالمشكوك فيهم ⚠️ والغايبين ❌."""
    from PIL import ImageDraw, Image as _I
    W, H = 1180, 1480
    PW = 790                                  # عرض الملعب
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    _t(d, (W // 2, 54), "التشكيلة الرسمية" if official else "التشكيلة المتوقعة", "b", 50, C_GREEN, "mm")
    _t(d, (W // 2, 108), "%s × %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])), "r", 30, C_MUTE, "mm")
    if official:
        img = _panel(img, (16, 140, W // 2 - 8, H - 70), outline=C_GREEN, radius=30)
        img = _panel(img, (W // 2 + 8, 140, W - 16, H - 70), outline=C_GREEN, radius=30)
        d = ImageDraw.Draw(img)
        _elm = {e["id"]: e for e in bs["elements"]}
        R = 34

        def odisk(x, y, e):
            nonlocal img, d
            disk = _I.new("RGBA", (2 * R, 2 * R), (45, 20, 75, 255))
            ph = _photo(str(e["code"]), (2 * R - 6, 2 * R + 8))
            if ph:
                disk.alpha_composite(ph, (R - ph.width // 2, 2 * R - 4 - ph.height if ph.height < 2 * R else 2))
            else:
                _t(ImageDraw.Draw(disk), (R, R), (_name_ar(e).strip() or "؟")[0], "b", 34, C_WHITE, "mm")
            mask = _I.new("L", (2 * R, 2 * R), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
            img.paste(disk, (int(x - R), int(y - R)), mask)
            d = ImageDraw.Draw(img)
            d.ellipse((x - R, y - R, x + R, y + R), outline=C_GREEN, width=6)
        for side, tid in enumerate((fx["team_h"], fx["team_a"])):
            if tid not in official:
                continue
            x0 = 16 + side * (W // 2)
            hw = W // 2 - 32
            orow = [[(_elm[i], None) for i in rr if i in _elm] for rr in official[tid]["rows"]]   # الهجوم أول، الجون آخر
            orow = [r for r in orow if r]
            form = "-".join(re.findall(r"\d", str(official[tid]["form"])))
            _t(d, (x0 + hw - 24, 186), _tn(bs, tid), "b", 34, C_GOLD, "rm")
            _t(d, (x0 + 24, 186), form, "b", 28, C_WHITE, "lm")
            n = len(orow)
            top, bot = 300, H - 230
            for ri, row in enumerate(orow):
                y = top + (bot - top) * ri / max(1, n - 1)
                k = len(row)
                for ci, (e, _pr) in enumerate(row):
                    x = x0 + hw * (ci + 0.5) / k
                    odisk(x, y, e)
                    nm = _name_ar(e)
                    _t(d, (x, y + R + 22), nm, "b", _fit(nm, "b", 23, int(hw / max(k, 4)) - 6, 13), C_WHITE, "mm")
        return _png(img)
    img = _panel(img, (16, 140, PW + 16, H - 70), outline=C_GREEN, radius=30)
    img = _panel(img, (PW + 32, 140, W - 16, H - 70), outline=C_MUTE, radius=30)
    d = ImageDraw.Draw(img)
    ctx = _news_ctx(bs, [fx["team_h"], fx["team_a"]])
    try:
        info = consensus_info(bs, fx)
    except Exception:
        info = None
    R = 34

    def disk_at(x, y, e, col):
        nonlocal img, d
        disk = _I.new("RGBA", (2 * R, 2 * R), (45, 20, 75, 255))
        ph = _photo(str(e["code"]), (2 * R - 6, 2 * R + 8))
        if ph:
            disk.alpha_composite(ph, (R - ph.width // 2, 2 * R - 4 - ph.height if ph.height < 2 * R else 2))
        else:
            _t(ImageDraw.Draw(disk), (R, R), (_name_ar(e).strip() or "؟")[0], "b", 34, C_WHITE, "mm")
        mask = _I.new("L", (2 * R, 2 * R), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
        img.paste(disk, (int(x - R), int(y - R)), mask)
        d = ImageDraw.Draw(img)
        d.ellipse((x - R, y - R, x + R, y + R), outline=col, width=6)

    side_info = []
    for side, tid in enumerate((fx["team_h"], fx["team_a"])):
        y0 = 150 + side * 640
        if official and tid in official:
            _elm = {e["id"]: e for e in bs["elements"]}
            orow = [[(_elm[i], None) for i in rr if i in _elm] for rr in official[tid]["rows"]]       # الهجوم أول
            orow = [r for r in orow if r]
            xi = [r for rr in orow for r in rr]
            rows = list(reversed(orow)) if side == 0 else orow
            form = "-".join(re.findall(r"\d", str(official[tid]["form"])))
        else:
            xi = predict_xi(bs, tid, fx_all, ctx, info)
            order = (1, 2, 3, 4) if side == 0 else (4, 3, 2, 1)       # البيت: الجون فوق. الضيف: الجون تحت
            rows = [[r for r in xi if r[0]["element_type"] == t] for t in order]
            rows = [r for r in rows if r]
            form = "-".join(str(sum(1 for r in xi if r[0]["element_type"] == t_)) for t_ in (2, 3, 4))
        _t(d, (PW + 16 - 34, y0 + 28), _tn(bs, tid), "b", 34, C_GOLD, "rm")
        _t(d, (46, y0 + 28), form, "b", 28, C_WHITE, "lm")
        n = len(rows)
        top, bot = y0 + 100, y0 + 515
        for ri, row in enumerate(rows):
            y = top + (bot - top) * ri / max(1, n - 1)
            k = len(row)
            for ci, (e, pr) in enumerate(row):
                x = 16 + PW * (ci + 0.5) / k
                col = (255, 200, 60) if (pr is not None and pr < 60) else C_GREEN
                disk_at(x, y, e, col)
                nm = _name_ar(e)
                _t(d, (x, y + R + 22), nm, "b", _fit(nm, "b", 23, int(PW / max(k, 4)) - 6, 13), C_WHITE, "mm")
        xid = {e["id"] for e, _p in xi}
        dbt = [e for e, p in xi if p is not None and p < 60]
        out = [e for e in bs["elements"] if e["team"] == tid and e.get("status") in ("i", "s", "u") and e["id"] not in xid
               and float(e.get("selected_by_percent") or 0) >= 1.0]
        out.sort(key=lambda e: -float(e.get("selected_by_percent") or 0))
        side_info.append((tid, dbt[:5], out[:6]))
    # العمود الجانبي
    sx0, sx1 = PW + 48, W - 32
    y = 175
    for tid, dbt, out in side_info:
        _t(d, ((sx0 + sx1) // 2, y), _tn(bs, tid), "b", 32, C_GOLD, "mm")
        y += 52
        if not dbt and not out:
            _t(d, ((sx0 + sx1) // 2, y), "مفيش غايبين معروفين", "r", 22, C_MUTE, "mm")
            y += 40
        for lst, col, mark_, lab in ((dbt, (255, 200, 60), "!", "مشكوك"), (out, (235, 60, 60), "✕", "غايب")):
            for e in lst:
                r2 = 26
                cx, cy = sx1 - 14 - r2, y + r2
                disk = _I.new("RGBA", (2 * r2, 2 * r2), (45, 20, 75, 255))
                ph = _photo(str(e["code"]), (2 * r2 - 4, 2 * r2 + 6))
                if ph:
                    disk.alpha_composite(ph, (r2 - ph.width // 2, 2 * r2 - 3 - ph.height if ph.height < 2 * r2 else 2))
                mask = _I.new("L", (2 * r2, 2 * r2), 0)
                ImageDraw.Draw(mask).ellipse((0, 0, 2 * r2 - 1, 2 * r2 - 1), fill=255)
                img.paste(disk, (int(cx - r2), int(cy - r2)), mask)
                d = ImageDraw.Draw(img)
                d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), outline=col, width=5)
                d.ellipse((cx - r2 - 4, cy + r2 - 20, cx - r2 + 18, cy + r2 + 2), fill=col)
                if mark_ == "✕":
                    _bx, _by = cx - r2 + 7, cy + r2 - 9
                    d.line((_bx - 5, _by - 5, _bx + 5, _by + 5), fill=(255, 255, 255), width=3)
                    d.line((_bx - 5, _by + 5, _bx + 5, _by - 5), fill=(255, 255, 255), width=3)
                else:
                    _t(d, (cx - r2 + 7, cy + r2 - 9), mark_, "b", 18, (25, 10, 45), "mm")
                nm = _name_ar(e)
                _t(d, (cx - r2 - 12, cy - 9), nm, "b", _fit(nm, "b", 24, sx1 - sx0 - 2 * r2 - 30, 14), C_WHITE, "rm")
                _t(d, (cx - r2 - 12, cy + 15), lab + (" · مش هيلعب" if lab == "غايب" else " · احتمال"), "r", 17, col, "rm")
                y += 2 * r2 + 12
        y += 30
    _t(d, (W // 2, H - 36), "التشكيلة الأساسية المعلنة" if official else "توقع مش رسمي · الدايرة الصفرا = مشكوك في بدايته", "r", 22, C_MUTE, "mm")
    return _png(img)


def post_predicted(bs, fx, fx_all, official=None):
    cap = ("✅ التشكيلة الرسمية" if official else "📋 التشكيلة المتوقعة") + " · %s × %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]))
    try:
        png = card_pred_poster(bs, fx, fx_all, official)
        res = send_card_png(png, cap)
        if res and res.get("ok"):
            return res
    except Exception as e:
        log("بوستر المتوقعة فشل، نص: %s" % e)
    return send(lineup_text(bs, fx, fx_all, official))


_TEAM_ACCENT = {"ARS": (240, 80, 90), "AVL": (150, 195, 230), "BOU": (235, 90, 100), "BRE": (240, 80, 90),
                "BHA": (90, 155, 245), "CHE": (100, 150, 245), "CRY": (225, 70, 85), "EVE": (95, 140, 235),
                "FUL": (230, 230, 235), "IPS": (110, 160, 240), "LEE": (240, 205, 70), "LIV": (240, 85, 100),
                "MCI": (130, 190, 240), "MUN": (240, 70, 85), "NEW": (215, 215, 220), "NFO": (240, 90, 105),
                "SUN": (245, 90, 105), "TOT": (150, 170, 240), "COV": (110, 190, 240), "HUL": (255, 200, 60),
                "WOL": (240, 180, 50), "WHU": (130, 190, 230), "BUR": (120, 200, 235), "SHU": (235, 60, 70)}


def _pred_col(p):
    """لون حلقة اللاعب حسب نسبة مشاركته المتوقعة."""
    if p >= 85:
        return (0, 205, 115)
    if p >= 60:
        return (155, 220, 60)
    if p >= 40:
        return (255, 170, 45)
    return (235, 60, 60)


def card_pred_duo(bs, gw, fx, xh, xa):
    """كارت متوقعة واحد لكل ماتش (كريم 5 ديسمبر): ملعبين جنب بعض، فريق لكل ملعب والجون ظاهر في الآخر، صورة واسم ونسبة البدء المتوقعة. من غير تكديس ولا صورتين."""
    from PIL import ImageDraw, Image as _I
    W, H = 1180, 1480
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    ttl = "التشكيلة المتوقعة · الجولة %d" % gw
    _t(d, (W // 2, 54), ttl, "b", 50, C_GREEN, "mm")
    days = ["الإثنين", "التلات", "الأربع", "الخميس", "الجمعة", "السبت", "الحد"]
    ko = datetime.fromisoformat(fx["kickoff_time"].replace("Z", "+00:00")).astimezone(CAIRO)
    _t(d, (W // 2, 108), "%s × %s · %s %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]), days[ko.weekday()], ko.strftime("%I:%M %p").replace("AM", "ص").replace("PM", "م")), "r", 30, C_MUTE, "mm")
    img = _panel(img, (16, 140, W // 2 - 8, H - 130), outline=C_GREEN, radius=30)
    img = _panel(img, (W // 2 + 8, 140, W - 16, H - 130), outline=C_GREEN, radius=30)
    d = ImageDraw.Draw(img)
    R = 34

    def odisk(x, y, e, col):
        nonlocal img, d
        disk = _I.new("RGBA", (2 * R, 2 * R), (45, 20, 75, 255))
        ph = _photo(str(e["code"]), (2 * R - 6, 2 * R + 8))
        if ph:
            disk.alpha_composite(ph, (R - ph.width // 2, 2 * R - 4 - ph.height if ph.height < 2 * R else 2))
        else:
            _t(ImageDraw.Draw(disk), (R, R), (_name_ar(e).strip() or "؟")[0], "b", 34, C_WHITE, "mm")
        mask = _I.new("L", (2 * R, 2 * R), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
        img.paste(disk, (int(x - R), int(y - R)), mask)
        d = ImageDraw.Draw(img)
        d.ellipse((x - R, y - R, x + R, y + R), outline=col, width=6)

    def band(p):
        for th_, col, _lab in _BAND:
            if p >= th_:
                return col
        return _BAND[-1][1]

    for side, (tid, xi) in enumerate(((fx["team_h"], xh), (fx["team_a"], xa))):
        x0 = 16 + side * (W // 2)
        hw = W // 2 - 32
        cnt = {t_: sum(1 for e, _p in xi if e["element_type"] == t_) for t_ in (2, 3, 4)}
        _t(d, (x0 + hw - 24, 186), _tn(bs, tid), "b", 34, C_GOLD, "rm")
        _t(d, (x0 + 24, 186), "%d-%d-%d" % (cnt[2], cnt[3], cnt[4]), "b", 28, C_WHITE, "lm")
        rows = [[r for r in xi if r[0]["element_type"] == t] for t in (4, 3, 2, 1)]   # الهجوم أول، الجون آخر
        rows = [r for r in rows if r]
        n = len(rows)
        top, bot = 300, H - 320
        for ri, row in enumerate(rows):
            y = top + (bot - top) * ri / max(1, n - 1)
            k = len(row)
            for ci, (e, p) in enumerate(row):
                x = x0 + hw * (ci + 0.5) / k
                odisk(x, y, e, band(p))
                nm = _name_ar(e)
                _t(d, (x, y + R + 22), nm, "b", _fit(nm, "b", 23, int(hw / max(k, 4)) - 6, 13), C_WHITE, "mm")
                _t(d, (x, y + R + 48), "%d%%" % p, "b", 20, band(p), "mm")
    x = W - 60
    for _th, col, lab in _BAND:
        d.ellipse((x - 14, H - 100, x + 2, H - 84), fill=col)
        _t(d, (x - 24, H - 92), lab, "r", 22, C_WHITE, "rm")
        x -= 260
    _t(d, (W // 2, H - 40), "النسبة تقديرية · التشكيلة الرسمية بتنزل قبل الماتش بحوالي ساعة", "r", 22, C_MUTE, "mm")
    return _png(img)


def send_card_pair(png1, png2, caption, chat=None):
    """ألبوم صورتين (كارت الفريقين مع بعض) في رسالة واحدة."""
    target = chat if chat is not None else bound_chat()
    if not target or not png1 or not png2:
        return None
    if _muted_send("sendMediaGroup"):
        log("🔇 كتم بعد التشغيل (sendMediaGroup): %s" % caption[:60].replace("\n", " "))
        return {"ok": True, "result": [{"message_id": 0}]}
    _fp = "i:" + hashlib.sha1(png1 + png2).hexdigest()
    if _fp_seen(_fp):
        log("♻️ ألبوم متكرر اتتجاب: " + caption.split("\n")[0][:60])
        return {"ok": True, "result": [{"message_id": 0}]}
    import uuid
    b = uuid.uuid4().hex
    media = json.dumps([{"type": "photo", "media": "attach://p1", "caption": caption[:1000]},
                        {"type": "photo", "media": "attach://p2"}])
    out = b""
    for k, v in (("chat_id", target), ("media", media)):
        out += ("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode("utf-8")
    for name, data in (("p1", png1), ("p2", png2)):
        out += ("--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s.png\"\r\nContent-Type: image/png\r\n\r\n" % (b, name, name)).encode()
        out += data + b"\r\n"
    out += ("--%s--\r\n" % b).encode()
    req = urllib.request.Request(TG.format(BOT_TOKEN, "sendMediaGroup"), data=out, headers={"Content-Type": "multipart/form-data; boundary=" + b})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        eb = e.read().decode("utf-8", "replace")
        log("ألبوم المتوقعة %s: %s" % (e.code, eb[:200]))
        try:
            return json.loads(eb)
        except Exception:
            return None
    except Exception as e:
        log("ألبوم المتوقعة: %s" % e)
        return None


def card_pred_pitch_team(bs, gw, fx, tid, xi):
    """كارت ملعب لفريق واحد بالتشكيلة المتوقعة (قرار كريم 4 ديسمبر): صورة كل لاعب واسمه وتحته نسبة مشاركته المتوقعة، وحلقة ملونة حسب النسبة. النسبة من بدايات اللاعب وفرصة اللعب الرسمية، متظبوطة بالمؤتمرات (الغايب يتستبعد، المشكوك بينقص) والتسريبات."""
    from PIL import ImageDraw, Image as _I
    teams_by_id = {t["id"]: t for t in bs["teams"]}
    t = teams_by_id[tid]
    opp = teams_by_id[fx["team_a"] if tid == fx["team_h"] else fx["team_h"]]
    pst, _reps = _news_ctx(bs, [tid])
    W = 1080
    pitch_top, pitch_h = 215, 960
    H = pitch_top + pitch_h + 175
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    ttl = "التشكيلة المتوقعة · الجولة %d" % gw
    _t(d, (W // 2, 52), ttl, "b", _fit(ttl, "b", 42, 860, 26), C_GOLD, "mm")
    acc = _TEAM_ACCENT.get(t.get("short_name", ""), C_GOLD)
    nm = _tn(bs, tid)
    days = ["الإثنين", "التلات", "الأربع", "الخميس", "الجمعة", "السبت", "الحد"]
    ko = datetime.fromisoformat(fx["kickoff_time"].replace("Z", "+00:00")).astimezone(CAIRO)
    sub = "× %s · %s %s" % (_tn(bs, opp["id"]), days[ko.weekday()], ko.strftime("%I:%M %p").replace("AM", "ص").replace("PM", "م"))
    sub2 = "غالبًا التشكيلة الأقرب · ممكن تتغير"
    b = _badge(t["code"], 52)
    nw = _w(nm, "b", 34)
    _t(d, (W // 2 + 24, 106), nm, "b", 34, acc, "mm")
    if b:
        _paste(img, b, (int(W // 2 - 24 - nw // 2 - 30), 106), "mm")
        d = ImageDraw.Draw(img)
    _t(d, (W // 2, 150), sub, "b", _fit(sub, "b", 25, W - 220, 16), C_WHITE, "mm")
    _t(d, (W // 2, 184), sub2, "r", _fit(sub2, "r", 22, W - 220, 15), C_MUTE, "mm")
    # أرضية الملعب
    px0, px1 = 40, W - 40
    py0, py1 = pitch_top, pitch_top + pitch_h
    ov = _I.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    stripe = pitch_h // 8
    for i in range(8):
        od.rectangle((px0, py0 + i * stripe, px1, py0 + (i + 1) * stripe), fill=(16, 88, 50, 255) if i % 2 == 0 else (13, 74, 42, 255))
    img = _I.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    lc = (255, 255, 255, 210)
    d.rectangle((px0 + 14, py0 + 14, px1 - 14, py1 - 14), outline=lc, width=4)
    d.line((px0 + 14, (py0 + py1) // 2, px1 - 14, (py0 + py1) // 2), fill=lc, width=4)
    d.ellipse((W // 2 - 110, (py0 + py1) // 2 - 110, W // 2 + 110, (py0 + py1) // 2 + 110), outline=lc, width=4)
    bw, bh, sw, sh = 430, 145, 190, 58
    d.rectangle((W // 2 - bw // 2, py0 + 14, W // 2 + bw // 2, py0 + 14 + bh), outline=lc, width=4)
    d.rectangle((W // 2 - sw // 2, py0 + 14, W // 2 + sw // 2, py0 + 14 + sh), outline=lc, width=4)
    d.rectangle((W // 2 - bw // 2, py1 - 14 - bh, W // 2 + bw // 2, py1 - 14), outline=lc, width=4)
    d.rectangle((W // 2 - sw // 2, py1 - 14 - sh, W // 2 + sw // 2, py1 - 14), outline=lc, width=4)
    R = 54

    def disk_at(x, y, e, p):
        nonlocal img, d
        col = _pred_col(p)
        disk = _I.new("RGBA", (2 * R, 2 * R), (20, 50, 35, 255))
        ph = _photo(str(e["code"]), (2 * R - 6, 2 * R + 8))
        if ph:
            disk.alpha_composite(ph, (R - ph.width // 2, 2 * R - 4 - ph.height if ph.height < 2 * R else 2))
        else:
            _t(ImageDraw.Draw(disk), (R, R), (_name_ar(e).strip() or "؟")[0], "b", 40, C_WHITE, "mm")
        mask = _I.new("L", (2 * R, 2 * R), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
        img.paste(disk, (int(x - R), int(y - R)), mask)
        d = ImageDraw.Draw(img)
        d.ellipse((x - R, y - R, x + R, y + R), outline=col, width=8)
        n_ = _name_ar(e)
        _t(d, (x, y + R + 17), n_, "b", _fit(n_, "b", 23, 150, 14), C_WHITE, "mm")
        _t(d, (x, y + R + 44), "%d%%" % p, "b", 22, col, "mm")

    rows = [[(e, p) for e, p in xi if e["element_type"] == typ] for typ in (4, 3, 2, 1)]   # الهجوم فوق، الجون تحت
    rows = [r for r in rows if r]
    n = len(rows)
    for ri, row in enumerate(rows):
        yy = py0 + 130 + (pitch_h - 340) * ri / max(1, n - 1)
        k_ = len(row)
        for ci, (e, p) in enumerate(row):
            xx = px0 + 80 + (px1 - px0 - 160) * (ci + 0.5) / k_
            disk_at(xx, yy, e, p)
    # الغايبين (مش في التوقع) + المفتاح اللوني
    yb = py1 + 36
    xid = {e["id"] for e, _p in xi}
    outs = [e for e in bs["elements"] if e["team"] == tid and e["id"] not in xid
            and (pst.get(e["id"]) == "out" or (e.get("status") in ("i", "s", "u") and float(e.get("selected_by_percent") or 0) >= 1.0))]
    outs.sort(key=lambda e: -float(e.get("selected_by_percent") or 0))
    if outs:
        txt = "غايب: " + "، ".join(_name_ar(e) for e in outs[:6])
        _t(d, (W // 2, yb), txt, "r", _fit(txt, "r", 24, W - 140, 15), (235, 90, 90), "mm")
    else:
        _t(d, (W // 2, yb), "مفيش غايبين معروفين", "r", 22, C_MUTE, "mm")
    labs = [(85, "+85"), (60, "60-84"), (40, "40-59"), (0, "أقل")]
    tot = sum(22 + _w(lab, "r", 20) + 36 for _lo, lab in labs) - 36
    lx = W // 2 - tot // 2
    for lo, lab in labs:
        c_ = _pred_col(lo)
        d.ellipse((lx, yb + 38, lx + 16, yb + 54), fill=c_)
        _t(d, (lx + 22, yb + 46), lab, "r", 20, c_, "lm")
        lx += 22 + _w(lab, "r", 20) + 36
    _t(d, (W // 2, H - 30), "النسبة تقديرية · التشكيلة الرسمية بتنزل قبل الماتش بحوالي ساعة", "r", 21, C_MUTE, "mm")
    return _png(img)


def predxi_deadline_tick():
    """قبل الديدلاين بحوالي 2-3 ساعات: ألبوم ملعبين بالتشكيلة المتوقعة لكل ماتش (من المؤتمرات والتسريبات وبيانات FPL). كل ماتش بينزل مرة، ويتحدث مرة واحدة لو الأخبار غيّرت تشكيلته."""
    if not PREDXI or _mute["on"]:
        return
    bs = fpl_bootstrap()
    if not bs or not (CARDS and ensure_cards()):
        return
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    if not nxt or not nxt.get("deadline_time"):
        return
    if cur_gw_open(bs):
        return                      # جولة شغالة: ممنوع أي حاجة عن الجولة الجاية
    now = datetime.now(timezone.utc)
    left = (datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) - now).total_seconds() / 3600.0
    if not (PREDXI_CLOSE_H <= left <= PREDXI_OPEN_H):
        return
    gw = nxt["id"]
    st = state.setdefault("predxi", {})
    if st.get("gw") != gw:
        st.clear(); st["gw"] = gw
    if time.time() - st.get("last", 0) < PREDXI_GAP_MIN * 60:
        return
    fx_all = http_get_json(FPL + "fixtures/?event=%d" % gw) or []
    fx_all = sorted([f for f in fx_all if f.get("kickoff_time") and not f.get("finished")], key=lambda f: f["kickoff_time"])
    fxm = st.setdefault("fx", {})
    for fx in fx_all:
        fid = str(fx["id"])
        ent = fxm.get(fid, {})
        if ent.get("n", 0) >= PREDXI_MAX_POSTS:
            continue
        try:
            info_ = consensus_info(bs, fx)
        except Exception as e:
            log("مصادر التوقع الخارجية: %s" % e)
            info_ = None
        try:
            xh = predict_xi(bs, fx["team_h"], fx_all=fx_all, info=info_)
            xa = predict_xi(bs, fx["team_a"], fx_all=fx_all, info=info_)
        except Exception as e:
            log("متوقعة قبل الديدلاين: %s" % e)
            return
        if not xh or not xa:
            continue
        sig = repr(([(e["id"], p) for e, p in xh], [(e["id"], p) for e, p in xa]))
        if sig == ent.get("sig"):
            continue
        try:
            p1 = card_pred_duo(bs, gw, fx, xh, xa)
            upd = " · تحديث" if ent.get("n") else ""
            cap = "🔮 التشكيلة المتوقعة · %s × %s%s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]), upd)
            res = send_card_png(p1, cap) if p1 else None
        except Exception as e:
            log("كارت الملعب المتوقع: %s" % e)
            res = None
        if res and res.get("ok"):
            fxm[fid] = {"sig": sig, "n": ent.get("n", 0) + 1}
            st["last"] = time.time()
            _mark_sched()
            log("🔮 ألبوم المتوقعة نزل: %s × %s%s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]), upd))
        save_state()
        return


def card_scorer_gw(bs, gw):
    """كارت المرشحين للتسجيل للجولة: تقديرنا الإحصائي (بواسون من xG اللاعب في الموسم × دفاع الخصم، والمشكوك بينزل) — مش أودز مراهنات. قرار كريم 4 ديسمبر."""
    import math
    from PIL import ImageDraw, Image as _I
    fxgw = [f for f in (http_get_json(FPL + "fixtures/?event=%d" % gw) or []) if f.get("kickoff_time")]
    if not fxgw:
        return None, 0
    fx_all = http_get_json(FPL + "fixtures/") or []
    con = {}; played = {}
    for f in fx_all:
        if not f.get("finished"):
            continue
        h, a = f["team_h"], f["team_a"]
        con[h] = con.get(h, 0) + (f.get("team_a_score") or 0); played[h] = played.get(h, 0) + 1
        con[a] = con.get(a, 0) + (f.get("team_h_score") or 0); played[a] = played.get(a, 0) + 1
    if not played:
        return None, 0
    lg = sum(con.values()) / max(1, sum(played.values()))
    opp = {}; home = {}
    for f in fxgw:
        opp[f["team_h"]] = f["team_a"]; opp[f["team_a"]] = f["team_h"]
        home[f["team_h"]] = True
    teams_by_id = {t["id"]: t for t in bs["teams"]}
    cands = []
    for e in bs["elements"]:
        if e["team"] not in opp or e.get("minutes", 0) < 450:
            continue
        st = e.get("status"); ch = e.get("chance_of_playing_next_round")
        if st not in ("a", "d") or (ch is not None and ch < 75):
            continue
        xg90 = float(e.get("expected_goals") or 0) / e["minutes"] * 90
        if xg90 < 0.15:
            continue
        o = opp[e["team"]]
        lam = xg90 * (con.get(o, 0) / max(1, played.get(o, 1))) / lg * (0.75 if st == "d" else 1.0)
        cands.append((1 - math.exp(-lam), e, o))
    cands.sort(key=lambda x: -x[0])
    top = cands[:12]
    if len(top) < 6:
        return None, 0
    W = 1080; cols = 4
    rows = (len(top) + cols - 1) // cols
    cell_w, cell_h = 252, 300
    grid_top = 190
    H = grid_top + rows * cell_h + 95
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    ttl = "المرشحون للتسجيل · الجولة %d" % gw
    _t(d, (W // 2, 56), ttl, "b", _fit(ttl, "b", 44, W - 160, 28), C_GOLD, "mm")
    sub = "تقديرنا من الأهداف المتوقعة (xG) ودفاع الخصم · مش أودز مراهنات"
    _t(d, (W // 2, 106), sub, "r", _fit(sub, "r", 24, W - 160, 16), C_MUTE, "mm")
    for i, (p, e, o) in enumerate(top):
        r, c = divmod(i, cols)
        cx = (W - cols * cell_w) // 2 + c * cell_w + cell_w // 2
        cy = grid_top + r * cell_h
        ph = _photo(str(e["code"]), (cell_w - 20, cell_h - 90))
        tile = _I.new("RGBA", (cell_w - 16, cell_h - 16), (255, 255, 255, 18))
        td = ImageDraw.Draw(tile)
        td.rounded_rectangle((0, 0, cell_w - 17, cell_h - 17), radius=20, fill=(255, 255, 255, 16), outline=(255, 255, 255, 46), width=2)
        if ph:
            tile.alpha_composite(ph, ((cell_w - 16 - ph.width) // 2, cell_h - 96 - ph.height if ph.height < cell_h - 90 else 4))
        img.alpha_composite(tile, (cx - (cell_w - 16) // 2, cy))
        d = ImageDraw.Draw(img)
        acc = _TEAM_ACCENT.get(teams_by_id[e["team"]].get("short_name", ""), C_GOLD)
        nm = _name_ar(e)
        bar_y = cy + cell_h - 88
        d.rounded_rectangle((cx - (cell_w - 24) // 2, bar_y, cx + (cell_w - 24) // 2, bar_y + 72), radius=14, fill=(15, 18, 40, 235), outline=acc + (255,), width=3)
        _t(d, (cx, bar_y + 22), nm, "b", _fit(nm, "b", 24, cell_w - 50, 15), (255, 255, 255, 255), "mm")
        line = "× %s (%s) · %d%%" % (_tn(bs, o), "H" if home.get(e["team"]) else "A", round(p * 100))
        _t(d, (cx, bar_y + 52), line, "b", _fit(line, "b", 21, cell_w - 50, 14), _pred_col(round(p * 100)), "mm")
    _t(d, (W // 2, H - 34), "النسبة تقديرية إحصائية بتتجدد كل جولة", "r", 22, C_MUTE, "mm")
    return _png(img), len(top)


def scorer_deadline_tick():
    """كارت المرشحين للتسجيل (تقديرنا من xG): بينزل مرة واحدة كل جولة في نافذة ما قبل الديدلاين. ممنوع والجولة الحالية شغالة."""
    if not SCORER_GW or _mute["on"]:
        return
    bs = fpl_bootstrap()
    if not bs or not (CARDS and ensure_cards()):
        return
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    if not nxt or not nxt.get("deadline_time"):
        return
    if cur_gw_open(bs):
        return
    left = (datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds() / 3600.0
    if not (PREDXI_CLOSE_H <= left <= PREDXI_OPEN_H):
        return
    gw = nxt["id"]
    st = state.setdefault("scorer_gw", {})
    if st.get("gw") == gw and st.get("posted"):
        return
    try:
        png, n_ = card_scorer_gw(bs, gw)
    except Exception as e:
        log("كارت المرشحين للتسجيل: %s" % e)
        return
    if not png:
        return
    res = send_card_png(png, "⚽ المرشحون للتسجيل في الجولة %d · تقديرنا من الأهداف المتوقعة (مش أودز مراهنات)" % gw)
    if res and res.get("ok"):
        st["gw"] = gw; st["posted"] = True
        _mark_sched()
        log("⚽ كارت المرشحين للتسجيل نزل (جولة %d، %d لاعب)" % (gw, n_))
        save_state()


def poll_predicted():
    """ملغي (كريم 5 ديسمبر): التشكيلة المتوقعة بتنزل من مسار واحد بس — ألبوم الملعب 🔮 قبل الديدلاين (predxi_deadline_tick) — عشان ما تنزلش مرتين بتصميمين. البوستر البنفسجي فضل للتشكيلة الرسمية."""
    return
    bs = fpl_bootstrap()
    if not bs or not (CARDS and ensure_cards()):
        return
    st = state.setdefault("pred_done", {})
    now = datetime.now(timezone.utc)
    fx_all = http_get_json(FPL + "fixtures/") or []
    for fx in fx_all:
        if fx.get("finished") or not fx.get("kickoff_time") or str(fx["id"]) in st:
            continue
        left = (datetime.fromisoformat(fx["kickoff_time"].replace("Z", "+00:00")) - now).total_seconds() / 3600.0
        if not (1.25 <= left <= 6):
            continue
        if not pred_claim(fx["id"]):
            continue
        try:
            post_predicted(bs, fx, fx_all)
            _mark_sched()
            log("📋 تشكيلة متوقعة نزلت: %s × %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])))
        except Exception as e:
            log("تشكيلة متوقعة: %s" % e)
        save_state()
        return


# ----------------------- نسب التوب 10K بعد الديدلاين: كابتن / EO / EO لكل مركز / الشيبات -----------------------
_tops = {"running": False}
TOPS_GAP_S = 300
TOPS_PAGES = 200            # صفحات الدوري العام (50 مدير للصفحة): 200 صفحة = أول ~10,000 مدير (حد FPL)
_CHIP_AR = [("wildcard", "وايلد كارد"), ("freehit", "فري هت"), ("bboost", "بنش بوست"), ("3xc", "تريبل كابتن")]


def tops_collect(gw, pages=TOPS_PAGES, deadline_s=1800):
    """يرجّع dict بالعينة الحقيقية: n (عدد اللي picks بتاعتهم اتقرت فعلًا)، eo/cap/own، شيبات. بيقرا الدوري العام بالترتيب ثم picks لكل مدير."""
    import concurrent.futures as cf
    t0 = time.time()
    ids = []

    def page(pn):
        for _ in range(3):
            r = http_get_json(FPL + "leagues-classic/314/standings/?page_standings=%d" % pn, tries=1)
            if r and r.get("standings"):
                return [x["entry"] for x in r["standings"]["results"]]
            time.sleep(1.5)
        return []
    with cf.ThreadPoolExecutor(4) as ex:
        for lst in ex.map(page, range(1, pages + 1)):
            ids += lst
    ids = list(dict.fromkeys(ids))
    eo, cap, own, chips, pos_cnt = {}, {}, {}, {}, {}
    vice = {}
    n, fails = 0, 0
    tin, tout, nt = {}, {}, 0

    def one(eid, g_):
        for a in range(3):
            r = http_get_json(FPL + "entry/%d/event/%d/picks/" % (eid, g_), tries=1)
            if r and r.get("picks"):
                return r
            time.sleep(1.0 + a)
        return False

    def picks(eid):
        if time.time() - t0 > deadline_s:
            return None
        r = one(eid, gw)
        if r and gw > 1 and time.time() - t0 < deadline_s:
            r["_prev"] = one(eid, gw - 1)
        return r
    with cf.ThreadPoolExecutor(6) as ex:
        for r in ex.map(picks, ids):
            if not r:
                fails += 1
                continue
            n += 1
            ch = r.get("active_chip")
            if ch:
                chips[ch] = chips.get(ch, 0) + 1
            pv = r.get("_prev")
            if pv and ch not in ("wildcard", "freehit") and pv.get("active_chip") not in ("wildcard", "freehit"):
                a_ = {x["element"] for x in r["picks"]}
                b_ = {x["element"] for x in pv["picks"]}
                nt += 1
                for e in a_ - b_:
                    tin[e] = tin.get(e, 0) + 1
                for e in b_ - a_:
                    tout[e] = tout.get(e, 0) + 1
            for pk in r["picks"]:
                e = pk["element"]
                eo[e] = eo.get(e, 0) + pk["multiplier"]
                if pk["position"] <= 11 or pk["multiplier"] > 0:
                    own[e] = own.get(e, 0) + 1
                if pk["is_captain"]:
                    cap[e] = cap.get(e, 0) + 1
                if pk.get("is_vice_captain"):
                    vice[e] = vice.get(e, 0) + 1
    log("📊 عينة التوب: %d مدير من %d (فشل %d) في %.0f ثانية" % (n, len(ids), fails, time.time() - t0))
    return {"n": n, "ids": len(ids), "eo": eo, "cap": cap, "vice": vice, "own": own, "chips": chips, "tin": tin, "tout": tout, "nt": nt}


def _tops_label(res):
    n = res["n"]
    return "توب 10K" if n >= 9800 else ("توب %s" % format(int(n // 100 * 100), ","))


def card_tops_rows(bs, title, sub, rows, foot, mark=None):
    """rows: [(element, نص النسبة، كسر 0-1)] بصورة اللاعيب + شريط. mark = id اللاعيب اللي عليه علامة C."""
    from PIL import ImageDraw
    if not rows or all((r[2] or 0) <= 0 for r in rows):
        return None                     # كل القيم صفر (زي عدادات الانتقالات بعد ما بتتصفّر): كارت فاضي ما ينزلش أبدًا
    n = len(rows)
    rh = 96
    H = 190 + 40 + n * rh + 40 + 80
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 70), title, "b", _fit(title, "b", 52, 900, 30), C_GREEN, "mm")
    _t(d, (540, 128), sub, "r", 28, C_MUTE, "mm")
    img = _panel(img, (30, 170, 1050, H - 90), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    mx = max([r[2] for r in rows] + [0.01])
    for i, row_ in enumerate(rows):
        el, txt, fr = row_[:3]
        extra = row_[3] if len(row_) > 3 else ""
        cy = 170 + 28 + i * rh + rh // 2
        ph = _photo(str(el["code"]), (64, 80))
        if ph:
            _paste(img, ph, (990, cy), "mm")
            d = ImageDraw.Draw(img)
        if isinstance(mark, dict):
            nm = _name_ar(el) + mark.get(el["id"], "") + extra
        else:
            nm = _name_ar(el) + (" (C)" if mark and el["id"] == mark else "") + extra
        _t(d, (945, cy - 16), nm, "b", _fit(nm, "b", 36, 420, 22), C_WHITE, "rm")
        bw = int(380 * min(1.0, fr / mx))
        d.rounded_rectangle((545, cy + 12, 945, cy + 30), radius=9, fill=(95, 65, 135))
        if bw > 4:
            d.rounded_rectangle((945 - bw, cy + 12, 945, cy + 30), radius=9, fill=C_GREEN)
        _t(d, (500, cy), txt, "b", 40, C_GOLD, "rm")
    _t(d, (540, H - 50), foot, "r", 24, C_MUTE, "mm")
    return _png(img)


def card_tops_chips(bs, gw, res, lab):
    from PIL import ImageDraw
    H = 190 + 40 + 4 * 110 + 40 + 80
    img = _canvas(1080, H)
    d = ImageDraw.Draw(img)
    t = "الشيبات المستخدمة · الجولة %d" % gw
    _t(d, (540, 70), t, "b", 52, C_GREEN, "mm")
    _t(d, (540, 128), "بين مديرين %s" % lab, "r", 28, C_MUTE, "mm")
    img = _panel(img, (30, 170, 1050, H - 90), outline=C_GREEN)
    d = ImageDraw.Draw(img)
    for i, (k, ar) in enumerate(_CHIP_AR):
        cy = 170 + 28 + i * 110 + 55
        c = res["chips"].get(k, 0)
        pc = 100.0 * c / max(1, res["n"])
        _t(d, (1000, cy - 14), ar, "b", 40, C_WHITE, "rm")
        d.rounded_rectangle((420, cy + 14, 1000, cy + 34), radius=10, fill=(95, 65, 135))
        bw = int(580 * min(1.0, pc / 20.0))
        if bw > 4:
            d.rounded_rectangle((1000 - bw, cy + 14, 1000, cy + 34), radius=10, fill=C_GREEN)
        _t(d, (380, cy), "%.1f%%" % pc, "b", 44, C_GOLD, "rm")
    _t(d, (540, H - 50), "العينة: %s مدير" % format(res["n"], ","), "r", 24, C_MUTE, "mm")
    return _png(img)


def tops_cards(bs, gw, res):
    n = res["n"]
    lab = _tops_label(res)
    els = {e["id"]: e for e in bs["elements"]}
    foot = "العينة: %s مدير فعليًا" % format(n, ",")
    sub = "%s · الجولة %d" % (lab, gw)
    out = []
    capl = sorted(res["cap"].items(), key=lambda kv: -kv[1])[:8]
    out.append(("©️ نسبة الكابتن · %s · الجولة %d" % (lab, gw),
                card_tops_rows(bs, "نسبة الكابتن", sub, [(els[e], "%.1f%%" % (100.0 * c / n), c / n) for e, c in capl], foot)))
    eol = sorted(res["eo"].items(), key=lambda kv: -kv[1])[:10]
    out.append(("📊 الملكية المؤثرة EO · %s · الجولة %d" % (lab, gw),
                card_tops_rows(bs, "الملكية المؤثرة EO", sub, [(els[e], "%.1f%%" % (100.0 * v / n), v / n) for e, v in eol], foot)))
    topcap = max(res["cap"], key=res["cap"].get) if res["cap"] else None
    topvc = max(res.get("vice") or {}, key=(res.get("vice") or {}).get) if res.get("vice") else None
    marks = {}
    if topcap:
        marks[topcap] = " (C)"
    if topvc and topvc != topcap:
        marks[topvc] = " (V)"
    rows = []
    for typ, k in ((1, 1), (2, 4), (3, 4), (4, 3)):
        lst = sorted([(e, v) for e, v in res["eo"].items() if els[e]["element_type"] == typ], key=lambda kv: -kv[1])[:k]
        rows += [(els[e], "%.1f%%" % (100.0 * v / n), v / n) for e, v in lst]
    out.append(("🧩 EO حسب المركز · %s · الجولة %d" % (lab, gw),
                card_tops_rows(bs, "EO حسب المركز", sub + " · (C) الكابتن الأكثر · (V) النائب الأكثر", rows, foot, mark=marks)))
    if res.get("nt", 0) >= 500:
        for key, ttl, em in (("tin", "الأكثر انتقالًا للفريق · توب", "🔁"), ("tout", "الأكثر خروجًا من الفريق · توب", "🔁")):
            lst = sorted(res[key].items(), key=lambda kv: -kv[1])[:8]
            nt = res["nt"]
            out.append(("%s انتقالات %s · الجولة %d" % (em, lab, gw),
                        card_tops_rows(bs, ttl + (" 10K" if n >= 9800 else " %s" % format(n // 100 * 100, ",")), "الجولة %d" % gw,
                                       [(els[e], "%.1f%%" % (100.0 * c / nt), c / nt) for e, c in lst], "من %s مدير بدّلوا من غير شيب" % format(nt, ","))))
    out.append(("🃏 الشيبات المستخدمة · %s · الجولة %d" % (lab, gw), card_tops_chips(bs, gw, res, lab)))
    return [x for x in out if x[1]]


def _tops_job(bs, gw):
    try:
        res = tops_collect(gw)
        if res["n"] < 500:
            log("📊 عينة التوب صغيرة (%d)، مش هنزّل" % res["n"])
            tt = state.setdefault("tops_try", {})
            if not isinstance(tt, dict):
                tt = state["tops_try"] = {}
            tt[str(gw)] = tt.get(str(gw), 0) + 1
            save_state()
            return
        state.setdefault("tops_cap", {})[str(gw)] = {"n": res["n"], "cap": dict(sorted(res["cap"].items(), key=lambda kv: -kv[1])[:8])}
        for k_ in [k_ for k_ in state["tops_cap"] if k_ != str(gw) and int(k_) < gw - 2]:
            del state["tops_cap"][k_]
        state.setdefault("tops_done", {})[str(gw)] = time.time()      # قبل الإرسال: ريستارت في النص ما يعيدش (والبصمة بتمنع تكرار الكارت)
        save_state()
        for i_, (cap_, png) in enumerate(tops_cards(bs, gw, res)):
            if i_:
                time.sleep(TOPS_GAP_S)          # كارت كل 5 دقايق، مش دفعة واحدة
            send_card_png(png, cap_)
            _mark_sched()
    except Exception as e:
        log("📊 كروت التوب: %s" % e)
    finally:
        _tops["running"] = False


def poll_tops(bs):
    """بعد الديدلاين (الـ picks بتظهر): كروت التوب. بيشتغل في ثريد لوحده، مرة لكل جولة."""
    recap_boot(bs)
    if _tops["running"] or _mute["on"]:
        return
    _g = fixtures_gw(bs)         # FPL بيتأخر في قلب is_current بعد الديدلاين، فبناخد الجولة اللي ديدلاينها عدّى
    cur = next((e for e in bs["events"] if e["id"] == _g), None)
    if not cur or cur.get("finished") or not cur.get("deadline_time"):
        return
    since = time.time() - datetime.fromisoformat(cur["deadline_time"].replace("Z", "+00:00")).timestamp()
    tt = state.get("tops_try")
    if not isinstance(tt, dict):                     # النسخة القديمة كانت رقم واحد لكل الجولات وبتقفل للأبد بعد ٣ محاولات
        tt = state["tops_try"] = {}
    tries = tt.get(str(cur["id"]), 0)
    if since < 3 * 60 or since > 12 * 3600 or str(cur["id"]) in state.get("tops_done", {}) or tries >= 30 or state.get("no_hist"):
        return
    if time.time() - state.get("tops_last", 0) < 5 * 60:   # محاولة كل ٥ دقايق لحد ما FPL ينشر الـ picks
        return
    state["tops_last"] = time.time()
    save_state()
    _tops["running"] = True
    threading.Thread(target=_tops_job, args=(bs, cur["id"]), daemon=True).start()


# ----------------------- كروت الماتشات والجولة: ملخص نقاط / BPS / أفضل اليوم / فحص الكابتن / الانتقالات / معاينة -----------------------
from zoneinfo import ZoneInfo as _ZI


def _kick(fx):
    return datetime.fromisoformat(fx["kickoff_time"].replace("Z", "+00:00"))


def _live_pts(gw):
    """{element_id: {fixture_id: (نقاط, بونص)}} من event/N/live (الأرقام الرسمية، البونص مضاف لما FPL تحسبه)."""
    r = http_get_json(FPL + "event/%d/live/" % gw) or {}
    out = {}
    for e in r.get("elements", []):
        for ex in e.get("explain", []):
            pts = sum(x.get("points", 0) for x in ex.get("stats", []))
            bon = sum(x.get("points", 0) for x in ex.get("stats", []) if x.get("identifier") == "bonus")
            out.setdefault(e["id"], {})[ex["fixture"]] = (pts, bon)
    return out


def card_match_points(bs, fx, live):
    els = {e["id"]: e for e in bs["elements"]}
    rows = sorted([(eid, v[fx["id"]]) for eid, v in live.items() if fx["id"] in v and eid in els and v[fx["id"]][0] != 0], key=lambda kv: (-kv[1][0], -kv[1][1]))[:6]
    if not rows:
        return None
    sub = "%s %s-%s %s" % (_tn(bs, fx["team_h"]), fx.get("team_h_score"), fx.get("team_a_score"), _tn(bs, fx["team_a"]))
    return card_tops_rows(bs, "نقاط الفانتازي في المباراة", sub,
                          [(els[eid], ("%d (+%d)" % (pt, bo)) if bo else "%d" % pt, pt) for eid, (pt, bo) in rows], "البونص بين قوسين")


def card_match_bps(bs, fx):
    els = {e["id"]: e for e in bs["elements"]}
    st = {x["identifier"]: x for x in fx.get("stats", [])}
    bps = [(i["element"], i["value"]) for side in ("h", "a") for i in (st.get("bps") or {}).get(side, [])]
    bon = {i["element"]: i["value"] for side in ("h", "a") for i in (st.get("bonus") or {}).get(side, [])}
    bps = sorted([b for b in bps if b[0] in els], key=lambda b: -b[1])[:6]
    if not bps or not bon:
        return None
    sub = "%s %s-%s %s" % (_tn(bs, fx["team_h"]), fx.get("team_h_score"), fx.get("team_a_score"), _tn(bs, fx["team_a"]))
    return card_tops_rows(bs, "نقاط البونص BPS", sub, [(els[e], ("%d · +%d" % (v, bon[e])) if e in bon else "%d" % v, v) for e, v in bps], "+3 / +2 / +1 للأعلى BPS")


def card_day_best(bs, fxs, live, day_ar):
    els = {e["id"]: e for e in bs["elements"]}
    fids = {f["id"] for f in fxs}
    tot = {}
    for eid, v in live.items():
        t = sum(v[f][0] for f in fids if f in v)
        if t and eid in els:
            tot[eid] = t
    top = sorted(tot.items(), key=lambda kv: -kv[1])[:8]
    if not top:
        return None
    return card_tops_rows(bs, "أفضل لاعيبة اليوم", "%d مباريات · %s" % (len(fxs), day_ar), [(els[e], "%d" % t, t) for e, t in top], "نقاط الفانتازي شامل البونص")


def card_captain_check(bs, gw, live, sample):
    els = {e["id"]: e for e in bs["elements"]}
    n = sample["n"]
    rows = []
    for eid, c in sorted(sample["cap"].items(), key=lambda kv: -kv[1])[:6]:
        eid = int(eid)
        if eid not in els:
            continue
        pt = sum(v[0] for v in (live.get(eid) or {}).values())
        rows.append((els[eid], "%d نقطة" % (2 * pt), 2 * pt, " · %.0f%%" % (100.0 * c / n)))
    if len(rows) < 2:
        return None
    return card_tops_rows(bs, "فحص الكابتن · الجولة %d" % gw, "نقاط الكابتن (×2) والنسبة بين %s" % ("10K" if n >= 9800 else format(n // 100 * 100, ",")), rows, "الترتيب حسب نسبة الكابتن")


def _snap_transfers(bs, cur):
    """قبل الديدلاين بآخر ساعة بنحفظ أعلى أرقام انتقالات الجولة: عدادات FPL بتتصفّر بعد الديدلاين، فمن غير اللقطة الكارت كان بينزل كله صفر."""
    try:
        if not cur or not cur.get("deadline_time"):
            return
        left = datetime.fromisoformat(cur["deadline_time"].replace("Z", "+00:00")).timestamp() - time.time()
        if not (0 <= left <= 3600):
            return
        els = bs["elements"]
        snap = state.setdefault("tr_snap", {})
        snap[str(cur["id"])] = {
            "in": [(e["id"], int(e.get("transfers_in_event") or 0)) for e in sorted(els, key=lambda e: -int(e.get("transfers_in_event") or 0))[:12]],
            "out": [(e["id"], int(e.get("transfers_out_event") or 0)) for e in sorted(els, key=lambda e: -int(e.get("transfers_out_event") or 0))[:12]],
        }
        for k in [k for k in snap if k != str(cur["id"])]:
            del snap[k]
        save_state()
    except Exception as e:
        log("لقطة الانتقالات: %s" % e)


def card_transfers(bs, gw, inn=True):
    els = {e["id"]: e for e in bs["elements"]}
    key = "transfers_in_event" if inn else "transfers_out_event"
    snap = (state.get("tr_snap") or {}).get(str(gw)) or {}
    lst = [(els[i], v) for i, v in (snap.get("in" if inn else "out") or []) if i in els and v > 0]
    if not lst:                                                          # مفيش لقطة: نجرب العدادات الحالية
        lst = [(e, int(e.get(key) or 0)) for e in sorted(bs["elements"], key=lambda e: -int(e.get(key) or 0))[:8]]
        lst = [(e, v) for e, v in lst if v > 0]

    def fmt(v):
        return ("%.0fK" % (v / 1000.0)) if v < 1000000 else ("%.2fM" % (v / 1e6))
    return card_tops_rows(bs, "الأكثر انتقالًا %s" % ("للفريق" if inn else "خروجًا"), "الجولة %d" % gw,
                          [(e, ("+" if inn else "−") + fmt(v), v) for e, v in lst[:8]], "الأرقام النهائية قبل الديدلاين")


def _team_form(bs, tid, fx_all, upto):
    fin = sorted([f for f in fx_all if f.get("finished") and tid in (f["team_h"], f["team_a"]) and f.get("kickoff_time") and f["kickoff_time"] < upto], key=lambda f: f["kickoff_time"])
    res = []
    gf = ga = 0
    for f in fin:
        h = f["team_h"] == tid
        a, b = (f["team_h_score"], f["team_a_score"]) if h else (f["team_a_score"], f["team_h_score"])
        gf += a
        ga += b
        res.append(("W" if a > b else ("D" if a == b else "L"), a, b))
    n = max(1, len(fin))
    return res[-5:], gf / n, ga / n


def card_preview(bs, fx, fx_all):
    from PIL import ImageDraw
    import math
    W, H = 1080, 1240
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 75), "معاينة المباراة", "b", 56, C_GREEN, "mm")
    _t(d, (540, 135), "%s × %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])), "r", 32, C_MUTE, "mm")
    fh, gfh, gah = _team_form(bs, fx["team_h"], fx_all, fx["kickoff_time"])
    fa, gfa, gaa = _team_form(bs, fx["team_a"], fx_all, fx["kickoff_time"])
    cs_h = math.exp(-(gfa + gah) / 2.0)
    cs_a = math.exp(-(gfh + gaa) / 2.0)
    teams = {t["id"]: t for t in bs["teams"]}
    colr = {"W": (0, 200, 110), "D": (255, 205, 60), "L": (235, 60, 60)}
    for bi, (tid, form, gf, ga, cs) in enumerate(((fx["team_h"], fh, gfh, gah, cs_h), (fx["team_a"], fa, gfa, gaa, cs_a))):
        y = 175 + bi * 520
        img = _panel(img, (30, y, 1050, y + 495), outline=C_GREEN)
        d = ImageDraw.Draw(img)
        b = _badge(teams[tid]["code"], 70)
        if b:
            _paste(img, b, (985, y + 58), "mm")
            d = ImageDraw.Draw(img)
        _t(d, (930, y + 58), _tn(bs, tid), "b", 42, C_GOLD, "rm")
        _t(d, (1010, y + 130), "آخر 5 نتائج", "r", 28, C_MUTE, "rm")
        for i, (r, a, b2) in enumerate(reversed(form)):
            cx = 950 - i * 190
            d.ellipse((cx - 38, y + 205 - 38, cx + 38, y + 205 + 38), fill=colr[r])
            _t(d, (cx, y + 205), "%d-%d" % (a, b2), "b", 30, (25, 10, 45), "mm")
        _t(d, (1010, y + 300), "\u200fسجّل %.1f · استقبل %.1f في المباراة" % (gf, ga), "b", 34, C_WHITE, "rm")
        _t(d, (1010, y + 370), "احتمال نظافة الشباك", "b", 34, C_WHITE, "rm")
        d.rounded_rectangle((60, y + 415, 1010, y + 445), radius=15, fill=(95, 65, 135))
        d.rounded_rectangle((1010 - int(950 * cs), y + 415, 1010, y + 445), radius=15, fill=C_GREEN)
        _t(d, (60, y + 370), "%d%%" % round(cs * 100), "b", 40, C_GOLD, "lm")
    _t(d, (540, H - 28), "متوسط الأهداف في الموسم · النظافة بنموذج بواسون", "r", 22, C_MUTE, "mm")
    return _png(img)


# ----------------------- كارت واحد قبل الديدلاين بساعة: لاعيبة كل ماتشات الجولة، نسبة + حالة (v52) -----------------------
def _start_p(e, played):
    season = min(1.0, e.get("starts", 0) / float(max(1, played)))
    c = _psum_cache.get(e["id"])
    if not c or time.time() - c[0] > 6 * 3600:
        sm = http_get_json(FPL + "element-summary/%d/" % e["id"])
        time.sleep(0.25)
        c = (time.time(), (sm or {}).get("history") or [])
        _psum_cache[e["id"]] = c
    h = c[1][-5:]
    if len(h) >= 3:
        return 0.4 * season + 0.6 * sum(1 for x in h if x.get("starts")) / len(h)
    return season


def gw_player_status(bs, gw, fx_all):
    """[(element, نسبة، حالة)] حالة: play / doubt / out. مصادر: FPL (الحالة + chance_of_playing) + نسبة البدء + مؤتمرات القراية (presser_status_rows) + تقارير المصادر (state['reports']: إصابة/استبعاد بتواريخ آخر 30 ساعة)."""
    gfx = [f for f in fx_all if f.get("event") == gw]
    tids = {f["team_h"] for f in gfx} | {f["team_a"] for f in gfx}
    played = {t: max(1, sum(1 for f in fx_all if f.get("finished") and t in (f["team_h"], f["team_a"]))) for t in tids}
    # حالات المؤتمرات (لو اتقرت في آخر 36 ساعة)
    pst = {}
    for tid in tids:
        hit = _pn_cache.get(tid)
        if hit and hit[1] and time.time() - hit[0] < 36 * 3600:
            try:
                prow, _n = presser_status_rows(bs, tid, hit[1])
                for st_, el_, _w in prow:
                    pst[el_["id"]] = st_
            except Exception as e:
                log("حالات المؤتمر %s: %s" % (tid, e))
    reps = {}
    for r in state.get("reports", []):
        if time.time() - r["t"] < 30 * 3600:
            reps.setdefault(r["pid"], []).append(r)
    cand = []
    for e in bs["elements"]:
        if e["team"] not in tids:
            continue
        own = float(e.get("selected_by_percent") or 0)
        flagged = e.get("status") != "a" or e["id"] in pst or e["id"] in reps
        if own >= 5.0 or (flagged and own >= 2.0):
            cand.append(e)
    out = []
    for e in cand:
        fst = e.get("status")
        cp = e.get("chance_of_playing_next_round")
        news_out = pst.get(e["id"]) == "out"
        if fst in ("i", "s", "u", "n") or (cp is not None and cp <= 0) or news_out:
            if not (pst.get(e["id"]) == "back" and fst not in ("s",)):
                out.append((e, 0, "out"))
                continue
        p = _start_p(e, played[e["team"]])
        flag = False
        if cp is not None and cp < 100 and pst.get(e["id"]) != "back":
            p *= cp / 100.0
            flag = True
        if pst.get(e["id"]) == "doubt":
            p *= 0.5
            flag = True
        rr = reps.get(e["id"], [])
        if rr and pst.get(e["id"]) != "back":
            nsrc = len({r["src"] for r in rr})
            inj = any(r["typ"] == "inj" for r in rr)
            p *= (0.4 if nsrc >= 2 else 0.6) if inj else 0.6
            flag = True
        pc = int(round(p * 100))
        out.append((e, pc, "doubt" if (flag or pc < 50) else "play"))
    out.sort(key=lambda r: -float(r[0].get("selected_by_percent") or 0))
    return out


def card_gw_predicted(bs, gw, fx_all, per_page=48, max_pages=2):
    from PIL import ImageDraw, Image as _I
    rows = gw_player_status(bs, gw, fx_all)[:per_page * max_pages]
    if not rows:
        return []
    pages = [rows[i:i + per_page] for i in range(0, len(rows), per_page)]
    COLS, CW, RH, R = 6, 180, 150, 38
    stat = {"play": ("هيلعب", (0, 200, 110)), "doubt": ("مشكوك", (255, 205, 60)), "out": ("غايب", (235, 60, 60))}
    imgs = []
    for pi, pg in enumerate(pages):
        nrows = (len(pg) + COLS - 1) // COLS
        H = 175 + nrows * RH + 130
        img = _canvas(1080, H)
        d = ImageDraw.Draw(img)
        title = "التشكيلة المتوقعة · الجولة %d" % gw
        _t(d, (540, 62), title, "b", _fit(title, "b", 52, 820, 30), C_GREEN, "mm")
        if len(pages) > 1:
            _t(d, (540, 118), "%d/%d" % (pi + 1, len(pages)), "r", 26, C_MUTE, "mm")
        img = _panel(img, (20, 150, 1060, H - 100), outline=C_GREEN, radius=30)
        for i, (e, pr, stt) in enumerate(pg):
            cx = 1080 - 20 - CW * (i % COLS) - CW / 2.0
            cy = 150 + 20 + RH * (i // COLS) + R + 6
            col = _band_col(pr) if stt != "out" else (235, 60, 60)
            disk = _I.new("RGBA", (2 * R, 2 * R), (45, 20, 75, 255))
            ph = _photo(str(e["code"]), (2 * R - 6, 2 * R + 8))
            if ph:
                disk.alpha_composite(ph, (R - ph.width // 2, 2 * R - 4 - ph.height if ph.height < 2 * R else 2))
            mask = _I.new("L", (2 * R, 2 * R), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
            img.paste(disk, (int(cx - R), int(cy - R)), mask)
            d = ImageDraw.Draw(img)
            d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=col, width=6)
            d.rounded_rectangle((cx - 28, cy + R - 12, cx + 28, cy + R + 12), radius=12, fill=col)
            _t(d, (cx, cy + R), "%d%%" % pr, "b", 21, (25, 10, 45), "mm")
            nm = _name_ar(e)
            _t(d, (cx, cy + R + 30), nm, "b", _fit(nm, "b", 22, CW - 34, 13), C_WHITE, "mm")
            _t(d, (cx, cy + R + 54), stat[stt][0], "b", 20, stat[stt][1], "mm")
        x = 1040
        for lo, col, lab in _BAND:
            d.ellipse((x - 16, H - 78, x, H - 62), fill=col)
            _t(d, (x - 24, H - 70), lab, "r", 22, C_WHITE, "rm")
            x -= 250
        _t(d, (540, H - 28), "النسبة = احتمال البدء أساسي · توقع مش رسمي", "r", 21, C_MUTE, "mm")
        imgs.append(_png(img))
    return imgs


def _flag_track(bs):
    """بيتابع اللاعيبة المعلّمين (غايب/مشكوك) من FPL، عشان نعرف مين رجع 'جاهز'. بيتحدّث مع كل فحص."""
    snap = state.setdefault("flag_snap", {})
    now = time.time()
    for e in bs["elements"]:
        if e.get("status") != "a" or (e.get("chance_of_playing_next_round") not in (None, 100)):
            snap[str(e["id"])] = {"t": now, "flag": True}
        elif str(e["id"]) in snap and snap[str(e["id"])].get("flag"):
            snap[str(e["id"])] = {"t": now, "flag": False, "back": now}
    for k in [k for k, v in snap.items() if now - v["t"] > 10 * 86400 and not v.get("flag")]:
        del snap[k]


def gw_roundup_rows(bs, gw, fx_all):
    """{'out': [...], 'doubt': [...], 'fit': [...]} عناصر FPL، مرتبة بالملكية. غايب / مشكوك / جاهز (كان معلّم ورجع). المصادر: حالة FPL + chance_of_playing + مؤتمرات متقراية (آخر 36 ساعة) + تقارير الصحف/الصحفيين (state['reports'] آخر 30 ساعة)."""
    gfx = [f for f in fx_all if f.get("event") == gw]
    tids = {f["team_h"] for f in gfx} | {f["team_a"] for f in gfx}
    pst = {}
    for tid in tids:
        hit = _pn_cache.get(tid)
        if hit and hit[1] and time.time() - hit[0] < 36 * 3600:
            try:
                prow, _n = presser_status_rows(bs, tid, hit[1])
                for st_, el_, _w in prow:
                    pst[el_["id"]] = st_
            except Exception as e:
                log("حالات المؤتمر %s: %s" % (tid, e))
    reps = {}
    for r in state.get("reports", []):
        if time.time() - r["t"] < 30 * 3600:
            reps.setdefault(r["pid"], []).append(r)
    res = {"out": [], "doubt": [], "fit": []}
    now = datetime.now(timezone.utc)
    for e in bs["elements"]:
        if e["team"] not in tids:
            continue
        own = float(e.get("selected_by_percent") or 0)
        if own < 2.0:
            continue
        fst, cp, ps = e.get("status"), e.get("chance_of_playing_next_round"), pst.get(e["id"])
        rr = reps.get(e["id"], [])
        if fst in ("i", "s", "u", "n") or (cp is not None and cp <= 0) or ps == "out":
            if ps == "back" and fst != "s":
                res["fit"].append(e)
            else:
                res["out"].append(e)
        elif fst == "d" or (cp is not None and cp < 100) or ps == "doubt" or (rr and ps != "back"):
            res["doubt"].append(e)
        else:
            recent = False
            try:
                na = e.get("news_added")
                recent = bool(na) and (e.get("news") or "").strip() != "" and (now - datetime.fromisoformat(na.replace("Z", "+00:00"))).days <= 10
            except Exception:
                pass
            sn = state.get("flag_snap", {}).get(str(e["id"]), {})
            back_recent = bool(sn.get("back")) and time.time() - sn["back"] < 10 * 86400
            if ps == "back" or recent or back_recent:
                res["fit"].append(e)
    for k in res:
        res[k].sort(key=lambda e: -float(e.get("selected_by_percent") or 0))
    return res


def card_gw_roundup(bs, gw, fx_all, per_col=16):
    from PIL import ImageDraw
    rows = gw_roundup_rows(bs, gw, fx_all)
    if not any(rows.values()):
        return []
    npg = max(1, max((len(v) + per_col - 1) // per_col for v in rows.values()))
    npg = min(npg, 2)
    imgs = []
    meta = [("fit", "جاهز", (0, 200, 110)), ("doubt", "مشكوك فيه", (255, 150, 30)), ("out", "غايب", (235, 60, 60))]
    for pi in range(npg):
        cols = {k: rows[k][pi * per_col:(pi + 1) * per_col] for k in rows}
        n = max([len(v) for v in cols.values()] + [4])
        RH = 52
        H = 150 + 70 + n * RH + 60
        img = _canvas(1080, H)
        d = ImageDraw.Draw(img)
        title = "ملخص الإصابات · الجولة %d" % gw
        _t(d, (540, 62), title, "b", _fit(title, "b", 52, 800, 30), C_GREEN, "mm")
        if npg > 1:
            _t(d, (540, 112), "%d/%d" % (pi + 1, npg), "r", 24, C_MUTE, "mm")
        for ci, (k, lab, col) in enumerate(meta):
            x0 = 1080 - 24 - (ci + 1) * 348 + 12
            x1 = x0 + 336
            img = _panel(img, (x0, 140, x1, H - 30), outline=col, radius=22)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((x0 + 6, 146, x1 - 6, 200), radius=16, fill=col)
            cx = x1 - 36
            if k == "out":
                d.ellipse((cx - 16, 173 - 16, cx + 16, 173 + 16), fill=(255, 255, 255))
                d.line((cx - 7, 166, cx + 7, 180), fill=col, width=5)
                d.line((cx - 7, 180, cx + 7, 166), fill=col, width=5)
            elif k == "fit":
                d.ellipse((cx - 16, 173 - 16, cx + 16, 173 + 16), fill=(255, 255, 255))
                d.line((cx - 8, 174, cx - 2, 181), fill=col, width=5)
                d.line((cx - 2, 181, cx + 9, 166), fill=col, width=5)
            else:
                d.ellipse((cx - 16, 173 - 16, cx + 16, 173 + 16), fill=(255, 255, 255))
                _t(d, (cx, 173), "?", "b", 26, col, "mm")
            _t(d, (cx - 28, 173), lab, "b", 30, (25, 10, 45), "rm")
            for i, e in enumerate(cols[k]):
                nm = _name_ar(e)
                _t(d, ((x0 + x1) // 2, 232 + i * RH), nm, "b", _fit(nm, "b", 30, 310, 18), C_WHITE, "mm")
        imgs.append(_png(img))
    return imgs


FK_CHAN = "fantazykings"
FK_POLL_SEC = 45
_FK_AWARD = re.compile(r"(جائز[ةه]|لاعب الشهر|مدرب الشهر|هدف الشهر|سيف الشهر|افضل لاعب|أفضل لاعب|افضل مدرب|أفضل مدرب|فائز|الفائز)")
_FK_LINEUP = re.compile(r"(التشكيل[ةه] الأساسي[ةه]|التشكيل[ةه] الاساسي[ةه]|أساسي\s*✅|اساسي\s*✅|خارج القاي[مة]ة|خارج التشكيل)")
_FK_TOPS = re.compile(r"(الملكي[ةه]|الملكيات|\bEO\b|المؤثر|الكابتن|كابتن|التوب)", re.I)
_FK_PRICE = re.compile(r"(الاسعار|الأسعار|أسعار|اسعار|ارتفاع|انخفاض|£)")
_FK_NEWS = re.compile(r"(إصاب[ةه]|اصاب[ةه]|غياب|يغيب|عود[ةه]|يعود|مشكوك|خارج|إيقاف|ايقاف|عاجل|رسميا|رسمياً)")


def _fk_posts():
    """آخر بوستات القناة العامة: (رقم, وقت, نص, فيه صورة)."""
    req = urllib.request.Request("https://t.me/s/" + FK_CHAN, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    page = raw.decode("utf-8", "replace")
    out = []
    for blk in page.split('class="tgme_widget_message_wrap')[1:]:
        m = re.search(r'data-post="[^/"]+/(\d+)"', blk)
        if not m:
            continue
        tx = re.search(r'class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', blk, re.S)
        tm = re.search(r'<time[^>]*datetime="([^"]+)"', blk)
        ts = None
        if tm:
            try:
                ts = datetime.fromisoformat(tm.group(1)).timestamp()
            except Exception:
                pass
        out.append((int(m.group(1)), ts, _clean_html(tx.group(1)) if tx else "", "photo_wrap" in blk))
    return out


# ----------------------- مؤتمرات القناة: المصدر الوحيد للمؤتمرات (قرار كريم) -----------------------
GEMINI_KEY_ENV = "GEMINI_API_KEY"          # متغير البيئة في Render. من غيره المسار ده مابيعملش حاجة خالص.
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
PRESSER_OWN = False                        # مؤتمرات البوت من كلام المدربين اتقفلت: القناة هي المصدر الوحيد
_FK_PRESS = re.compile(r"^\s*مؤتمر\s+(.{2,40}?)\s*(?:#|$)", re.S)


def _ar_norm_p(x):
    x = re.sub(r"[\u064b-\u065f\u0640]", "", x or "")
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه"), ("ؤ", "و"), ("ئ", "ي")):
        x = x.replace(a, b)
    x = re.sub(r"[^\u0600-\u06ffa-z0-9]", "", x.lower())
    return x[2:] if x.startswith("ال") and len(x) > 4 else x


_SK_MAP = {"ن": "م", "غ": "ك", "ج": "ك", "ق": "ك", "ط": "ت", "ص": "س", "ث": "س", "ذ": "ز", "ظ": "ز", "ض": "د", "ح": "ه", "ع": "ا", "ئ": "ا"}


def _ar_skel(x):
    """هيكل الاسم: من غير حروف العلة وبتوحيد الحروف المتقاربة، ومن غير تكرار. للمقارنة جوّه نادي واحد بس."""
    x = _ar_norm_p(x)
    x = "".join(_SK_MAP.get(c, c) for c in x)
    x = re.sub(r"[اويى]", "", x)
    return re.sub(r"(.)\1+", r"\1", x)


def _fk_photo_urls():
    req = urllib.request.Request("https://t.me/s/" + FK_CHAN, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    out = {}
    for blk in raw.decode("utf-8", "replace").split('class="tgme_widget_message_wrap')[1:]:
        m = re.search(r'data-post="[^/"]+/(\d+)"', blk)
        u = re.search(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'", blk)
        if m and u:
            out[int(m.group(1))] = u.group(1)
    return out


_PRESS_PROMPT = ("This image is a football press-conference injury card in Arabic. Read ONLY what is written. "
                 "Return JSON: {\"lines\":[{\"status\":\"out|doubt|back|suspended\",\"continuing\":true|false,\"names\":[\"player name exactly as written in Arabic\"]}],"
                 "\"rest_ready\":true|false,\"unclear\":true|false}. "
                 "status: out = red cross (absent), doubt = warning sign (doubtful), back = green tick naming players (ready/returning), "
                 "suspended = red card/suspension. continuing=true if the line says the absence continues (استمرار). "
                 "rest_ready=true only if a line says the rest of the players are ready. Set unclear=true if any name or icon is hard to read or cut off. "
                 "Do not guess, do not add, do not translate.")


def _vision_ready():
    return any(os.environ.get(k, "").strip() for k in ("OPENROUTER_API_KEY", "GROQ_API_KEY", GEMINI_KEY_ENV))


def _json_loose(txt):
    txt = (txt or "").strip()
    txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt)
    try:
        return json.loads(txt)
    except Exception:
        m = re.search(r"\{.*\}", txt, re.S)
        return json.loads(m.group(0)) if m else None


_OR_FREE = {"ts": 0, "models": []}
_BAD_MODELS = set()      # موديلات رفضت الطلب خالص (400/404): بتتخطى لباقي التشغيل
_RATE_MODELS = {}        # موديلات زحمة (429): بتتخطى لمدة 5 دقايق


def _fk_free_models(exclude=(), vision=False):
    """قايمة موديلات OpenRouter المجانية (:free بس) متخزنة ساعة — احتياطي لما الموديلات الأساسية تزحم (429)."""
    if time.time() - _OR_FREE["ts"] > 3600:
        try:
            import gzip as _gz
            req = urllib.request.Request("https://openrouter.ai/api/v1/models", headers=dict(UA, **{"Accept-Encoding": "identity"}))
            with urllib.request.urlopen(req, timeout=20) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = _gz.decompress(raw)
            d = json.loads(raw.decode("utf-8", "replace"))
            _OR_FREE["models"] = d.get("data", []) if isinstance(d, dict) else []
        except Exception as e:
            log("قايمة الموديلات المجانية: %s" % e)
            _OR_FREE["models"] = []
        _OR_FREE["ts"] = time.time()
    ex = set(exclude)
    pref, rest = [], []
    for m in _OR_FREE["models"]:
        mid = str(m.get("id", ""))
        if not mid.endswith(":free") or mid in ex or mid in _BAD_MODELS or "toolcall" in mid:
            continue
        if vision:
            arch = m.get("architecture") or {}
            if "image" not in (arch.get("input_modalities") or []):
                continue
        sp = m.get("supported_parameters") or []
        (pref if ("response_format" in sp or "structured_outputs" in sp) else rest).append(mid)
    return pref + rest


def _chat_vision(url, key, models, img_bytes, extra_headers=None):
    """OpenAI-style chat/completions مع صورة (OpenRouter وGroq). بيجرّب الموديلات بالترتيب."""
    import base64
    last = None
    for model in models:
        if model in _BAD_MODELS or time.time() - _RATE_MODELS.get(model, 0) < 300:
            continue
        body = {"model": model, "temperature": 0, "max_tokens": 1500, "response_format": {"type": "json_object"},
                "messages": [{"role": "user", "content": [{"type": "text", "text": _PRESS_PROMPT},
                                                          {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(img_bytes).decode()}}]}]}
        hd = {"Content-Type": "application/json", "Authorization": "Bearer " + key}
        hd.update(extra_headers or {})
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers=hd)
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode())
            out = _json_loose(d["choices"][0]["message"]["content"])
            if isinstance(out, dict):
                return out
        except urllib.error.HTTPError as e:
            last = e
            log("قراءة الصورة (%s): %s" % (model, e))
            if e.code == 429:
                _RATE_MODELS[model] = time.time()
                time.sleep(8)
            elif e.code in (400, 404):
                _BAD_MODELS.add(model)
        except Exception as e:
            last = e
            log("قراءة الصورة (%s): %s" % (model, e))
    if last:
        raise last
    return None


def _gemini_read(img_bytes):
    """قراءة صورة المؤتمر بأول مزود مفتاحه موجود: OpenRouter ثم Groq ثم Gemini. من غير مفتاح: None."""
    import base64
    last = None
    k = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if k:
        ms = [m for m in [os.environ.get("OPENROUTER_MODEL", "").strip(), "google/gemma-4-31b-it:free", "google/gemma-4-26b-a4b-it:free"] if m and m.endswith(":free")]   # مجاني بس: أي موديل من غير :free بيتشال، ولو مفيش موديل مجاني بيفشل ويقف (مفيش مسار مدفوع)
        if not ms:
            raise RuntimeError("مفيش موديل مجاني")
        try:
            return _chat_vision("https://openrouter.ai/api/v1/chat/completions", k, ms, img_bytes,
                                {"X-Title": "koora-bot"})
        except Exception as e:
            last = e
            extra = [m for m in _fk_free_models(ms, vision=True) if m not in ms][:3]
            if extra:
                try:
                    return _chat_vision("https://openrouter.ai/api/v1/chat/completions", k, extra, img_bytes,
                                        {"X-Title": "koora-bot"})
                except Exception as e:
                    last = e
    k = os.environ.get("GROQ_API_KEY", "").strip()
    if k:
        try:
            ms = [m for m in [os.environ.get("GROQ_MODEL", "").strip(), "qwen/qwen3.8-27b"] if m]
            return _chat_vision("https://api.groq.com/openai/v1/chat/completions", k, ms, img_bytes)
        except Exception as e:
            last = e
    key = os.environ.get(GEMINI_KEY_ENV, "").strip()
    if not key:
        if last:
            raise last
        return None
    body = {"contents": [{"parts": [{"text": _PRESS_PROMPT},
                                    {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(img_bytes).decode()}}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % GEMINI_MODEL,
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=45) as r:
        d = json.loads(r.read().decode())
    return _json_loose(d["candidates"][0]["content"]["parts"][0]["text"])


def _fk_cap(c):
    """تنضيف كابتشن القناة: من غير تطويل (مـــؤتمر) ولا تشكيل."""
    return re.sub(r"[\u0640\u064b-\u065f]", "", c or "")


def _press_club_from_caption(bs, cap):
    m = _FK_PRESS.search(_fk_cap(cap))
    if not m:
        return None
    _cn = lambda z: _ar_skel(re.sub(r"[^\u0600-\u06FF]", "", z))
    nm = _cn(m.group(1))
    hit = [t["id"] for t in bs["teams"] if _cn(_tn(bs, t["id"])) == nm]
    return hit[0] if len(hit) == 1 else None


def _press_resolve(bs, tid, names):
    """اسم عربي مكتوب -> لاعيب في نادي tid. تطابق تام (هيكل أو نص مطبّع، أو كلمة واحدة من الاسم الكامل)، وبعده أقرب اسم في نفس النادي لو واضح وواحد
    (تشابه عالي ومفيش تاني قريب). غير كده None."""
    import difflib
    els = {e["id"]: e for e in bs["elements"] if e["team"] == tid}
    keys = {}           # {نوع: {مفتاح: {ids}}}
    for el in els.values():
        full = {_name_pc(el), _name_ar(el), NAME_AR_EXTRA.get(el["web_name"], ""), PLAYER_AR.get(el["web_name"], "")}
        toks = set()
        for nm in list(full):
            toks |= {t_ for t_ in re.split(r"\s+", nm or "") if len(t_) >= 3}
        for nm in full | toks:
            if not nm:
                continue
            for kind, kk in (("skel", _ar_skel(nm)), ("norm", _ar_norm_p(nm))):
                if len(kk) >= (2 if kind == "skel" else 3):
                    keys.setdefault(kind, {}).setdefault(kk, set()).add(el["id"])
    out = []
    for n in names:
        hit = None
        for kind, kk in (("norm", _ar_norm_p(n)), ("skel", _ar_skel(n))):
            ids = keys.get(kind, {}).get(kk)
            if ids and len(ids) == 1:
                hit = next(iter(ids))
                break
            if ids and len(ids) > 1:
                break
        if hit is None:
            sk = _ar_skel(n)
            sc = {}
            for kk, ids in keys.get("skel", {}).items():
                if len(ids) == 1 and len(kk) >= 3 and len(sk) >= 3:
                    r_ = difflib.SequenceMatcher(None, sk, kk).ratio()
                    i_ = next(iter(ids))
                    sc[i_] = max(sc.get(i_, 0), r_)
            top = sorted(sc.items(), key=lambda kv: -kv[1])
            if top and top[0][1] >= 0.8 and (len(top) == 1 or top[0][1] - top[1][1] >= 0.1):
                hit = top[0][0]
        if hit is None:
            return None, n
        out.append(els[hit])
    return out, None


def fk_presser(pid, cap, img_url, read=None):
    """بوست مؤتمر من القناة -> كارت مؤتمرنا بنفس اللاعيبة والحالات بالظبط. أي سطر مش واضح أو مش متطابق = مفيش كارت."""
    if not _vision_ready() and read is None:
        return False
    bs = fpl_cache.get("bs") or fpl_bootstrap()
    if not bs:
        return False
    tid = _press_club_from_caption(bs, cap)
    sk = state.setdefault("fk_press_skips", [])
    if not tid:
        sk.append([pid, "club"]); log("🎙️ مؤتمر القناة %s: النادي مش واضح من الكابشن، مفيش كارت" % pid)
        return False
    pcl = state.setdefault("presser_club", {})
    if str(tid) in pcl and time.time() - pcl[str(tid)] < 30 * 3600:
        log("🎙️ مؤتمر القناة %s: النادي نزل قبل كده" % pid)
        return False
    if read is None:
        for _try in range(2):   # لو القراءة وقعت (زحمة موديلات مثلاً) بنعيد مرة بعد 30 ثانية بدل ما المؤتمر يضيع
            try:
                req = urllib.request.Request(img_url, headers=UA)
                with urllib.request.urlopen(req, timeout=30) as r:
                    read = _gemini_read(r.read())
            except Exception as e:
                log("🎙️ قراءة صورة المؤتمر %s: %s" % (pid, e))
                read = None
            if read is not None:
                break
            if _try == 0:
                time.sleep(30)
        if read is None:
            return False
    if not read or read.get("unclear") or not read.get("lines"):
        sk.append([pid, "unclear"]); log("🎙️ مؤتمر القناة %s: القراءة مش واضحة، مفيش كارت" % pid)
        save_state()
        return False
    rows, seen_ids = [], set()
    for ln in read["lines"]:
        st = {"out": "out", "suspended": "out", "doubt": "doubt", "back": "back"}.get(ln.get("status"))
        names = [n for n in (ln.get("names") or []) if str(n).strip()]
        els, bad = _press_resolve(bs, tid, names) if names else (None, "")
        if not st or not names or els is None:
            sk.append([pid, "name:%s" % (bad or "?")]); log("🎙️ مؤتمر القناة %s: سطر/اسم مش متطابق (%s)، مفيش كارت" % (pid, bad))
            save_state()
            return False
        for el in els:
            if el["id"] in seen_ids:
                continue
            seen_ids.add(el["id"])
            rows.append((st, el, "إيقاف" if ln.get("status") == "suspended" else "", bool(ln.get("continuing"))))
    club_ar = _tn(bs, tid)
    icon = {"out": "❌", "doubt": "⚠️", "back": "✅"}
    cont = [_name_pc(r[1]) for r in rows if r[0] == "out" and r[3]]
    card_rows = []
    if cont:
        card_rows.append(("out", "استمرار غياب " + " & ".join(cont), ""))
    for st, el, why, c_ in rows:
        if st == "out" and not c_:
            card_rows.append(("out", "غايب: " + _name_pc(el), why))
    dbs = [_name_pc(r[1]) for r in rows if r[0] == "doubt"]
    bks = [_name_pc(r[1]) for r in rows if r[0] == "back"]
    if dbs:
        card_rows.append(("doubt", "مشكوك في: " + " & ".join(dbs), ""))
    if bks:
        card_rows.append(("back", "جاهزين: " + " & ".join(bks), ""))
    if read.get("rest_ready"):
        card_rows.append(("back", "باقي اللاعبين جاهزين", ""))
    gw = _gw_for_team(tid)
    cap_ = "🎩 مؤتمر %s\n" % club_ar + "\n".join("%s %s" % (icon[r[0]], r[1]) for r in card_rows)  # الكلمة جوه نص السطر نفسه
    png = None
    try:
        ensure_cards()
        png = card_status("مؤتمر %s الصحفي" % club_ar, ("الجولة %d" % gw) if gw else "", card_rows, "", "من المؤتمر الصحفي · مرة واحدة للنادي", foot="الحالة من المؤتمر الصحفي")
    except Exception as e:
        log("كارت مؤتمر القناة: %s" % e)
    res_ = send_card_png(png, cap_) if png else send(cap_)
    if not res_:
        return False
    pcl[str(tid)] = time.time()
    try:
        _pc_mark_posted(tid)
        save_state()
    except Exception as e:
        log("حفظ مؤتمر القناة: %s" % e)
    return True


def _fk_presser_async(pid, cap):
    try:
        urls = _fk_photo_urls()
        if pid in urls:
            fk_presser(pid, cap, urls[pid])
    except Exception as e:
        log("مؤتمر القناة %s: %s" % (pid, e))


# ----------------------- أسعار وأفريدج من القناة (قرار كريم): القناة هي المصدر، الصياغة والرسالة بتاعتنا -----------------------
_FK_PRICE_POST = re.compile(r"(ارتفاع|انخفاض)\s+أسعار\s+اللاعبين")
_FK_AVG_POST = re.compile(r"^[^\w\n]*الأفريدج\s+(\d{1,3})\b", re.M)
_PN_FIX = str.maketrans({"ø": "o", "đ": "d", "ł": "l", "æ": "ae", "ß": "ss", "œ": "oe", "ı": "i"})


def _pn(x):
    return re.sub(r"[^a-z]", "", _norm(x or "").translate(_PN_FIX))


def _price_lines(txt):
    """[(اتجاه 'up'/'down', الاسم كما اتكتب، السعر*10)] من سطور 'سهم اسم £x.xm' تحت العنوانين."""
    out, sec = [], None
    for ln in (txt or "").splitlines():
        ln = ln.strip()
        if "ارتفاع أسعار" in ln:
            sec = "up"; continue
        if "انخفاض أسعار" in ln:
            sec = "down"; continue
        m = re.match(r"^[⬆⬇↑↓🔼🔽]\ufe0f?\s*(.+?)\s*£\s*(\d{1,2}(?:\.\d)?)\s*m\s*$", ln)
        if m and sec:
            out.append((sec, m.group(1).strip(), int(round(float(m.group(2)) * 10))))
    return out


def _price_verify(bs, name, cost):
    """لاعيب FPL واحد بالظبط بنفس الاسم وبسعره الحالي = cost. None لو مش مؤكد."""
    n = _pn(name)
    if len(n) < 3:
        return None
    hit = [e for e in bs["elements"] if e["now_cost"] == cost and (
        _pn(e["web_name"]) == n or _pn(e["second_name"]) == n or (n.endswith(_pn(e["web_name"])) and len(_pn(e["web_name"])) >= 4)
        or _pn((e.get("first_name") or "")[:1] + e["web_name"]) == n or _pn((e.get("first_name") or "")[:1] + e["second_name"]) == n)]
    return hit[0] if len(hit) == 1 else None


def fk_prices(pid, txt):
    """بوست أسعار من القناة -> رسالتنا بنفس الشكل. بنتأكد إن كل اسم+سعر طابق FPL (بنعيد لحد 10 دقايق لو FPL لسه ما حدّثش)."""
    rows = _price_lines(txt)
    if not rows:
        return False
    ok_rows, bad = [], rows
    for attempt in range(6):
        bs = fpl_bootstrap(max_age=0) or fpl_cache.get("bs")
        if bs:
            ok_rows, bad = [], []
            for r in rows:
                (ok_rows if _price_verify(bs, r[1], r[2]) else bad).append(r)
            if not bad:
                break
        time.sleep(120)
    if not ok_rows or len(bad) > max(1, len(rows) // 5):
        log("💷 أسعار القناة %s: مفيش تطابق كفاية مع FPL (%d من %d)، مفيش بوست" % (pid, len(ok_rows), len(rows)))
        return False
    sig = hashlib.md5("|".join(sorted("%s:%s:%d" % r for r in ok_rows)).encode()).hexdigest()
    done = state.setdefault("fk_price_sig", {})
    for k_ in [k_ for k_, t_ in done.items() if time.time() - t_ > 20 * 3600]:
        del done[k_]
    if sig in done:
        return False
    fmt = lambda r: "%s %s £%.1fm" % ("⬆️" if r[0] == "up" else "⬇️", r[1], r[2] / 10.0)
    ups = [fmt(r) for r in ok_rows if r[0] == "up"]
    dns = [fmt(r) for r in ok_rows if r[0] == "down"]
    parts = []
    if ups:
        parts.append("⤴️ ارتفاع أسعار اللاعبين:\n\n" + "\n".join(ups))
    if dns:
        parts.append("⤵️ انخفاض أسعار اللاعبين:\n\n" + "\n".join(dns))
    if not send("\n\n".join(parts), live=True):
        return False
    done[sig] = time.time()
    save_state()
    if bad:
        log("💷 أسعار القناة %s: اتخطّى %d سطر مش متطابق" % (pid, len(bad)))
    return True


def fk_average(pid, txt):
    """بوست الأفريدج من القناة -> بوستنا بصياغتنا (من غير رقم من الموقع). مرة لكل رقم."""
    m = _FK_AVG_POST.search(txt or "")
    if not m:
        return False
    n = int(m.group(1))
    ph = re.search(r"(بعد\s+نهاية[^\n]*?)\s*جبت\s+كام", txt)
    if not ph:
        log("📊 أفريدج القناة %s: مش قادر أقرا التوقيت، مفيش بوست" % pid)
        return False
    ar = re.sub(r"\s+", " ", ph.group(1)).strip()
    done = state.setdefault("fk_avg_done", {})
    for k_ in [k_ for k_, t_ in done.items() if time.time() - t_ > 30 * 3600]:
        del done[k_]
    key = "%d|%s" % (n, ar)
    if key in done:
        return False
    en = ""
    g = re.fullmatch(r"بعد نهاية الجولة (\d+)", ar)
    if g:
        en = "After the end of GW%s" % g.group(1)
    else:
        g = re.fullmatch(r"بعد نهاية اليوم (\S+) من الجولة (\d+)", ar)
        d = {v: k for k, v in _ORD_AR.items()}.get(g.group(1)) if g else None
        if g and d:
            en = "After the end of the %s day of GW%s" % (_ORD_EN[d], g.group(2))
    lines = ["🚨 الأفريدج %d ✅" % n, "", "%s جبت كام نقطة ؟ 🤔" % ar]
    if en:
        lines += ["", "🚨 Average %d ✅" % n, "", "%s, how many points have you got ? 🤔" % en]
    opts = [re.sub(r"\s+", " ", o_).strip() for o_ in re.findall(r"^[ \t]*(\+\d{1,3}\s+\S+|اكتر\s+\S+|أكتر\s+\S+)[ \t]*$", txt, re.M)]
    if not (4 <= len(opts) <= 10):
        opts = list(AVG_OPTS)                          # الاختيارات بنفس مقياس بوست القناة (يوم = +0..+20، جولة كاملة = +10..+80)
    lines += [""] + opts
    if not send("\n".join(lines), live=True):
        return False
    if AVG_POLL:
        tg_call("sendPoll", {"chat_id": bound_chat(), "question": "الأفريدج %d: جبت كام نقطة؟" % n,
                             "options": opts, "is_anonymous": True, "allows_multiple_answers": False, "_nofp": True})
    done[key] = time.time()
    save_state()
    return True


_FK_SCHED_POST = re.compile(r"المؤتمرات\s+الصحفية\s+ليوم\s+(\S+)")
_FK_SCHED_LINE = re.compile(r"^\s*(\S+)\s+(\d{1,2})(?:[.:](\d{2}))?\s*([ap]m)\s*[-–—]\s*([^\n✅❌]+?)\s*(?:[✅❌]\uFE0F?)?\s*$", re.I | re.M)


def fk_schedule(pid, txt):
    """جدول المؤتمرات من القناة (بتوقيت القاهرة) -> بوستنا بصياغتنا: ايموجي + الساعة + اسم المدرب، من غير لينك ولا إشارة للقناة. مرة لكل يوم."""
    head = (txt or "")[:120]
    if "pinned" in head or "تم تثبيت" in head:
        return False
    m = _FK_SCHED_POST.search(txt or "")
    if not m:
        return False
    rows = []
    for g in _FK_SCHED_LINE.finditer(txt):
        emo, hh, mm, ap, mgr = g.group(1), int(g.group(2)), int(g.group(3) or 0), g.group(4).lower(), g.group(5).strip()
        if hh > 12 or not re.search(r"[A-Za-z]", mgr):
            continue
        if ap == "pm" and hh < 12:
            hh += 12
        if ap == "am" and hh == 12:
            hh = 0
        rows.append((hh * 60 + mm, emo, mgr))
    if len(rows) < 3:
        log("📅 جدول مؤتمرات القناة %s: اتقرا %d سطر بس، مفيش بوست" % (pid, len(rows)))
        return False
    cz = _ZI("Africa/Cairo")
    today = datetime.now(cz).date()
    dn = m.group(1).replace("أ", "ا").replace("إ", "ا")
    wd = next((i for i, d_ in enumerate(_PC_AR_D) if d_.replace("أ", "ا").replace("إ", "ا") == dn), None)
    day = next((today + timedelta(days=o) for o in range(0, 7) if wd is not None and (today + timedelta(days=o)).weekday() == wd), None)
    if day is None:
        log("📅 جدول مؤتمرات القناة %s: اليوم مش واضح، مفيش بوست" % pid)
        return False
    done = state.setdefault("fk_sched_done", {})
    for k_ in [k_ for k_, t_ in done.items() if time.time() - t_ > 5 * 86400]:
        del done[k_]
    if day.isoformat() in done:
        return False
    if day == today and datetime.now(cz).hour * 60 + datetime.now(cz).minute > max(r[0] for r in rows) + 180:
        done[day.isoformat()] = time.time()
        return False
    when = "اليوم" if day == today else ("بكرة" if (day - today).days == 1 else "يوم " + _PC_AR_D[day.weekday()])
    bs = fpl_cache.get("bs")
    if not bs:
        return False
    tnames = {t["name"]: t["id"] for t in bs["teams"]}
    crow = []
    for mins, emo, mgr in sorted(rows, key=lambda r: r[0]):
        team = PC_NAME.get(mgr.lower()) or PC_EMOJI.get(emo)
        tid = tnames.get(team)
        if not tid:
            log("📅 جدول مؤتمرات القناة: نادي مش معروف (%s %s)، مفيش كارت" % (emo, mgr))
            return False
        ep = datetime(day.year, day.month, day.day, mins // 60, mins % 60, tzinfo=cz).timestamp()
        crow.append((tid, ep, mgr))
    png = card_pc_schedule(bs, crow, day.isoformat(), foot="أوقات المؤتمرات بتوقيت القاهرة")
    res = send_card_png(png, "🚨🚨 أوقات المؤتمرات الصحفية %s" % when, nofp=True)
    if not (res and res.get("ok")):
        return False
    done[day.isoformat()] = time.time()
    save_state()
    log("📅 نزل جدول المؤتمرات من القناة (%s): %d مؤتمر" % (day.isoformat(), len(rows)))
    return True


def _fk_run_async(fn, pid, txt):
    def _w():
        try:
            fn(pid, txt)
        except Exception as e:
            log("نشر من القناة (%s): %s" % (fn.__name__, e))
    threading.Thread(target=_w, daemon=True).start()


_fk_boot_logged = {"v": False}


def poll_fk_trigger():
    """القناة fantazykings (قرار كريم: مصدر موثوق) بتشتغل كـمؤشر سريع بس: أول ما تنزل حاجة عن جايزة/تشكيلة/إصابة، البوت يفحص مصادره فوراً.
    البوت بينشر أخبار الغياب/العودة بقالب بصياغته (fk_publish) من غير نسخ ولا إشارة للقناة؛ الباقي (جوايز/تشكيلة/أخبار) مؤشر لفحص مصادره."""
    now = time.time()
    if not _hist_ok():
        return                            # التاريخ مجهول: مفيش نشر من القناة (الشك = سكوت)
    if not _fk_boot_logged["v"]:
        _fk_boot_logged["v"] = True
        _pv = next((n for k_, n in (("OPENROUTER_API_KEY", "OpenRouter"), ("GROQ_API_KEY", "Groq"), (GEMINI_KEY_ENV, "Gemini")) if os.environ.get(k_, "").strip()), None)
        log("🎙️ قراءة صور مؤتمرات القناة: %s" % (("مفعّلة (%s)" % _pv) if _pv else "مقفولة (مفيش مفتاح)"))
    if now - state.get("fk_last", 0) < FK_POLL_SEC:
        return
    state["fk_last"] = now
    try:
        posts = _fk_posts()
    except Exception as e:
        log("القناة fantazykings: %s" % e)
        return
    seen = state.setdefault("fk_seen", [])
    first = not state.get("fk_seeded")
    new = [p for p in posts if p[0] not in seen]
    for p in new:
        seen.append(p[0])
    del seen[:-200]
    state["fk_seeded"] = True
    if first or _mute["on"]:
        return
    hit = {"award": 0, "lineup": 0, "news": 0, "price": 0, "tops": 0}
    for pid, ts, txt, _ph in new:
        if ts and now - ts > 20 * 60:
            continue
        if _FK_PRICE_POST.search(txt or "") and (not ts or now - ts < 30 * 60):
            if PRICE_FROM_CHANNEL:
                _fk_run_async(fk_prices, pid, txt)
            continue
        if PC_SCHED_FROM_CHANNEL and _FK_SCHED_POST.search(txt or "") and (not ts or now - ts < 45 * 60):
            _fk_run_async(fk_schedule, pid, txt)
            continue
        if _FK_AVG_POST.search(txt or "") and (not ts or now - ts < 30 * 60):
            if AVG_FROM_CHANNEL:
                _fk_run_async(fk_average, pid, txt)
            continue
        if _FK_PRESS.search(_fk_cap(txt)) and "مؤتمر" in _fk_cap(txt)[:12] and (not ts or now - ts < 45 * 60):
            if _vision_ready():
                threading.Thread(target=_fk_presser_async, args=(pid, txt), daemon=True).start()
            continue
        try:
            if fk_publish(txt, pid):
                state.setdefault("fk_imp_done", {})[str(pid)] = time.time()
                continue
        except Exception as e:
            log("نشر من القناة: %s" % e)
        if not (_FK_PRESS.search(_fk_cap(txt)) or _FK_AVG_POST.search(txt or "") or _FK_PRICE_POST.search(txt or "") or _FK_LINEUP.search(txt or "")):
            _fk_run_async(fk_important, pid, txt)
        if _FK_AWARD.search(txt):
            hit["award"] += 1
        elif _FK_LINEUP.search(txt):
            hit["lineup"] += 1
        elif _FK_PRICE.search(txt):
            hit["price"] += 1
        elif _FK_TOPS.search(txt):
            hit["tops"] += 1
        elif _FK_NEWS.search(txt):
            hit["news"] += 1
    _fk_imp_retry_tick()
    if hit["award"]:
        log("📡 القناة نزّلت خبر جايزة: فحص الجوايز الرسمية فوراً")
        try:
            poll_awards(force=True)
        except Exception as e:
            log("فحص فوري (جوايز): %s" % e)
    if hit["lineup"]:
        state["off_hint_until"] = now + 15 * 60
        state.setdefault("off_last", {}).clear()
        log("📡 القناة نزّلت تشكيلة/أساسيين: فحص التشكيلة الرسمية كل 10 ثواني لمدة 15 دقيقة")
    if hit["price"]:
        log("📡 القناة نزّلت أسعار: فحص فوري لتغييرات وتوقع الأسعار من FPL")
        try:
            bs_ = fpl_bootstrap(max_age=0)
            if bs_ and FPL_PRICES:
                price_tick(bs_)
        except Exception as e:
            log("فحص فوري (أسعار): %s" % e)
    if hit["tops"]:
        log("📡 القناة نزّلت ملكية/كابتن مؤثر: فحص فوري لكروت التوب من FPL")
        try:
            bs_ = fpl_cache.get("bs")
            if bs_ and not _mute["on"]:
                poll_tops(bs_)
        except Exception as e:
            log("فحص فوري (توب): %s" % e)
    if hit["news"]:
        log("📡 القناة نزّلت خبر إصابة/غياب/عاجل: فحص فوري للمصادر")
        try:
            poll_leaks(force=True)
            poll_feeds(force=True)
        except Exception as e:
            log("فحص فوري (أخبار): %s" % e)


_FK_OUT = re.compile(r"(يغيب|غياب|غيابه|مصاب|إصاب[ةه]|اصاب[ةه]|موقوف|إيقاف|ايقاف)")
_FK_SQ = re.compile(r"(خارج القاي[مة]ة|خارج التشكيل|خارج قائمة)")
_FK_BACK = re.compile(r"(عود[ةه]|يعود|رجع|رجوع|موجود في تدريبات|شارك في تدريبات|عاد للتدريبات)")
_FK_DOUBT = re.compile(r"(مشكوك)")
_FK_SKIP = re.compile(r"(؟|\?|معاك|مش معاك|كم لاعب|توقعوا|صوتوا|ريأكشن|للتصويت|vote)")
_FK_NORM_CACHE = {}


def _ar_norm(t):
    t = re.sub(r"[\u064B-\u0652\u0640]", "", t or "")
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    return t.strip()


def _fk_name_index(bs):
    """{اسم عربي مطبّع: لاعيب FPL} للأسامي الفريدة بس، من القاموس العربي (من غير تخمين)."""
    key = id(bs)
    if key in _FK_NORM_CACHE:
        return _FK_NORM_CACHE[key]
    idx = {}
    for e in bs["elements"]:
        a = NAME_AR_EXTRA.get(e["web_name"]) or PLAYER_AR.get(e["web_name"])
        if not a or len(a) < 4:
            continue
        k_ = _ar_norm(a)
        idx.setdefault(k_, []).append(e)
    out = {k_: v[0] for k_, v in idx.items() if len(v) == 1}
    _FK_NORM_CACHE.clear()
    _FK_NORM_CACHE[key] = out
    return out


def _team_hot_ids(bs):
    """فرق الماتشات اللي لسه ما بدأتش في الجولة المفتوحة (نفس قاعدة التسريبات)، أو None لو الشباك مقفول."""
    if not leak_window_open(bs):
        return None
    gw, fx = _leak_target_gw(bs)
    if gw is None:
        return None
    now_ = datetime.now(timezone.utc)
    hot = set()
    for f in fx:
        ko = f.get("kickoff_time")
        if f.get("event") != gw or not ko or f.get("finished") or f.get("finished_provisional"):
            continue
        try:
            k_ = datetime.fromisoformat(ko.replace("Z", "+00:00"))
        except Exception:
            continue
        if k_ > now_:
            hot.add(f["team_h"]); hot.add(f["team_a"])
    return hot


def _fk_lineup_stale(txt, bs):
    """بوست تشكيلة/جاهزية كل اللاعيبة اللي فيه فرقهم بدأت أو خلصت: ممنوع (كريم 6 ديسمبر)."""
    t_ = _ar_norm(txt or "")
    if not (_FK_LINEUP.search(t_) or _FK_STRONG_OUT.search(t_) or _FK_WEAK_OUT.search(t_) or _FK_PLAY.search(t_) or _FK_BENCHW.search(t_)):
        return False
    idx = _fk_name_index(bs)
    ws = set(re.findall(r"[\u0600-\u06FF]+", t_))
    teams = {idx[w]["team"] for w in ws if w in idx}
    return _teams_all_started(teams, bs)


_FK_STRONG_OUT = re.compile(r"(يغيب|غياب|هيغيب|سيغيب|غايب|غائب|موقوف|ايقاف|مستبعد|خارج (?:القايمه|القائمه|التشكيل|حسابات|الحسابات)|لن (?:يلعب|يشارك|يكون|يظهر)|مش (?:هيلعب|هيشارك|جاهز)|غير جاهز|بعيد عن)")
_FK_WEAK_OUT = re.compile(r"(مصاب|اصابه|الاصابه)")
_FK_RETURN = re.compile(r"(عوده|يعود|رجع|رجوع|تعافي|شفي|شفاء|تدريبات|تدريب)")
_FK_PLAY = re.compile(r"(يلعب|هيلعب|سيلعب|يشارك|هيشارك|سيشارك|اساسي|يبدا|هيبدا|سيبدا|جاهز|لائق|متاح)")
_FK_BENCHW = re.compile(r"(دكه|الدكه|احتياط|بديل)")
_FK_DOUBTW = re.compile(r"(مشكوك|غير مؤكد|موقفه غامض|في الشك)")
_FK_LEANW = re.compile(r"(المرجح|مرجح|الاحتمال الاكبر|الاكبر|غالبا|الارجح|من المتوقع|متوقع|اقرب)")


def _fk_clause_status(c):
    """حالة جملة عربية من القناة: (حالة، ملاحظة) أو None. حالة = ok/out/doubt، ملاحظة = lean_ok/lean_out/bench/None. 'مشكوك' بس لو مفيش ترجيح."""
    n = _ar_norm(c)
    strong = bool(_FK_STRONG_OUT.search(n))
    weak = bool(_FK_WEAK_OUT.search(n))
    lean = bool(_FK_LEANW.search(n))
    if _FK_BENCHW.search(n) and not strong:
        return ("out", "bench")
    if strong:
        return ("out", "lean_out" if (lean or _FK_DOUBTW.search(n)) else None)
    if _FK_RETURN.search(n) and (weak or not _FK_DOUBTW.search(n)) and not _FK_DOUBTW.search(n):
        return ("ok", "lean_ok" if ("تدريب" in n or lean) else None)
    if _FK_DOUBTW.search(n):
        if lean and _FK_PLAY.search(n):
            return ("ok", "lean_ok")
        if lean and weak:
            return ("out", "lean_out")
        return ("doubt", None)
    if weak:
        return ("out", "lean_out" if lean else None)
    if _FK_PLAY.search(n):
        return ("ok", "lean_ok" if lean else None)
    return None


_FK_REVIEW = re.compile(r"(المركز الأول|المركز الثاني|المركز الثالث|نجم الجولة|ترتيب الادمنز|ترتيب الإدمنز|بنش بوست|بينش بوست|كابتن)")


def fk_publish(txt, pid=None):
    """أي تسريب/خبر جاهزية من القناة (طلب كريم 4 ديسمبر): بياخد كل جملة لوحدها (لاعيب معروف بالاسم العربي + حالتها هي)، وينزل بصيغتنا:
    هيلعب ✅ / مش هيلعب ❌ / على الدكة / غالبًا ...، ومشكوك بس لو مفيش ترجيح. من غير نسخ ولا إشارة للقناة. بيرجع True لو نزل."""
    if not _hist_ok():
        return False
    if not txt or len(txt) > 700 or _FK_SKIP.search(txt) or _FK_REVIEW.search(txt):
        return False
    bs = fpl_cache.get("bs")
    if not bs:
        return False
    idx = _fk_name_index(bs)

    def _players(t_):
        f_ = {}
        for w in set(re.findall(r"[\u0600-\u06FF]+", _ar_norm(t_))):
            e_ = idx.get(w)
            if e_:
                f_[e_["id"]] = e_
        return list(f_.values())
    rows = []
    cls_ = [c for c in re.split(r"[\n\.،؛;|]+|\s[-–—]\s", txt) if c.strip()]
    for cl in cls_:
        pl = _players(cl)
        stt = _fk_clause_status(cl) if pl else None
        if pl and stt:
            rows += [(e, stt) for e in pl]
    if not rows and len(cls_) == 1:      # الحالة بترجع للاعيب الوحيد في نص واحد بس؛ من غير ما ننسب حالة لاعيب للاعيب تاني في بوست تاني
        pl = _players(txt)
        stt = _fk_clause_status(txt) if len(pl) == 1 else None
        if stt:
            rows = [(pl[0], stt)]
    if not rows:
        return False
    odt = _official_done_teams() | _started_teams()
    if odt:
        rows = [(e, st) for e, st in rows if e["team"] not in odt]                    # التشكيلة الرسمية نزلت أو الماتش بدأ: مفيش كلام تاني عن التشكيلة
    if not rows:
        return True
    hot = _team_hot_ids(bs)
    if hot is None:
        return False
    sg = state.setdefault("av_sig", {})                  # نفس سجل التكرار بتاع تسريبات البوت: خبر واحد لكل (لاعيب, حالة) في الاتجاهين
    now_ = time.time()
    with _av_lock:
        new, seen = [], set()
        for e, (st, nt) in rows:
            if e["team"] not in hot or e["id"] in seen:
                continue
            seen.add(e["id"])
            key = "%s:%s" % (e["id"], "bench" if nt == "bench" else st)
            if key in sg or (st in ("out", "doubt") and nt != "bench" and ("%s:out" % e["id"] in sg or "%s:doubt" % e["id"] in sg)):
                continue
            new.append((e, st, nt, key))
        if not new:
            return False
        for e, st, nt, key in new:
            sg[key] = now_
            if nt:
                _AV_NOTE[e["id"]] = (nt, now_)
    cap = avail_text(bs, [(e, st) for e, st, _n, _k in new])
    if not cap:
        return False
    cap = _ar_names_fix(cap)
    try:
        if any(st == "out" and nt != "bench" and float(e.get("selected_by_percent") or 0) >= 10 for e, st, nt, _k in new):
            cap = "🚨 عاجل\n" + cap
    except Exception:
        pass
    if len(new) == 1:
        res = send_photo(str(new[0][0]["code"]), cap)
        ok_ = bool(res and res.get("ok"))
    else:
        ok_ = bool(send(cap, live=True))
    if ok_:
        state["last_post"] = time.time()
        log("📰 خبر نزل: %s" % cap.replace("\n", " / ")[:120])
        return True
    with _av_lock:
        for _e, _s, _n, k_ in new:
            sg.pop(k_, None)
    return False


_FK_IMP_SKIP = re.compile(r"(؟|\?|تصويت|صوتوا|ريأكشن|اللهم|دعاء|صباح الخير|مساء الخير|تصبحوا|ترتيب|انتظرونا|الساعة \d|http|@|t\.me|اعلان|إعلان|للاشتراك|اشترك)")
_FK_IMP_BAD = re.compile(r"(فانتازي كينجز|ملوك الفانتازي|fantasy kings|fantazykings|القناة|t\.me|http|@|\bFKG)", re.I)
_FK_IMP_PROMPT = ("You filter and rewrite posts from an Arabic Fantasy Premier League Telegram channel for another channel. "
                  "Decide if the post is IMPORTANT news about the Premier League or FPL: awards or award nominations, player records or milestones, "
                  "manager sacked/appointed, official club or league decisions, injury or availability news, FPL rules/deadline/chip/price news, any official fantasy-relevant fact. "
                  "NOT important: greetings, prayers, polls, quizzes, teasers, ads, standings, memes, vague stats trivia, predictions without a fact, opinions. "
                  "If important, write ONE short headline in simple Egyptian-friendly Arabic in YOUR OWN words, max 140 characters, starting with one fitting emoji. "
                  "Use only facts present in the post, keep names and numbers exactly, add nothing. Never mention any channel, source, link or username. "
                  'Reply with JSON only: {"important": true|false, "headline": "..."}. Post:\n')


def _fk_llm_text(prompt, txt):
    """موديل نصي مجاني بس (OpenRouter :free) مع تراجع عند الازدحام (429): فاصل قصير بين الموديلات وجولة موديلات مجانية إضافية. من غير مفتاح أو من غير موديل مجاني: None."""
    k = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not k:
        return None
    base = [m for m in [os.environ.get("OPENROUTER_MODEL", "").strip(), "google/gemma-4-31b-it:free", "google/gemma-4-26b-a4b-it:free"] if m and m.endswith(":free")]
    ms = base + [m for m in _fk_free_models(base) if m not in base][:3]
    for model in ms:
        if model in _BAD_MODELS or time.time() - _RATE_MODELS.get(model, 0) < 300:
            continue
        body = {"model": model, "temperature": 0, "max_tokens": 400, "response_format": {"type": "json_object"},
                "messages": [{"role": "user", "content": prompt + txt[:1500]}]}
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json", "Authorization": "Bearer " + k, "X-Title": "koora-bot"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode())
            out = _json_loose(d["choices"][0]["message"]["content"])
            if isinstance(out, dict):
                return out
        except urllib.error.HTTPError as e:
            log("قراءة بوست القناة (%s): %s" % (model, e))
            if e.code == 429:
                _RATE_MODELS[model] = time.time()
                time.sleep(8)
            elif e.code in (400, 404):
                _BAD_MODELS.add(model)
        except Exception as e:
            log("قراءة بوست القناة (%s): %s" % (model, e))
    return None


def _fk_gw_ok(txt, bs):
    """ممنوع أي حاجة عن الجولة الجاية قبل ما الحالية تخلص."""
    try:
        cur = next((e for e in bs["events"] if e.get("is_current")), None)
        nxt = next((e for e in bs["events"] if e.get("is_next")), None)
        allowed = set()
        if cur:
            allowed.add(cur["id"])
        if cur and cur.get("finished") and nxt:
            allowed.add(nxt["id"])
        if not cur and nxt:
            allowed.add(nxt["id"])
        for g in re.findall(r"(?:الجول[ةه]|GW|Gw|gw)\s*(\d{1,2})", txt or ""):
            if int(g) > max(allowed or {0}):
                return False
    except Exception:
        pass
    return True


def _fk_pub_like(bs, txt):
    """كشف سريع (من غير نشر) إن البوست خبر لاعيب/حالات — ده مسار fk_publish، فميصلحش يدخل طابور أخبار fk_important."""
    if not txt or len(txt) > 700 or _FK_SKIP.search(txt):
        return False
    idx = _fk_name_index(bs)
    pl = {}
    for w in set(re.findall(r"[\u0600-\u06FF]+", _ar_norm(txt))):
        e_ = idx.get(w)
        if e_:
            pl[e_["id"]] = e_
    return bool(pl) and bool(_fk_clause_status(txt))


def _fk_award_fallback(bs, txt):
    """قالب واضح من غير موديل لما الموديلات زحمة: بوست فوز بجايزة فيه لاعب واحد معروف. أي شك (أكتر من لاعب، جايزة مدرب، صيغة مش واضحة) = None وسكوت."""
    t = txt or ""
    if "يفوز" not in t or ("جايزة" not in t and "جائزة" not in t) or "مدرب" in t:
        return None
    idx = _fk_name_index(bs)
    pl = {}
    for w in set(re.findall(r"[\u0600-\u06FF]+", _ar_norm(t))):
        e_ = idx.get(w)
        if e_:
            pl[e_["id"]] = e_
    if len(pl) != 1:
        return None
    e = next(iter(pl.values()))
    nm = _name_ar(e)
    mon = re.search(r"شهر\s+([أ-ي]{3,})", t)
    if "الدوري" in t:
        return ("🏆 %s يفوز بجايزة لاعب شهر %s في الدوري" % (nm, mon.group(1))) if mon else ("🏆 %s يفوز بجايزة لاعب الشهر في الدوري" % nm)
    club = _tn(bs, e["team"])
    if not club:
        return None
    return ("🏆 %s يفوز بجايزة لاعب شهر %s في %s" % (nm, mon.group(1), club)) if mon else ("🏆 %s يفوز بجايزة لاعب الشهر في %s" % (nm, club))


def _fk_imp_retry_tick():
    """طابور إعادة محاولة بوستات القناة اللي زحمة الموديلات منعت صياغتها: بنحاول بتباعد متزايد لحد ساعة، وبعدين بنسجل التخطي بصوت عالي."""
    if _mute["on"]:
        return
    rq = state.get("fk_imp_retry") or {}
    if not rq:
        return
    now = time.time()
    dirty = False
    for pid, ent in list(rq.items()):
        if now - ent.get("t0", now) > 3 * 3600 or ent.get("n", 0) >= 12:
            log("❗ بوست من القناة اتخطى نهائيًا بعد 3 ساعات من المحاولات (الموديلات المجانية زحمة)")
            state.setdefault("fk_imp_done", {})[str(pid)] = now
            lost = state.setdefault("fk_imp_lost", [])
            lost.append({"t": now, "txt": (ent.get("txt") or "")[:400]})
            del lost[:-10]
            rq.pop(pid, None)
            try:
                oid = state.get("owner_id")
                if oid:
                    send("❗ تنبيه: بوست مهم محتمل من القناة اتخطى نهائيًا بعد 3 ساعات محاولات (الموديلات المجانية زحمة).\nنصه الأصلي لو حابب تنزله بنفسك بصياغتنا:\n" + (ent.get("txt") or "")[:350], chat=oid)
            except Exception as e:
                log("تنبيه المالك: %s" % e)
            dirty = True
            continue
        if now < ent.get("next", 0) or now - ent.get("run", 0) < 150:
            continue
        ent["n"] = ent.get("n", 0) + 1
        ent["run"] = now
        ent["next"] = now + min(600, 120 * ent["n"])
        dirty = True
        _fk_run_async(fk_important, pid, ent.get("txt", ""))
    if dirty:
        save_state()


def fk_important(pid, txt):
    """أي حاجة مهمة تخص الفانتازي/البريميرليغ تنزل على القناة (جايزة، ترشيح، رقم قياسي، حكم، خبر رسمي): بتنزل فوراً بصياغتنا (موديل مجاني يعيد الكتابة)،
    من غير ذكر القناة ولا لينك ولا نسخ نص أو صورة. أي شك في الرد = مفيش بوست."""
    if _mute["on"]:
        return False
    rq = state.setdefault("fk_imp_retry", {})
    if len(txt or "") < 25 or _FK_IMP_SKIP.search(txt):
        rq.pop(str(pid), None)
        return False
    bs = fpl_cache.get("bs")
    if not bs:
        return False
    if not _hist_ok():
        rq.pop(str(pid), None)
        return False
    if _fk_lineup_stale(txt, bs):
        rq.pop(str(pid), None)
        return False                      # كلام تشكيلة/جاهزية عن ماتش بدأ أو خلص: ممنوع
    if not _fk_gw_ok(txt, bs):
        rq.pop(str(pid), None)
        return False
    if _is_price_prediction(txt):
        rq.pop(str(pid), None)
        log("📰 توقع سعر، مفيش بوست: %s" % (txt or "")[:70])
        return False
    if not _pl_relevant(txt, bs):
        rq.pop(str(pid), None)
        log("📰 خبر بره البريميرليج، مفيش بوست: %s" % (txt or "")[:70])
        return False
    done = state.setdefault("fk_imp_done", {})
    for k_ in [k_ for k_, t_ in done.items() if time.time() - t_ > 3 * 86400]:
        del done[k_]
    if str(pid) in done:
        rq.pop(str(pid), None)
        return False
    hr = [t_ for t_ in state.setdefault("fk_imp_hr", []) if time.time() - t_ < 3600]
    state["fk_imp_hr"] = hr
    if len(hr) >= 12:
        if str(pid) not in rq:
            rq[str(pid)] = {"t0": time.time(), "n": 0, "txt": (txt or "")[:1600]}
        return False
    out = None
    for _try in range(3):
        out = _fk_llm_text(_FK_IMP_PROMPT, txt)
        if out:
            break
        time.sleep(20)   # الموديلات المجانية زحمة (429): بنعيد المحاولة بدل ما البوست يضيع
    if not out:
        fb = _fk_award_fallback(bs, txt)
        if fb:
            out = {"important": True, "headline": fb}
    if not out:
        if str(pid) not in rq:
            rq[str(pid)] = {"t0": time.time(), "n": 0, "txt": (txt or "")[:1600]}
        log("📰 بوست مهم من القناة: الموديلات المجانية مشغولة، محفوظ في طابور إعادة المحاولة")
        save_state()
        return False
    rq.pop(str(pid), None)
    hr.append(time.time())
    done[str(pid)] = time.time()
    if out.get("important") is not True:
        return False
    hl = re.sub(r"\s+", " ", str(out.get("headline") or "")).strip()
    if not (8 <= len(hl) <= 200) or _FK_IMP_BAD.search(hl) or not _AR.search(hl):
        log("📰 بوست مهم من القناة: العنوان مرفوض")
        return False
    src_digits = set(re.findall(r"\d+", _ar_norm(txt).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))))
    if any(d_ not in src_digits for d_ in re.findall(r"\d+", hl)):
        log("📰 بوست مهم من القناة: رقم مش موجود في الأصل، مفيش بوست")
        return False
    hl = _one_urgent_prefix(_ar_names_fix(hl))
    if _story_evt_block(hl + " " + txt, bs):
        log("📰 نفس الحدث نزل قبل كده، مفيش بوست: %s" % hl[:80])
        return False
    if _story_player_block(hl + " " + txt, bs):
        log("📰 نفس اللاعب ونفس نوع الخبر نزل قبل كده، مفيش بوست: %s" % hl[:80])
        return False
    sig = set(w for w in re.findall(r"[\w]+", _ar_norm(hl)) if len(w) > 2)
    last = state.setdefault("fk_imp_last", [])
    for old in last:
        if sig and len(sig & set(old)) / float(len(sig | set(old))) > 0.6:
            return False
    last.append(sorted(sig)); del last[:-25]
    idx = _fk_name_index(bs)
    ws = set(re.findall(r"[\u0600-\u06FF]+", _ar_norm(hl + " " + txt)))
    found = {idx[w]["id"]: idx[w] for w in ws if w in idx}
    res = None
    if len(found) == 1:
        try:
            res = award_post(txt, title=hl)              # خبر جايزة = كارت احتفالي
        except Exception as e:
            log("كارت الجايزة (القناة): %s" % e)
        if not (res and res.get("ok")):
            res = send_photo(str(next(iter(found.values()))["code"]), hl)
    if not (res and res.get("ok")):
        res = {"ok": bool(send(hl, live=True))}
    if res.get("ok"):
        state["last_post"] = time.time()
        save_state()
        log("📰 مهم من القناة: %s" % hl[:100])
        return True
    return False


OFFICIAL_WIN_MIN = 100    # الفحص بيبدأ قبل الماتش بـ100 دقيقة (في أندية بتعلن بدري)
OFFICIAL_GAP_SEC = 20     # أقل فاصل بين فحصين لنفس الماتش (كريم 5 ديسمبر: أسرع نشر للرسمية)


def _official_lineup_tick(bs, fx_all, now):
    """بيفحص التشكيلة الرسمية للماتشات اللي قربت (من 90 دقيقة قبل الماتش لحد 5 دقايق بعد)، وينزل كارت واحد لكل ماتش. بيرجع True لو نزل كارت."""
    if _mute["on"]:
        return False
    od_ = state.setdefault("off_done", {})
    ol_ = state.setdefault("off_last", {})
    for fx in sorted(fx_all, key=lambda f: f.get("kickoff_time") or ""):
        if fx.get("finished") or not fx.get("kickoff_time") or str(fx["id"]) in od_:
            continue
        mins = (_kick(fx) - now).total_seconds() / 60.0
        hint_ = state.get("off_hint_until", 0) > time.time()
        if not (-5 <= mins <= (OFFICIAL_WIN_MIN + (15 if hint_ else 0))) or time.time() - ol_.get(str(fx["id"]), 0) < (10 if hint_ else OFFICIAL_GAP_SEC):
            continue
        ol_[str(fx["id"])] = time.time()
        try:
            oxi = official_xi(bs, fx)
        except Exception as e:
            log("تشكيلة رسمية: %s" % e)
            oxi = None
        if not oxi:
            continue
        if not lineup_claim("off_done", fx["id"]):
            continue
        try:
            post_predicted(bs, fx, fx_all, oxi)
            log("✅ تشكيلة رسمية: %s - %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])))
        except Exception as e:
            log("تشكيلة رسمية (كارت): %s" % e)
        save_state()
        return True
    return False


def poll_match_cards(bs):
    """كروت لايف (مش داخل حد الساعة): مجموعة واحدة في كل نداء. فلتر وقت عشان ما يتعادش القديم بعد ريستارت."""
    recap_boot(bs)
    st = state.setdefault("mc_done", {})
    now = datetime.now(timezone.utc)
    try:
        _flag_track(bs)
    except Exception as e:
        log("متابعة الحالات: %s" % e)
    for k_ in [k_ for k_ in st if time.time() - st[k_] > 5 * 86400]:
        del st[k_]
    fx_all = http_get_json(FPL + "fixtures/") or []
    cur = next((e for e in bs["events"] if e.get("is_current")), None)
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    live = None
    try:
        _snap_transfers(bs, cur)
    except Exception:
        pass

    def livedata(gw):
        nonlocal live
        if live is None:
            live = _live_pts(gw)
        return live

    def mark(k):
        st[k] = time.time()
        save_state()
    # 0) كارت التشكيلة المتوقعة لكل الجولة: قبل الديدلاين بحوالي ساعة (من 80 لحد 40 دقيقة)
    if nxt and nxt.get("deadline_time"):
        dl_left = (datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) - now).total_seconds() / 3600.0
        if 0.65 <= dl_left <= 1.35 and "gp:%d" % nxt["id"] not in st:
            mark("gp:%d" % nxt["id"])
            try:
                pngs = card_gw_roundup(bs, nxt["id"], fx_all)
            except Exception as e:
                log("تشكيلة الجولة المتوقعة: %s" % e)
                pngs = []
            for i_, pn in enumerate(pngs):
                send_card_png(pn, "🩺 ملخص الإصابات · الجولة %d" % nxt["id"] if i_ == 0 else "")
                time.sleep(2)
            if pngs:
                _mark_sched()
                return
    # 0c) مرشحين الكابتن: من ساعة وربع لساعة قبل الديدلاين، مرة واحدة
    if nxt and nxt.get("deadline_time") and not _mute["on"]:
        _dlc = (datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) - now).total_seconds() / 3600.0
        if 0.9 <= _dlc <= 1.6 and ("cc:%d" % nxt["id"]) not in st and time.time() - state.get("sched_last", 0) >= 600:
            mark("cc:%d" % nxt["id"])
            try:
                _png_c = card_captain_cands(bs, nxt["id"], fx_all)
                if _png_c:
                    send_card_png(_png_c, "👑 مرشحين الكابتن · الجولة %d" % nxt["id"])
                    _mark_sched()
            except Exception as e:
                log("مرشحين الكابتن: %s" % e)
    try:
        poll_potmw(bs)
    except Exception as e:
        log("لاعب الأسبوع: %s" % e)
    # 0a) التشكيلة الرسمية: اتنقلت لدالة لوحدها (_official_lineup_tick) بتتنده من هنا ومن لوب سريع كل ~20 ثانية
    try:
        if _official_lineup_tick(bs, fx_all, now):
            return
    except Exception as e:
        log("تشكيلة رسمية (تيك): %s" % e)
    # 0b) ملغي (كريم 5 ديسمبر): المتوقعة كانت بتنزل مرتين بتصميمين مختلفين (ده وpredxi_deadline_tick) — المسار الوحيد دلوقتي ألبوم الملعب 🔮
    # 1+3) بعد كل ماتش: نقاط + BPS (خلال 9 ساعات من البداية)
    for fx in sorted(fx_all, key=lambda f: f.get("kickoff_time") or ""):
        if not fx.get("kickoff_time") or not (fx.get("finished") or fx.get("finished_provisional")):
            continue
        age = (now - _kick(fx)).total_seconds() / 3600.0
        if age > 9 or age < 1.6:
            continue
        nm = "%s × %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"]))
        if "m:%d" % fx["id"] not in st:
            mark("m:%d" % fx["id"])
            png = card_match_points(bs, fx, livedata(fx["event"]))
            if png:
                send_card_png(png, "⚽ نقاط الماتش · " + nm)
                return
        if "b:%d" % fx["id"] not in st:
            png = card_match_bps(bs, fx)
            if png:
                mark("b:%d" % fx["id"])
                send_card_png(png, "🎯 البونص · " + nm)
                return
    # 2) أفضل لاعيبة اليوم: بعد ما كل ماتشات اليوم (بتوقيت القاهرة) تخلص، بشرط ماتشين فأكتر
    byday = {}
    for fx in fx_all:
        if fx.get("kickoff_time"):
            byday.setdefault(_kick(fx).astimezone(_ZI("Africa/Cairo")).date().isoformat(), []).append(fx)
    for day, fxs in sorted(byday.items()):
        if len(fxs) < 2 or "d:" + day in st or not all(f.get("finished") or f.get("finished_provisional") for f in fxs):
            continue
        last = max(_kick(f) for f in fxs)
        age = (now - last).total_seconds() / 3600.0
        if 2.0 <= age <= 20:
            mark("d:" + day)
            png = card_day_best(bs, fxs, livedata(fxs[0]["event"]), day)
            if png:
                send_card_png(png, "🌟 أفضل لاعيبة اليوم")
                return
    # 4) فحص الكابتن: لما الجولة كلها تخلص (محتاج عينة التوب المحفوظة)
    for ev in [e for e in (cur, ) if e]:
        gw = ev["id"]
        gfx = [f for f in fx_all if f.get("event") == gw]
        if gfx and all(f.get("finished") or f.get("finished_provisional") for f in gfx) and "c:%d" % gw not in st \
                and str(gw) in state.get("tops_cap", {}) and (now - max(_kick(f) for f in gfx)).total_seconds() < 30 * 3600:
            mark("c:%d" % gw)
            png = card_captain_check(bs, gw, livedata(gw), state["tops_cap"][str(gw)])
            if png:
                send_card_png(png, "©️ فحص الكابتن · الجولة %d" % gw)
                return
    # 5) انتقالات الجولة: بعد الديدلاين بنص ساعة. العدادات بتتصفّر بعد الديدلاين، فالكارت بيشتغل من لقطة ما قبل الديدلاين (أو بيسكت لو مفيش أرقام)
    if cur and cur.get("deadline_time") and not state.get("no_hist"):
        since = time.time() - datetime.fromisoformat(cur["deadline_time"].replace("Z", "+00:00")).timestamp()
        if 1800 <= since <= 10 * 3600 and "t:%d" % cur["id"] not in st:
            mark("t:%d" % cur["id"])
            for inn in (True, False):
                png = card_transfers(bs, cur["id"], inn)
                if png:
                    send_card_png(png, "🔁 انتقالات الجولة %d" % cur["id"])
                    time.sleep(2)
            return
    # 7) بعد ما الجولة تخلص: أفضل مديرين (توب 10K) + متصدرين الموسم
    if cur and not state.get("no_hist"):
        gw = cur["id"]
        gfx = [f for f in fx_all if f.get("event") == gw]
        gdone = gfx and all(f.get("finished") or f.get("finished_provisional") for f in gfx) and (now - max(_kick(f) for f in gfx)).total_seconds() < 30 * 3600 \
            and (now - max(_kick(f) for f in gfx)).total_seconds() > 3 * 3600
        if gdone and "bm:%d" % gw not in st and not _tops["running"]:
            mark("bm:%d" % gw)
            png = card_best_managers(bs, gw)
            if png:
                send_card_png(png, "🏅 أفضل مديرين الجولة %d" % gw)
                return
        if gdone and "sl:%d" % gw not in st:
            mark("sl:%d" % gw)
            for key, ttl, cp in (("goals_scored", "هدّافين الموسم", "⚽"), ("assists", "أكتر صنّاع أهداف", "🅰️"), ("clean_sheets", "أكتر نظافة شباك", "🧤")):
                png = card_season_leaders(bs, key, ttl)
                if png:
                    send_card_png(png, "%s %s" % (cp, ttl))
                    time.sleep(2)
            return
    # 6) معاينة الماتش: من 12 لحد 4 ساعات قبل البداية
    for fx in ([] if True else sorted(fx_all, key=lambda f: f.get("kickoff_time") or "")):          # ملغي: كريم شال كروت المعاينة
        if fx.get("finished") or not fx.get("kickoff_time") or "p:%d" % fx["id"] in st:
            continue
        left = (_kick(fx) - now).total_seconds() / 3600.0
        if 4 <= left <= 12:
            mark("p:%d" % fx["id"])
            send_card_png(card_preview(bs, fx, fx_all), "🔎 معاينة · %s × %s" % (_tn(bs, fx["team_h"]), _tn(bs, fx["team_a"])))
            return


def _seed_scheduled():
    """تشغيل جديد من غير حالة: كل كارت مجدول/بعد-الماتش شباكه مفتوح دلوقتي نعتبره نزل (من غير نشر)، عشان ما يتعادش بعد ريستارت Render."""
    if state.get("seeded_sched") or not FRESH_BOOT:
        return
    bs = fpl_cache.get("bs") or fpl_bootstrap()
    if not bs:
        return
    now = datetime.now(timezone.utc)
    fx_all = http_get_json(FPL + "fixtures/") or []
    pd = state.setdefault("pred_done", {})
    st = state.setdefault("mc_done", {})
    t_ = time.time()
    for fx in fx_all:
        if not fx.get("kickoff_time"):
            continue
        age = (now - _kick(fx)).total_seconds() / 3600.0
        if 1.25 <= -age <= 6:
            pd[str(fx["id"])] = t_
        if 4 <= -age <= 12:
            st["p:%d" % fx["id"]] = t_
        if (fx.get("finished") or fx.get("finished_provisional")) and 1.6 <= age <= 9:
            st["m:%d" % fx["id"]] = t_
            st["b:%d" % fx["id"]] = t_
    byday = {}
    for fx in fx_all:
        if fx.get("kickoff_time"):
            byday.setdefault(_kick(fx).astimezone(_ZI("Africa/Cairo")).date().isoformat(), []).append(fx)
    for day, fxs in byday.items():
        if all(f.get("finished") or f.get("finished_provisional") for f in fxs) and (now - max(_kick(f) for f in fxs)).total_seconds() < 20 * 3600:
            st["d:" + day] = t_
    cur = next((e for e in bs["events"] if e.get("is_current")), None)
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    if cur:
        gw = cur["id"]
        gfx = [f for f in fx_all if f.get("event") == gw and f.get("kickoff_time")]
        if gfx and all(f.get("finished") or f.get("finished_provisional") for f in gfx) and (now - max(_kick(f) for f in gfx)).total_seconds() < 30 * 3600:
            for k_ in ("c:%d" % gw, "bm:%d" % gw, "sl:%d" % gw):
                st[k_] = t_
        if cur.get("deadline_time"):
            since = t_ - datetime.fromisoformat(cur["deadline_time"].replace("Z", "+00:00")).timestamp()
            if since >= 1800:
                st["t:%d" % gw] = t_
            if since >= 600:
                state.setdefault("tops_done", {})[str(gw)] = t_
    if nxt and nxt.get("deadline_time"):
        dl_left = (datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) - now).total_seconds() / 3600.0
        if dl_left <= 1.35:
            st["gp:%d" % nxt["id"]] = t_
        if dl_left <= 0.9:      # الشباك اتقفل خلاص: بس ساعتها نعتبرها نزلت. جوه الشباك بنسيبها تنزل (الأسوأ تكرار مش فوات)
            for fx in fx_all:
                if fx.get("event") == nxt["id"]:
                    pd[str(fx["id"])] = t_
    state["seeded_sched"] = True
    save_state()
    log("🔇 سجّلت الكروت المجدولة اللي شباكها مفتوح كأنها نزلت (عشان ما تتعادش بعد الريستارت)")


def poll_fantasy_extra():
    """جدول زمني حوالين الديدلاين. غير اللايف: حد أقصى 2 في الساعة وبينهم فاصل. اللايف (تشكيلات، مساهمات، بونص، مؤتمرات، أخبار) مش داخل هنا."""
    if _mute["on"]:
        try:
            _seed_scheduled()
        except Exception as e:
            log("تسجيل المجدول: %s" % e)
        return                       # نافذة الكتم بعد التشغيل: ما نستهلكش كروت مجدولة (كانت هتضيع من غير ما تنزل)
    try:
        poll_predicted()                 # لايف: مش داخل حد الساعة
    except Exception as e:
        log("متوقعة: %s" % e)
    try:
        predxi_deadline_tick()
        scorer_deadline_tick()          # كارت المرشحين للتسجيل (تقدير xG) قبل الديدلاين
    except Exception as e:
        log("متوقعة قبل الديدلاين: %s" % e)
    bs = fpl_bootstrap()
    if not bs or not (CARDS and ensure_cards()):
        return
    try:
        poll_tops(bs)
        poll_match_cards(bs)
    except Exception as e:
        log("كروت الماتشات: %s" % e)
    nxt = next((e for e in bs["events"] if e.get("is_next")), None)
    if not nxt or not nxt.get("deadline_time"):
        return
    recap_boot(bs)
    gw, prev = nxt["id"], _prev_gw(bs)
    left = (datetime.fromisoformat(nxt["deadline_time"].replace("Z", "+00:00")) - datetime.now(timezone.utc)).total_seconds() / 3600.0
    if left <= 0:
        return
    now = time.time()
    st = state.setdefault("fx_sched", {"done": {}, "posts": [], "boot": False})
    if not st.get("boot"):
        st["boot"] = True
        if FRESH_BOOT:       # تشغيل جديد من غير حالة: اللي فتح من أكتر من 3 ساعات نعتبره نزل
            for key, kind, op, cl, fn, cap in FX_PLAN:
                if kind == "pre" and op - left > 3:
                    st["done"]["%d:%s" % (gw, key)] = now
    st["posts"] = [t for t in st["posts"] if now - t < 3600]
    if len(st["posts"]) >= FX_MAX_PER_HOUR:
        return
    for key, kind, op, cl, fn, cap in FX_PLAN:
        k = "%d:%s" % (gw, key)
        if st["done"].get(k):
            continue
        if now - state.get("sched_last", 0) < (FX_POST_GAP_MIN if kind == "post" else FX_MIN_GAP_MIN) * 60:
            continue
        if kind == "pre" and not (cl <= left <= op):
            continue
        if kind == "pre" and cur_gw_open(bs):
            continue                       # جولة حالية شغالة: مفيش كروت للجولة الجاية
        if kind == "post" and (not prev or prev < MIN_GW or left < 3 or left > 24 * 7):
            continue
        st["done"][k] = now
        try:
            save_state()
            remote_backup(force=True)      # مرة واحدة: يتسجل في الجيست قبل الإرسال
        except Exception as e:
            log("حفظ قبل الإرسال: %s" % e)
        if key in ("doubt3", "avail", "doubt1"):       # v56: نص ✅/⚠️/❌ بدل الكارت
            try:
                txt_ = fpl_doubts_text(bs, key)
            except Exception as e:
                log("نص الجاهزية: %s" % e)
                txt_ = None
            if txt_:
                send(txt_)
                st["posts"].append(now)
                _mark_sched()
                save_state()
                return
            continue
        try:
            png = fn(bs, gw, prev)
        except Exception as e:
            log("كارت %s: %s" % (key, e))
            png = None
        if not png:
            continue
        caption = cap % (prev if kind == "post" and "%d" in cap else gw) if "%d" in cap else cap
        if isinstance(png, list):
            for i_, one in enumerate(png):
                send_card_png(one, caption if i_ == 0 else "")
                time.sleep(2)
        else:
            send_card_png(png, caption)
        st["posts"].append(now)
        _mark_sched()
        save_state()
        log("🗓️ كارت مجدول نزل: %s (باقي %.1f ساعة على الديدلاين)" % (key, left))
        return
    # ترتيب اللايف: الأعلى نقاطًا كل ~45 دقيقة أثناء الماتشات (مش محسوب في حد الساعة)
    try:
        cur = next((e for e in bs["events"] if e.get("is_current")), None)
        if cur and not cur.get("finished") and now - st.get("live_top", 0) > 45 * 60:
            fxs = http_get_json(FPL + "fixtures/?event=%d" % cur["id"]) or []
            if any(f.get("started") and not (f.get("finished") or f.get("finished_provisional")) for f in fxs):
                st["live_top"] = now
                png = card_live_top(bs, cur["id"])
                if png:
                    send_card_png(png, "🔥 الأعلى نقاطًا الآن · الجولة %d" % cur["id"])
    except Exception as e:
        log("ترتيب لايف: %s" % e)


# ----------------------- كارت التشكيلة الرسمية (من ESPN rosters، بيظهر قبل الماتش بحوالي ساعة) -----------------------
_POS_DEPTH = {"G": 0, "GK": 0, "SW": 1, "CD": 1, "CB": 1, "D": 1, "LB": 1, "RB": 1, "LWB": 1.2, "RWB": 1.2, "DM": 2, "CDM": 2, "CM": 3, "M": 3,
              "LM": 3.5, "RM": 3.5, "AM": 4, "CAM": 4, "LW": 4.5, "RW": 4.5, "SS": 4.7, "F": 5, "CF": 5, "ST": 5, "LF": 5, "RF": 5}


def _pos_key(abbr):
    base = (abbr or "").upper().split("-")[0]
    side = 0 if (abbr or "").upper().endswith("-L") or base.startswith("L") and base not in ("LB",) and False else 1
    a = (abbr or "").upper()
    x = 0 if (a.endswith("-L") or a in ("LB", "LM", "LW", "LWB", "LF")) else 2 if (a.endswith("-R") or a in ("RB", "RM", "RW", "RWB", "RF")) else 1
    return _POS_DEPTH.get(base, 3), x


def lineup_rows(roster, formation):
    st = [p for p in roster if p.get("starter")]
    gk = [p for p in st if ((p.get("position") or {}).get("abbreviation") or "").upper() in ("G", "GK")][:1]
    rest = [p for p in st if p not in gk]
    rest.sort(key=lambda p: _pos_key((p.get("position") or {}).get("abbreviation")))
    try:
        counts = [int(x) for x in re.findall(r"\d+", formation or "")]
    except Exception:
        counts = []
    if sum(counts) != len(rest):
        counts = [4, 4, 2] if len(rest) == 10 else [len(rest)]
    rows, i = [gk], 0
    for c in counts:
        grp = rest[i:i + c]
        grp.sort(key=lambda p: _pos_key((p.get("position") or {}).get("abbreviation"))[1])
        rows.append(grp)
        i += c
    return rows


def _fpl_player_ar(bs, tname, ath):
    tid = next((t["id"] for t in bs["teams"] if t["name"] in CLUB_ALIASES and any(w in tname.lower() for w in CLUB_ALIASES[t["name"]][1])), None)
    last = _norm_name(ath.get("lastName") or ath.get("shortName") or "")
    if tid and last:
        for e in bs["elements"]:
            if e["team"] == tid and (_norm_name(e["web_name"]) == last or _norm_name(e["second_name"]) == last or last in _norm_name(e["second_name"]).split()):
                return _name_ar(e)
    return ath.get("shortName") or ath.get("displayName") or ""


def card_lineup(bs, ro_home, ro_away, hname, aname, when=""):
    from PIL import ImageDraw
    W, H = 1080, 1500
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    _t(d, (540, 80), "التشكيلة الرسمية", "b", 56, C_GREEN, "mm")
    sub = "%s × %s" % (team_disp({"displayName": hname, "shortDisplayName": hname}), team_disp({"displayName": aname, "shortDisplayName": aname}))
    _t(d, (540, 140), sub + ((" · " + when) if when else ""), "r", 30, C_MUTE, "mm")
    img = _panel(img, (24, 190, 1056, H - 30), outline=C_GREEN, radius=36)
    d = ImageDraw.Draw(img)
    d.line((24, 845, 1056, 845), fill=(255, 255, 255, 90), width=3)

    def draw(ro, name, top):
        nonlocal img, d
        rows = lineup_rows(ro.get("roster") or [], ro.get("formation"))
        n = len(rows)
        y0, y1 = (295, 775) if top else (1345, 925)
        _yl = 232 if top else 1432
        _t(d, (600, _yl), team_disp({"displayName": name, "shortDisplayName": name}), "b", 32, C_GOLD, "rm")
        _t(d, (625, _yl), (ro.get("formation") or "").replace("-", " - "), "b", 30, C_WHITE, "lm")
        for ri, row in enumerate(rows):
            y = y0 + (y1 - y0) * ri / max(1, n - 1)
            k = len(row)
            for ci, p in enumerate(row):
                x = 24 + (1032) * (ci + 0.5) / k
                col = (255, 255, 255)
                d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(255, 205, 60) if ri == 0 else (0, 200, 110))
                _t(d, (x, y), str(p.get("jersey") or ""), "b", 26, (30, 10, 50), "mm")
                nm = _fpl_player_ar(bs, name, p.get("athlete") or {})
                _t(d, (x, y + 46), nm, "b", _fit(nm, "b", 26, int(1032 / max(k, 4)) - 6, 16), C_WHITE, "mm")
    draw(ro_away, aname, True)
    draw(ro_home, hname, False)
    return _png(img)


for _rg in ("card_tops_rows", "card_tops_chips", "card_top10", "card_market", "card_pred_duo", "card_pred_poster",
            "card_lineup", "card_xi", "card_list", "card_text", "card_status", "card_cs", "card_preview",
            "card_season_leaders", "card_best_managers", "card_gw_roundup", "card_transfers"):
    if _rg in globals():
        globals()[_rg] = _render_guard(globals()[_rg])
del _rg


def main():
    global CHAT_ID
    global state
    if CLOUD:
        start_web()
        threading.Thread(target=_self_ping_loop, daemon=True).start()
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
    if CHAT_ID and str(CHAT_ID).startswith("@"):
        _r = _tg_call_raw("getChat", {"chat_id": CHAT_ID})
        if _r and _r.get("ok"):
            CHAT_ID = str(_r["result"]["id"])
            log("اسم القناة اتحوّل لرقمها: " + CHAT_ID)
        else:
            print("❌ مش قادر أوصل للقناة %s. اتأكد إن البوت أدمن فيها واسمها صح." % CHAT_ID)
            sys.exit(1)
    if CHAT_ID and os.environ.get("REBIND_CHAT") == "1" and state.get("bound") and str(state.get("chat_id")) != str(CHAT_ID):
        state["chat_id"], state["bound"] = str(CHAT_ID), True
        save_state()
        log("🔁 اتغير الربط للـCHAT_ID الجديد (REBIND_CHAT=1)")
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

    _mute["until"] = time.time() + MUTE_MIN * 60
    if FRESH_BOOT:
        log("🔇 تشغيل جديد من غير حالة: الفقرات هتسجّل اللي موجود بس لمدة %d دقايق (الماتشات الحية والمؤتمرات بتنزل عادي)" % MUTE_MIN)
    disc = {"t": 0}

    def body_live():
        if not bound_chat():
            return
        _mute["on"] = False
        now = time.time()
        active = [(k, v) for k, v in state["matches"].items() if not v.get("done")]
        for name, fn, flag in (("fpl_live", poll_live_fpl, FPL_DC_ALERT), ("deadline", poll_deadline, FPL_DEADLINE),
                               ("gw_cards", poll_gw_cards, True), ("keepalive", poll_keepalive, True)):
            if not flag:
                continue
            _beat()
            try:
                fn()
            except Exception as e:
                log("%s: %s" % (name, e))
        status["last_poll"] = time.time()
        if not active:
            log("مفيش ماتشات متابعة دلوقتي، بستنى...")

    def body_match():
        """متابعة الماتشات في لوب لوحده وسريع (كان جوه لوب بطيء فيه كروت وفحوصات تانية)."""
        if not bound_chat():
            return
        _mute["on"] = False
        now = time.time()
        if now - disc["t"] > DISCOVER_MINUTES * 60:
            discover()
            disc["t"] = now
            save_state()
        _beat()
        def _one(eid, info):
            if time.time() - (info.get("busy_t") or 0) < 180:
                return              # بل: بول تاني لنفس الماتش لسه شغال، ممنوع بولين في نفس الوقت (كان بيكرر نفس الحدث)
            info["busy_t"] = time.time()
            try:
                poll_match(eid, info)
            except Exception as e:
                log("ماتش %s: %s" % (eid, e))
            finally:
                info["busy_t"] = 0
        ths = [threading.Thread(target=_one, args=(k, v), daemon=True) for k, v in list(state["matches"].items()) if not v.get("done")]
        for t in ths:           # كل الماتشات الشغالة بتتتابع مع بعض في نفس اللحظة
            t.start()
        for t in ths:
            t.join(timeout=60)

    def body_fpl_live():
        """لايف بديل: لو ESPN مش بيرد، الأحداث (بداية/أهداف/كروت/نهاية) بتنزل من فيد FPL نفسه."""
        if not bound_chat():
            return
        _mute["on"] = False
        try:
            poll_fallback_live()
        except Exception as e:
            log("بديل اللايف: %s" % e)

    def body_news():
        if not bound_chat():
            return
        _mute["on"] = FRESH_BOOT and time.time() < _mute["until"] and not _catchup()
        if state.get("catchup_done") is None and time.time() - _BOOT_T > CATCHUP_WIN:
            state["catchup_done"] = True
            save_state()
        if state.get("pc_lock_v") not in (2, 3, 4, 5, 6):
            state["pc_lock_v"] = 2
            for k_ in ("presser_club", "presser_sig", "pc_posted", "ps_try", "presser_prev"):
                state.pop(k_, None)
            save_state()
            log("تصفير أقفال المؤتمرات القديمة: الأندية اللي ليها محتوى هتنزل مرة واحدة بس")
        if state.get("pc_lock_v") in (2, 3, 4):
            # كروت ليفربول/بورنموث/يونايتد (3:28-3:29) نزلت من برفيو مش من مؤتمر حقيقي: نفتح أقفالهم عشان الكارت الحقيقي ينزل بعد المؤتمر
            try:
                bs_ = fpl_cache.get("bs") or fpl_bootstrap()
                bad = {str(t_["id"]) for t_ in bs_["teams"] if t_["name"] in ("Liverpool", "Man Utd", "Chelsea", "Everton", "Aston Villa")}
                if bad:
                    for k_ in ("presser_club", "ps_try"):
                        for b_ in bad:
                            (state.get(k_) or {}).pop(b_, None)
                    for b_ in bad:
                        (state.get("presser_sig", {}).get("t") or {}).pop(b_, None)
                    for lst_ in (state.get("pc_posted") or {}).values():
                        for b_ in bad:
                            if int(b_) in lst_:
                                lst_.remove(int(b_))
                    state["pc_lock_v"] = 5
                    state["ps_try"] = {}          # الفحص يشتغل فورًا لكل الأندية
                    _pn_cache.clear()
                    save_state()
                    log("فتحت أقفال مؤتمرات ليفربول/بورنموث/يونايتد (نزلوا بالغلط)")
            except Exception as e:
                log("فتح الأقفال: %s" % e)
        if state.get("pc_lock_v") == 5:
            # طلب كريم (3 ديسمبر 4:28): بورنموث وسندرلاند وكوفنتري مؤتمراتهم حصلت وكروتهم ما نزلتش صح: نفتح أقفالهم مرة واحدة
            try:
                bs_ = fpl_cache.get("bs") or fpl_bootstrap()
                bad = {str(t_["id"]) for t_ in bs_["teams"] if t_["name"] in ("Bournemouth", "Sunderland", "Coventry", "Coventry City")}
                if bad:
                    for k_ in ("presser_club", "ps_try"):
                        for b_ in bad:
                            (state.get(k_) or {}).pop(b_, None)
                    for b_ in bad:
                        (state.get("presser_sig", {}).get("t") or {}).pop(b_, None)
                    for lst_ in (state.get("pc_posted") or {}).values():
                        for b_ in bad:
                            if int(b_) in lst_:
                                lst_.remove(int(b_))
                    state["pc_lock_v"] = 6
                    _pn_cache.clear()
                    save_state()
                    log("فتحت أقفال مؤتمرات بورنموث/سندرلاند/كوفنتري (مرة واحدة)")
            except Exception as e:
                log("فتح الأقفال 6: %s" % e)
        if state.get("boot_sig") != BUILD_SIG:
            state["boot_sig"] = BUILD_SIG
            log("🚀 البيلد الشغال: %s" % BUILD_SIG)
            try:
                posts_ = []          # كريم 6 ديسمبر: ممنوع إعادة نشر بوستات القناة بعد أي تحديث (كانت دي سبب التكرار)
                bs_ = fpl_bootstrap()
                now_ = time.time()
                rq_ = state.setdefault("fk_imp_retry", {})
                done_ = state.setdefault("fk_imp_done", {})
                n_rec = 0
                for pid_, ts_, txt_, _ph_ in posts_:
                    sp_ = str(pid_)
                    if not txt_ or sp_ in done_ or sp_ in rq_ or (ts_ and now_ - ts_ > 3600):
                        continue
                    if len(txt_) < 25 or _FK_IMP_SKIP.search(txt_):
                        continue
                    if _FK_PRICE_POST.search(txt_) or _FK_SCHED_POST.search(txt_) or _FK_AVG_POST.search(txt_) or _FK_LINEUP.search(txt_):
                        continue
                    if _FK_PRESS.search(_fk_cap(txt_)) and "مؤتمر" in _fk_cap(txt_)[:12]:
                        continue
                    if bs_ and _fk_pub_like(bs_, txt_):
                        continue
                    rq_[sp_] = {"t0": ts_ or now_, "n": 0, "txt": txt_[:1600]}
                    n_rec += 1
                if n_rec:
                    log("📰 استرجاع بعد التحديث: %d بوست من القناة اتحط في طابور إعادة المحاولة" % n_rec)
                    save_state()
            except Exception as e:
                log("استرجاع بوستات القناة: %s" % e)
            try:
                dropped = 0
                for qn in ("feed_queue", "leak_queue"):
                    q = state.get(qn) or []
                    keep = [it for it in q if it.get("presser_only") or (_catchup() and it.get("pub") and it["pub"] >= CATCHUP_FROM)]
                    dropped += len(q) - len(keep)
                    state[qn] = keep
                if dropped:
                    log("أول تشغيل بعد تحديث: اتسجّل %d عنصر قديم بصمت (ممنوع فلوود)" % dropped)
                save_state()
            except Exception as e:
                log("تنضيف الطابور: %s" % e)
        if not _hist_ok():
            return                        # التاريخ مجهول: كل الفقرات غير الحية مقفولة (الشك = سكوت)
        for name, fn, flag in (("fpl_news", poll_fpl_news, FPL_NEWS), ("captain", poll_captain, CAPTAIN_POLL),
                               ("stats", poll_stat_of_day, FPL_STATS), ("leaks", poll_leaks_all, LEAKS),
                               ("news_feed", poll_news_feed, NEWS_FEED), ("awards", poll_awards, True), ("club_potm", poll_club_potm, True),
                               ("matchups", poll_matchups, True), ("fantasy_extra", poll_fantasy_extra, True),
                               ("fdr", poll_fdr, True)):
            if not flag:
                continue
            _mute["on"] = FRESH_BOOT and time.time() < _mute["until"] and not _catchup()
            _beat()
            try:
                fn()
            except Exception as e:
                log("%s: %s" % (name, e))
        _mute["on"] = False

    def body_presser():
        if not bound_chat():
            return
        if not _hist_ok():
            return
        # بعد تشغيل من غير حالة: أول PRESSER_SEED_MIN دقيقة الفحص بيسجّل اللي موجود بس (من غير نشر) عشان مؤتمرات النهارده ما تتعادش. بعدها أي محتوى/لاعيب جديد بينزل فورًا.
        _mute["on"] = FRESH_BOOT and time.time() < _mute["until"] - MUTE_MIN * 60 + PRESSER_SEED_MIN * 60
        poll_presser_sweep()
        try:
            poll_pc_backfill()
        except Exception as e:
            log("تعويض المؤتمرات: %s" % e)
        if False and not _mute["on"]:        # كان بيرمي خطأ كل دورة (_mute.get) وما اشتغلش أبداً: فضل مقفول عشان ما ينزّلش حاجة محدّش طلبها
            try:
                poll_historic()
            except Exception as e:
                log("لحظات تاريخية: %s" % e)

    def body_lineup():
        """لوب خفيف كل 20 ثانية لفحص التشكيلة الرسمية بس (قبل ما كان جوه لوب الـ60 ثانية)."""
        if not bound_chat():
            return
        _mute["on"] = False
        bs_ = fpl_cache.get("bs")
        if not bs_ or not (CARDS and ensure_cards()):
            return
        try:
            poll_fk_trigger()
        except Exception as e:
            log("مؤشر القناة: %s" % e)
        fx_ = _cached(("fxall_lu",), 90, lambda: http_get_json(FPL + "fixtures/") or [])
        if not fx_:
            return
        _official_lineup_tick(bs_, fx_, datetime.now(timezone.utc))

    def body_fast():
        """مسار سريع: أهداف وكروت من 365Scores كل FAST_POLL_SEC ثواني (ESPN بيكمّل ويأكد لو 365 وقع)."""
        if not bound_chat():
            return
        _mute["on"] = False
        try:
            price_fast()
        except Exception as e:
            log("الأسعار (سريع): %s" % e)
        ths = []
        for k, v in list(state["matches"].items()):
            if v.get("done") or not v.get("synced"):
                continue
            def _f(eid=k, info=v):
                try:
                    poll_fast365(eid, info)
                except Exception as e:
                    log("المسار السريع %s: %s" % (eid, e))
            t_ = threading.Thread(target=_f, daemon=True)
            t_.start()
            ths.append(t_)
        for t_ in ths:
            t_.join(timeout=30)

    loops = {"match": (body_match, MATCH_POLL_SEC), "fast": (body_fast, FAST_POLL_SEC), "fpllive": (body_fpl_live, 20), "live": (body_live, POLL_SECONDS), "news": (body_news, 20), "presser": (body_presser, 60), "lineup": (body_lineup, 20)}
    gens = {}
    STALL = 420

    def runner(name, gen):
        _tl_name.name = name
        body, every = loops[name]
        while gens[name] == gen:
            _hb[name] = time.time()
            try:
                body()
            except Exception as e:
                log("خطأ مؤقت (%s): %s" % (name, e))
            end = time.time() + every
            while time.time() < end and gens[name] == gen:
                _hb[name] = time.time()
                time.sleep(1)

    def start(name):
        gens[name] = gens.get(name, 0) + 1
        _hb[name] = time.time()
        threading.Thread(target=runner, args=(name, gens[name]), daemon=True).start()

    for nm in loops:
        start(nm)
    last_health = 0
    _main_tick = {"t": time.time()}
    try:
        socket.setdefaulttimeout(45)
    except Exception:
        pass

    def _hard_watchdog():
        # نبض كل دقيقة، ولو اللوب الرئيسي واقف أكتر من 10 دقايق نعمل خروج عشان Render يعيد التشغيل
        while True:
            time.sleep(60)
            age = time.time() - _main_tick["t"]
            log("💓 نبض: اللوب الرئيسي آخر حركة من %ds" % age)
            if age > 600:
                log("⛔ اللوب الرئيسي واقف، خروج لإعادة التشغيل")
                try:
                    save_state()
                except Exception:
                    pass
                os._exit(1)
    threading.Thread(target=_hard_watchdog, daemon=True).start()
    while True:
        _main_tick["t"] = time.time()
        try:
            get_updates(wait=15)
        except Exception as e:
            log("خطأ مؤقت (تليجرام): %s" % e)
            time.sleep(5)
        now = time.time()
        for nm in loops:                       # حارس: أي لوب ساكت أكتر من 7 دقايق بيتعاد تشغيله
            if now - _hb.get(nm, now) > STALL:
                log("⚠️ لوب %s واقف من %d ثانية، بعيد تشغيله" % (nm, now - _hb[nm]))
                start(nm)
        if now - last_health > 300:
            last_health = now
            log("صحة البوت: " + " | ".join("%s آخر نبض من %ds" % (nm, now - _hb.get(nm, now)) for nm in loops))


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


if __name__ == "__main__":
    main()
