from __future__ import annotations
import sys
import os

import asyncio
import json
import random
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from rich.text import Text
from textual import events
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Footer, Input, Label, Markdown, Static

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
MEMORY_PATH = APP_DIR / "memory.json"
DEFAULT_USER_ROLE = "Explorer"
DEFAULT_BOT_NAME = "DEVCHAT"

VIBE_MODE = "spicy"
UI_LANG = "en"
UI_THEME = "cyber"

THEMES: dict[str, dict[str, str]] = {
    "cyber": {
        "accent": "#38bdf8",
        "accent_hover": "#7dd3fc",
        "bot_accent": "#8b5cf6",
        "user_bg": "#0f243e",
        "user_label": "#7dd3fc",
        "bot_label": "#c4b5fd",
    },
    "emerald": {
        "accent": "#34d399",
        "accent_hover": "#6ee7b7",
        "bot_accent": "#10b981",
        "user_bg": "#062c22",
        "user_label": "#6ee7b7",
        "bot_label": "#a7f3d0",
    },
    "amber": {
        "accent": "#fbbf24",
        "accent_hover": "#fcd34d",
        "bot_accent": "#f97316",
        "user_bg": "#2b1d07",
        "user_label": "#fde68a",
        "bot_label": "#fed7aa",
    },
    "rose": {
        "accent": "#fb7185",
        "accent_hover": "#fda4af",
        "bot_accent": "#e879f9",
        "user_bg": "#2d0b18",
        "user_label": "#fecdd3",
        "bot_label": "#f5d0fe",
    },
}

UI_STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "brand": "⚡ DEVCHAT",
        "ready": "🟢 READY",
        "thinking": "⏳ THINKING...",
        "telemetry_title": "📊 VAULT TELEMETRY",
        "commands_title": "⌨️ SLASH COMMANDS",
        "shortcuts_title": "🎛️ SHORTCUTS",
        "placeholder": "Type your message or /command here...",
        "send": "🚀 Send ↵",
        "skip_splash": "⚡ Enter DEVCHAT ↵",
        "welcome": "🌐 Multi-language interface active (**{lang}**). 📚 **{count}** offline entries loaded. Type below, press **Enter**, or tap a quick action! ✨",
        "lang_switched": "🌍 Interface language switched to **{lang}** and saved to `memory.json`! ✅",
        "lang_usage": "Usage: `/lang [en|ur|ps|ar]` (English, Urdu, Pashto, Arabic)",
        "vibe_switched": "🌶️ Vibe set to **{vibe}** and saved to `memory.json`! ✨",
        "no_matches": "🔍 No matches found for **`{term}`**.",
        "no_notes": "🗒️ No saved notes yet.",
        "saved_note": "📌 Saved note: *{note}* ✅",
    },
    "ur": {
        "brand": "◈ ڈیو چیٹ (DEVCHAT)",
        "ready": "● تیار",
        "thinking": "◐ سوچ رہا ہے...",
        "telemetry_title": "والٹ شماریات",
        "commands_title": "کمانڈز",
        "shortcuts_title": "شارٹ کٹس",
        "placeholder": "یہاں پیغام یا /کمانڈ لکھیں...",
        "send": "بھیجیں ↵",
        "skip_splash": "DEVCHAT میں جائیں ↵",
        "welcome": "کثیر لسانی انٹرفیس فعال (**{lang}**). **{count}** آف لائن اندراجات موجود ہیں۔ نیچے لکھیں یا کوئیک بٹن دبائیں۔",
        "lang_switched": "انٹرفیس کی زبان **{lang}** پر تبدیل اور `memory.json` میں محفوظ کر دی گئی۔",
        "lang_usage": "استعمال: `/lang [en|ur|ps|ar]` (انگریزی، اردو، پشتو، عربی)",
        "vibe_switched": "انداز **{vibe}** پر سیٹ اور `memory.json` میں محفوظ ہو گیا۔",
        "no_matches": "**`{term}`** کے لیے کوئی نتیجہ نہیں ملا۔",
        "no_notes": "ابھی کوئی نوٹ محفوظ نہیں ہے۔",
        "saved_note": "نوٹ محفوظ ہو گیا: *{note}*",
    },
    "ps": {
        "brand": "◈ ډیو چیټ (DEVCHAT)",
        "ready": "● چمتو",
        "thinking": "◐ فکر کوي...",
        "telemetry_title": "د والټ مالومات",
        "commands_title": "کمانډونه",
        "shortcuts_title": "شارټ کټونه",
        "placeholder": "دلته پیغام یا /کمانډ ولیکئ...",
        "send": "ولېږئ ↵",
        "skip_splash": "DEVCHAT ته ننوځئ ↵",
        "welcome": "ګڼ ژبی انٹرفیس فعال شو (**{lang}**). **{count}** آفلاین لیکنې شته دي. لاندې ولیکئ یا تڼۍ کېکاږئ.",
        "lang_switched": "د انٹرفیس ژبه **{lang}** ته بدله شوه او په `memory.json` کې خوندي شوه.",
        "lang_usage": "کارونه: `/lang [en|ur|ps|ar]` (انګلیسي، اردو، پښتو، عربي)",
        "vibe_switched": "سټایل **{vibe}** ته بدل شو او په `memory.json` کې خوندي شو.",
        "no_matches": "د **`{term}`** لپاره هېڅ پایله ونه موندل شوه.",
        "no_notes": "تر اوسه هېڅ یادښت خوندي شوی نه دی.",
        "saved_note": "یادښت خوندي شو: *{note}*",
    },
    "ar": {
        "brand": "◈ ديف شات (DEVCHAT)",
        "ready": "● جاهز",
        "thinking": "◐ جاري المعالجة...",
        "telemetry_title": "إحصاءات المخزن",
        "commands_title": "الأوامر",
        "shortcuts_title": "الاختصارات",
        "placeholder": "اكتب رسالتك أو /أمر هنا...",
        "send": "إرسال ↵",
        "skip_splash": "دخول DEVCHAT ↵",
        "welcome": "تم تفعيل الواجهة متعددة اللغات (**{lang}**). تم تحميل **{count}** مدخلات دون اتصال.",
        "lang_switched": "تم تغيير لغة الواجهة إلى **{lang}** وحفظها في `memory.json`.",
        "lang_usage": "الاستخدام: `/lang [en|ur|ps|ar]` (الإنجليزية، الأردية، البشتو، العربية)",
        "vibe_switched": "تم ضبط النمط على **{vibe}** وحفظه في `memory.json`.",
        "no_matches": "لم يتم العثور على نتائج لـ **`{term}`**.",
        "no_notes": "لا توجد ملاحظات محفوظة بعد.",
        "saved_note": "تم حفظ الملاحظة: *{note}*",
    },
}


def t(key: str, **kwargs: Any) -> str:
    pack = UI_STRINGS.get(UI_LANG, UI_STRINGS["en"])
    template = pack.get(key, UI_STRINGS["en"].get(key, key))
    return template.format(**kwargs) if kwargs else template


RTL_LANGS = {"ur", "ps", "ar"}


def is_rtl_lang(lang: str | None = None) -> bool:
    code = (lang or UI_LANG).lower()
    return code in RTL_LANGS



COMMON_TYPOS: dict[str, str] = {
    "inecurate": "inaccurate",
    "recieve": "receive",
    "seperate": "separate",
    "occured": "occurred",
    "untill": "until",
    "wich": "which",
    "thier": "their",
    "teh": "the",
    "adn": "and",
    "becuase": "because",
    "definately": "definitely",
    "enviroment": "environment",
    "fuction": "function",
    "paramater": "parameter",
    "paramaters": "parameters",
    "algoritm": "algorithm",
    "algoritms": "algorithms",
    "secuity": "security",
    "netwrok": "network",
    "databse": "database",
    "mesage": "message",
    "messsage": "message",
    "writting": "writing",
    "commmand": "command",
    "commmands": "commands",
    "feautre": "feature",
    "feautres": "features",
    "lets": "let's",
    "im": "I'm",
    "dont": "don't",
    "cant": "can't",
    "wont": "won't",
    "isnt": "isn't",
    "arent": "aren't",
    "doesnt": "doesn't",
    "didnt": "didn't",
}


def suggest_sentence_correction(sentence: str) -> tuple[bool, str, list[str]]:
    raw = " ".join(sentence.strip().split())
    if not raw or raw.startswith("/") or len(raw.split()) < 3:
        return False, raw, []

    notes: list[str] = []
    words = raw.split(" ")
    fixed_words: list[str] = []

    for w in words:
        PUNCT_CHARS = ".,!?;:" + chr(39) + "()"
        stripped = w.strip(PUNCT_CHARS)
        prefix = w[: len(w) - len(w.lstrip(PUNCT_CHARS))]
        suffix = w[len(w.rstrip(PUNCT_CHARS)) :]
        low = stripped.lower()

        if low in COMMON_TYPOS:
            replacement = COMMON_TYPOS[low]
            if stripped and stripped[0].isupper() and replacement and replacement[0].islower():
                replacement = replacement[0].upper() + replacement[1:]
            notes.append(f"`{stripped}` → `{replacement}`")
            fixed_words.append(f"{prefix}{replacement}{suffix}")
        elif low == "i":
            notes.append("`i` → `I`")
            fixed_words.append(f"{prefix}I{suffix}")
        else:
            fixed_words.append(w)

    candidate = " ".join(fixed_words)
    candidate = candidate.replace(" of so if ", " so that if ").replace(" of so ", " so that ")
    if " of so " in raw.lower() or " of so if " in raw.lower():
        notes.append("phrasing `of so` → `so that`")

    if candidate and candidate[0].islower():
        candidate = candidate[0].upper() + candidate[1:]
        notes.append("capitalized first letter")

    if candidate and candidate[-1] not in ".!?":
        candidate = candidate + "."
        notes.append("added ending punctuation")

    changed = candidate != raw
    return changed, candidate, notes


def speak_offline(message: str, lang: str = "en") -> tuple[bool, str]:
    clean = " ".join(
        line.lstrip("#*>-`• ").strip()
        for line in message.splitlines()
        if line.strip()
    )
    if not clean:
        return False, "Nothing to speak."
    clean = clean[:320]

    voice_map = {
        "en": "en",
        "ur": "ur",
        "ps": "ps",
        "ar": "ar",
    }
    lang_code = voice_map.get(lang.lower(), "en")

    if shutil.which("espeak-ng"):
        try:
            subprocess.Popen(
                ["espeak-ng", "-v", lang_code, clean],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True, f"🔊 Spoke via `espeak-ng` (`{lang_code}`)."
        except Exception as exc:
            return False, f"⚠️ `espeak-ng` error: {exc}"

    if shutil.which("espeak"):
        try:
            subprocess.Popen(
                ["espeak", clean],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True, "🔊 Spoke via `espeak`."
        except Exception as exc:
            return False, f"⚠️ `espeak` error: {exc}"

    if shutil.which("spd-say"):
        try:
            subprocess.Popen(
                ["spd-say", clean],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True, "🔊 Spoke via `spd-say`."
        except Exception as exc:
            return False, f"⚠️ `spd-say` error: {exc}"

    return False, "🔇 No offline TTS engine found (`espeak-ng`, `espeak`, or `spd-say`). Install with `sudo apt install espeak-ng`."



LOGO_LINES = [
    "██████╗  ███████╗ ██╗   ██╗  ██████╗ ██╗  ██╗  █████╗  ████████╗",
    "██╔══██╗ ██╔════╝ ██║   ██║ ██╔════╝ ██║  ██║ ██╔══██╗ ╚══██╔══╝",
    "██║  ██║ █████╗   ██║   ██║ ██║      ███████║ ███████║    ██║   ",
    "██║  ██║ ██╔══╝   ╚██╗ ██╔╝ ██║      ██╔══██║ ██╔══██║    ██║   ",
    "██████╔╝ ███████╗  ╚████╔╝  ╚██████╗ ██║  ██║ ██║  ██║    ██║   ",
    "╚═════╝  ╚══════╝   ╚═══╝    ╚═════╝ ╚═╝  ╚═╝ ╚═╝  ╚═╝    ╚═╝   ",
]

PALETTE = [
    "#38bdf8",
    "#60a5fa",
    "#a78bfa",
    "#f472b6",
    "#fb7185",
    "#fbbf24",
    "#34d399",
    "#22d3ee",
]

SPICY_INTROS = [
    "🔥 Alright, check this out — ",
    "⚡ Easy one. ",
    "🎯 Here is the real deal: ",
    "🗄️ Straight from the local vault: ",
    "🚀 Boom — got you covered: ",
]

SPICY_OUTROS = [
    "\n\n*🛡️ Clean, offline, zero cloud drama.*",
    "\n\n*💬 Drop another question whenever you are ready.*",
    "\n\n*👨‍💻 Keep that terminal cooking.*",
    "\n\n*📡 No Wi-Fi needed for that one.*",
]

SPICY_FALLBACKS = [
    "My offline scrolls are drawing a blank on that one. Teach me with `/teach topic | kw1, kw2 | reply` or try `/search <word>`.",
    "Not in my local brain yet—and I refuse to hallucinate. Drop `/teach` to wire it into my `data/` vault.",
    "Zero hits in the offline archive. Try `/search <word>` or teach me with `/teach topic | kw1, kw2 | reply`.",
]

FALLBACK_RESPONSES = [
    "No matching entry found in the offline knowledge base. Use `/search <term>` or `/teach topic | kw1, kw2 | answer`.",
    "I do not have an offline answer for that yet. Try another keyword or add a JSON pack under `data/`.",
]



SHADED_ANIMAL_FRAMES: list[list[str]] = [
    [
        r"  /\_/\   ░░▒▒▓▓██",
        r" ( o.o )  ▒▓▓████▓",
        r"  > ^ <   ░▒▓▓██▓▒",
        r" /|   |\  ░░▒▓▓▓▒░",
        r"(_|   |_)  ░░▒▒▒░░",
    ],
    [
        r"  /\_/\   ▒▓▓████▓",
        r" ( ^.^ )  ▓▓█████▓",
        r"  > ~ <   ▒▓▓██▓▒░",
        r"  |\ /|   ░▒▓▓▓▒░░",
        r" (_| |_)   ░░▒▒░░░",
    ],
    [
        r"  /\_/\   ▓▓█████▓",
        r" ( -.- )  ▓████▓▓▒",
        r"  > ^ <   ▓▓██▓▒░░",
        r" /|   |\  ▒▓▓▓▒░░░",
        r"(_|   |_)  ░▒▒░░░░",
    ],
]

SPINNER_GLYPHS = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]



WAVE_CHARS = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]




ASCII_SHADE_RAMP = " .:-=+*#%@"


def _seed_from_prompt(prompt: str) -> int:
    total = 0
    for idx, ch in enumerate(prompt.encode("utf-8")):
        total = (total * 131 + ch * (idx + 7)) & 0xFFFFFFFF
    return total or 0xA5A5A5A5


def generate_cli_art(prompt: str, width: int = 44, height: int = 14) -> str:
    seed = _seed_from_prompt(prompt)
    pal = THEMES.get(UI_THEME, THEMES["cyber"])
    accent = pal["accent"]
    lines: list[str] = []
    for y in range(height):
        row_chars: list[str] = []
        for x in range(width):
            nx = (x / max(1, width - 1)) * 2.0 - 1.0
            ny = (y / max(1, height - 1)) * 2.0 - 1.0
            dist = (nx * nx + ny * ny) ** 0.5
            wave = ((x * 3 + y * 5 + (seed % 29)) * 7 + int(dist * 19)) % len(ASCII_SHADE_RAMP)
            if y == 0 or y == height - 1:
                ch = "-" if x not in (0, width - 1) else "+"
            elif x == 0 or x == width - 1:
                ch = "|"
            else:
                ch = ASCII_SHADE_RAMP[wave]
            row_chars.append(ch)
        lines.append("".join(row_chars))
    return "\n".join(lines)


def write_png_file(prompt: str, out_dir: Path = Path("data/generated_images")) -> Path:
    import struct
    import zlib

    out_dir.mkdir(parents=True, exist_ok=True)
    slug = "".join(ch.lower() if ch.isalnum() else "_" for ch in prompt.strip())[:32].strip("_") or "cli_art"
    seed = _seed_from_prompt(prompt)
    out_file = out_dir / f"{slug}_{seed & 0xFFFF:04x}.png"

    w, h = 128, 64
    r_base = 30 + (seed & 0x7F)
    g_base = 40 + ((seed >> 8) & 0x7F)
    b_base = 70 + ((seed >> 16) & 0x7F)

    raw_rows = bytearray()
    for y in range(h):
        raw_rows.append(0)  # filter type 0
        for x in range(w):
            val = ((x ^ y) + (seed & 0xFF) + ((x * y) // 32)) & 0xFF
            r = min(255, (r_base + (val & 0x3F)) & 0xFF)
            g = min(255, (g_base + ((val >> 2) & 0x3F)) & 0xFF)
            b = min(255, (b_base + ((val >> 4) & 0x3F)) & 0xFF)
            raw_rows.extend((r, g, b))

    def chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=6)
    png_bytes = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    out_file.write_bytes(png_bytes)
    return out_file


def render_signal_wave(frame: int, busy: bool = False) -> Text:
    pal = THEMES.get(UI_THEME, THEMES["cyber"])
    accent = "#fbbf24" if busy else pal["accent"]
    out = Text()
    cols = 20
    for c in range(cols):
        idx = (c * 2 + frame) % len(WAVE_CHARS)
        if busy:
            idx = (c * 3 + frame * 2) % len(WAVE_CHARS)
        glyph = WAVE_CHARS[idx]
        color = accent if idx >= 5 else "#64748b"
        out.append(glyph, style=f"bold {color}")
    return out


def render_shaded_animal(frame: int, busy: bool = False) -> Text:
    grid = SHADED_ANIMAL_FRAMES[frame % len(SHADED_ANIMAL_FRAMES)]
    palette = THEMES.get(UI_THEME, THEMES["cyber"])
    accent = "#fbbf24" if busy else palette["accent"]
    shade_colors = ["#334155", "#475569", "#64748b", accent]
    out = Text()
    for r_idx, line in enumerate(grid):
        for c_idx, ch in enumerate(line):
            if ch == " ":
                out.append("\n")
            elif ch in {"░", "▒", "▓", "█"}:
                tone = shade_colors[(c_idx // 2 + r_idx + frame) % len(shade_colors)]
                out.append(ch, style=tone)
            else:
                out.append(ch, style=f"bold {accent}")
        if r_idx < len(grid) - 1:
            out.append("\n")
    return out


def render_multicolor_logo(frame: int, reveal_ratio: float = 1.0) -> Text:
    out = Text()
    for r_idx, raw_line in enumerate(LOGO_LINES):
        visible_chars = int(len(raw_line) * reveal_ratio)
        for c_idx, ch in enumerate(raw_line):
            if c_idx >= visible_chars:
                out.append("\n")
                continue
            if ch == " ":
                out.append("\n")
                continue
            color = PALETTE[(c_idx // 3 + r_idx + frame) % len(PALETTE)]
            out.append(ch, style=f"bold {color}")
        if r_idx < len(LOGO_LINES) - 1:
            out.append("\n")
    return out


def load_json_list(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def load_all_knowledge() -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    if DATA_DIR.exists():
        for json_file in sorted(DATA_DIR.rglob("*.json")):
            category = json_file.parent.name
            for item in load_json_list(json_file):
                if isinstance(item, dict):
                    enriched = dict(item)
                    enriched["_category"] = category
                    enriched["_source"] = json_file.name
                    entries.append(enriched)
    return entries




def get_current_date_snapshot() -> dict[str, str]:
    now = datetime.now().astimezone()
    tz_label = now.tzname() or "LOCAL"
    return {
        "iso_date": now.strftime("%Y-%m-%d"),
        "full_date": now.strftime("%A, %B %d, %Y"),
        "time_24": now.strftime("%H:%M:%S"),
        "time_12": now.strftime("%I:%M %p"),
        "tz": tz_label,
        "week_num": now.strftime("%W"),
        "day_of_year": now.strftime("%j"),
    }


def format_date_reply() -> str:
    snap = get_current_date_snapshot()
    return (
        f"### 📅 Actual System Date & Time\n"
        f"- **Date:** **{snap['full_date']}** (`{snap['iso_date']}`)\n"
        f"- **Time:** **{snap['time_12']}** (`{snap['time_24']}` {snap['tz']})\n"
        f"- **Calendar Context:** Week **{snap['week_num']}** · Day **{snap['day_of_year']}** of the year"
    )




def search_vault_entries(entries: list[dict[str, Any]], query: str, limit: int = 6) -> list[dict[str, Any]]:
    terms = [t.strip().lower() for t in query.lower().split() if t.strip()]
    if not terms:
        return entries[:limit]
    scored: list[tuple[int, dict[str, Any]]] = []
    for item in entries:
        if not isinstance(item, dict):
            continue
        tag = str(item.get("tag", "")).lower()
        cat = str(item.get("_category", "")).lower()
        kws = " ".join(str(k).lower() for k in item.get("keywords", []))
        body = " ".join(str(r).lower() for r in item.get("responses", []))
        bio = str(item.get("bio", "")).lower()
        summary = str(item.get("summary", "")).lower()
        haystack = f"{tag} {cat} {kws} {body} {bio} {summary}"
        score = 0
        for t in terms:
            if t in tag:
                score += 5
            if t in kws:
                score += 4
            if t in cat:
                score += 3
            if t in haystack:
                score += 1
        if score > 0:
            scored.append((score, item))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:limit]]


def export_session_markdown(
    transcript: list[tuple[str, str]],
    saved_memories: list[str],
    out_dir: Path = Path("data/exports"),
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")
    out_file = out_dir / f"devchat_export_{stamp}.md"
    lines: list[str] = [
        "# DEVCHAT Offline Session Export",
        f"- **Exported:** {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}",
        f"- **Messages:** {len(transcript)}",
        "",
        "## Saved Memories",
    ]
    if saved_memories:
        lines.extend(f"- {m}" for m in saved_memories)
    else:
        lines.append("- *(none)*")
    lines.extend(["", "## Conversation Log", ""])
    for role, msg in transcript:
        who = "Operator" if role.lower() in ("user", "you", "operator") else "DEVCHAT"
        lines.append(f"### {who}")
        lines.append(msg)
        lines.append("")
    out_file.write_text("\n".join(lines), encoding="utf-8")
    return out_file




BUILTIN_SNIPPETS: dict[str, dict[str, str]] = {
    "python-cli": {
        "title": "Python Argparse CLI Skeleton",
        "lang": "python",
        "code": (
            "#!/usr/bin/env python3\n"
            "import argparse\n\n"
            "def main() -> None:\n"
            "    parser = argparse.ArgumentParser(description=\"CLI Tool\")\n"
            "    parser.add_argument(\"target\", help=\"Target host or file\")\n"
            "    parser.add_argument(\"-v\", \"--verbose\", action=\"store_true\")\n"
            "    args = parser.parse_args()\n"
            "    print(f\"Running against {args.target} (verbose={args.verbose})\")\n\n"
            "if __name__ == \"__main__\":\n"
            "    main()"
        ),
    },
    "bash-strict": {
        "title": "Strict Bash Script Header",
        "lang": "bash",
        "code": (
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            "IFS=$'\\n\\t'\n\n"
            "target=\"${1:?Usage: $0 <target>}\"\n"
            "echo \"[+] Processing: $target\""
        ),
    },
    "nmap-recon": {
        "title": "Nmap Service & Default Script Scan",
        "lang": "bash",
        "code": "nmap -sC -sV -Pn -T4 -oA scan_output <target_ip_or_domain>",
    },
    "python-http": {
        "title": "Python Stdlib JSON GET Request",
        "lang": "python",
        "code": (
            "import json\n"
            "from urllib.request import urlopen\n\n"
            "with urlopen(\"https://httpbin.org/get\", timeout=10) as resp:\n"
            "    data = json.loads(resp.read().decode(\"utf-8\"))\n"
            "print(json.dumps(data, indent=2))"
        ),
    },
}


def render_snippet(query: str) -> str:
    q = query.strip().lower()
    if not q or q in ("list", "help"):
        keys = ", ".join(f"`{k}`" for k in BUILTIN_SNIPPETS)
        return f"### 🧩 Available Snippets\nUse `/snippet <name>`: {keys}"
    for key, spec in BUILTIN_SNIPPETS.items():
        if q == key or q in key or all(part in key for part in q.split()):
            fence = "```"
            return (
                f"### 🧩 {spec['title']} (`{key}`)\n"
                f"{fence}{spec['lang']}\n{spec['code']}\n{fence}"
            )
    keys = ", ".join(f"`{k}`" for k in BUILTIN_SNIPPETS)
    return f"No snippet matched `{query}`. Available: {keys}"




def get_real_sys_snapshot(vault_count: int) -> str:
    import platform
    import shutil
    import subprocess

    mem_total_mb = 0
    mem_avail_mb = 0
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("MemTotal:"):
                mem_total_mb = int(line.split()[1]) // 1024
            elif line.startswith("MemAvailable:"):
                mem_avail_mb = int(line.split()[1]) // 1024

    disk = shutil.disk_usage(Path.home())
    free_gb = disk.free / (1024 ** 3)
    total_gb = disk.total / (1024 ** 3)

    uptime_str = "unknown"
    uptime_file = Path("/proc/uptime")
    if uptime_file.exists():
        secs = int(float(uptime_file.read_text(encoding="utf-8").split()[0]))
        hrs, rem = divmod(secs, 3600)
        mins = rem // 60
        uptime_str = f"{hrs}h {mins}m"

    branch = "unknown"
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=2, check=False
        )
        if res.returncode == 0:
            branch = res.stdout.strip()
    except Exception:
        pass

    return (
        "### 🖥️ System & Environment Telemetry\n"
        f"- **Host / Python:** `{platform.node()}` · Python `{platform.python_version()}`\n"
        f"- **Memory (RAM):** `{mem_avail_mb} MB` available / `{mem_total_mb} MB` total\n"
        f"- **Disk (`~`):** `{free_gb:.1f} GB` free / `{total_gb:.1f} GB` total\n"
        f"- **Container Uptime:** `{uptime_str}`\n"
        f"- **Git Branch / Vault:** `{branch}` · `{vault_count}` indexed vault cards"
    )


def get_git_sync_status() -> str:
    import socket
    import subprocess

    dns_ok = False
    dns_detail = "Unresolved (offline or container DNS hiccup)"
    try:
        infos = socket.getaddrinfo("github.com", 22, proto=socket.IPPROTO_TCP)
        if infos:
            dns_ok = True
            dns_detail = f"Resolved (`{infos[0][4][0]}`)"
    except Exception as exc:
        dns_detail = f"Failed (`{type(exc).__name__}`)"

    ahead_lines: list[str] = []
    dirty_lines: list[str] = []
    try:
        ahead = subprocess.run(
            ["git", "log", "--oneline", "origin/main..HEAD"],
            capture_output=True, text=True, timeout=3, check=False
        )
        if ahead.returncode == 0 and ahead.stdout.strip():
            ahead_lines = ahead.stdout.strip().splitlines()

        dirty = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True, text=True, timeout=3, check=False
        )
        if dirty.returncode == 0 and dirty.stdout.strip():
            dirty_lines = dirty.stdout.strip().splitlines()
    except Exception as exc:
        return f"⚠️ Git check failed: `{exc}`"

    nl = chr(10)
    out = [
        "### 🔄 Git & Network Sync Check",
        f"- **GitHub DNS:** {dns_detail}",
        f"- **Unpushed Commits (`origin/main..HEAD`):** `{len(ahead_lines)}`",
        f"- **Uncommitted Changes:** `{len(dirty_lines)}` file(s)",
    ]
    if ahead_lines:
        out.append("- **Queued Commits:**")
        for ln in ahead_lines[:5]:
            out.append(f"  - `{ln}`")
    if dns_ok and ahead_lines:
        out.append("\n✅ DNS is reachable—run `git push origin main` in your shell to sync.")
    elif not dns_ok and ahead_lines:
        out.append("\n⏳ Commits are safely stored locally; retry `git push origin main` once DNS recovers.")
    else:
        out.append("\n✅ Local repository is clean and synced.")
    return nl.join(out)




def solve_math_query(query: str) -> str:
    import ast
    import math
    import re

    q = query.strip()
    if not q:
        return (
            "### 🧮 DEVCHAT Math Engine (`/calc`)\n"
            "- **Expressions:** `/calc (2**10 + sqrt(144)) / 4` or `/calc sin(pi/6) + log10(1000)`\n"
            "- **Bases & Combinatorics:** `/calc 0xff + 0b1010`, `/calc comb(10, 3)`, `/calc gcd(84, 126)`\n"
            "- **Linear Equation:** `/calc solve 3x + 7 = 22`\n"
            "- **Quadratic (`ax^2 + bx + c = 0`):** `/calc quad 1 -5 6`"
        )

    low = q.lower()

    # Quadratic helper: /calc quad a b c
    if low.startswith("quad "):
        parts = re.findall(r"[+-]?\d+(?:\.\d+)?", q[5:])
        if len(parts) != 3:
            return "Usage: `/calc quad <a> <b> <c>` for $ax^2 + bx + c = 0$ (e.g., `/calc quad 1 -5 6`)."
        a, b, c = (float(x) for x in parts)
        if a == 0:
            return "Leading coefficient `a` cannot be zero for a quadratic equation."
        disc = b * b - 4 * a * c
        if disc > 0:
            r1 = (-b + math.sqrt(disc)) / (2 * a)
            r2 = (-b - math.sqrt(disc)) / (2 * a)
            return f"### 🧮 Quadratic Roots (`{a}x² + {b}x + {c} = 0`)\n- Discriminant $Δ = {disc:g} > 0$\n- $x_1 = {r1:g}$, $x_2 = {r2:g}$"
        if disc == 0:
            r = -b / (2 * a)
            return f"### 🧮 Repeated Quadratic Root (`{a}x² + {b}x + {c} = 0`)\n- Discriminant $Δ = 0$\n- $x = {r:g}$"
        real = -b / (2 * a)
        imag = math.sqrt(-disc) / (2 * a)
        return f"### 🧮 Complex Quadratic Roots (`{a}x² + {b}x + {c} = 0`)\n- Discriminant $Δ = {disc:g} < 0$\n- $x = {real:g} ± {imag:g}i$"

    # Linear single-variable solver: /calc solve 2x + 3 = 11
    if low.startswith("solve ") and "=" in q:
        expr_eq = q[6:].strip()
        lhs_s, rhs_s = expr_eq.split("=", 1)
        allowed_names = {
            "pi": math.pi, "e": math.e, "sqrt": math.sqrt,
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "abs": abs, "round": round,
        }

        def eval_lin(side: str, x_val: float) -> float:
            norm = side.replace("^", "**").replace(" ", "")
            norm = re.sub(r"(\d(?:\.\d+)?)([xX(])", r"\1*\2", norm)
            norm = re.sub(r"\)([xX(0-9])", r")*\1", norm)
            tree = ast.parse(norm, mode="eval")
            env = dict(allowed_names)
            env["x"] = x_val
            env["X"] = x_val

            def _ev(node: ast.AST) -> float:
                if isinstance(node, ast.Expression):
                    return _ev(node.body)
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                    return float(node.value)
                if isinstance(node, ast.Name) and node.id in env and isinstance(env[node.id], (int, float)):
                    return float(env[node.id])
                if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                    val = _ev(node.operand)
                    return val if isinstance(node.op, ast.UAdd) else -val
                if isinstance(node, ast.BinOp):
                    l_v, r_v = _ev(node.left), _ev(node.right)
                    if isinstance(node.op, ast.Add):
                        return l_v + r_v
                    if isinstance(node.op, ast.Sub):
                        return l_v - r_v
                    if isinstance(node.op, ast.Mult):
                        return l_v * r_v
                    if isinstance(node.op, ast.Div):
                        return l_v / r_v
                    if isinstance(node.op, ast.Pow):
                        return l_v ** r_v
                raise ValueError("Unsupported linear term")

            return _ev(tree)

        try:
            # For linear f(x) = LHS(x) - RHS(x) = m*x + k:
            k0 = eval_lin(lhs_s, 0.0) - eval_lin(rhs_s, 0.0)
            k1 = eval_lin(lhs_s, 1.0) - eval_lin(rhs_s, 1.0)
            slope = k1 - k0
            if abs(slope) < 1e-12:
                return "Equation has no unique single-variable linear solution."
            sol = -k0 / slope
            return f"### 🧮 Solved Equation\n`{expr_eq}` $⇒$ **$x = {sol:g}$**"
        except Exception:
            return "Could not parse equation. Try `/calc solve 3x + 7 = 22` or `/calc quad 1 -5 6`."

    # Safe AST arithmetic & math functions evaluator
    safe_funcs = {
        "sqrt": math.sqrt,
        "cbrt": getattr(math, "cbrt", lambda x: x ** (1.0 / 3.0)),
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
        "sinh": math.sinh,
        "cosh": math.cosh,
        "tanh": math.tanh,
        "log": math.log,
        "log10": math.log10,
        "log2": math.log2,
        "exp": math.exp,
        "abs": abs,
        "round": round,
        "floor": math.floor,
        "ceil": math.ceil,
        "factorial": math.factorial,
        "gcd": math.gcd,
        "lcm": math.lcm,
        "comb": math.comb,
        "perm": math.perm,
    }
    safe_consts = {"pi": math.pi, "e": math.e, "tau": math.tau}

    expr_clean = q.replace("^", "**")
    try:
        parsed = ast.parse(expr_clean, mode="eval")
    except SyntaxError as exc:
        return f"❌ Math syntax error: `{exc.msg}`"

    def _eval_ast(node: ast.AST):
        if isinstance(node, ast.Expression):
            return _eval_ast(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id in safe_consts:
                return safe_consts[node.id]
            raise ValueError(f"Unknown symbol `{node.id}`")
        if isinstance(node, ast.UnaryOp):
            operand = _eval_ast(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            if isinstance(node.op, ast.USub):
                return -operand
            raise ValueError("Unsupported unary operator")
        if isinstance(node, ast.BinOp):
            left = _eval_ast(node.left)
            right = _eval_ast(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                return left / right
            if isinstance(node.op, ast.FloorDiv):
                if right == 0:
                    raise ZeroDivisionError("Floor division by zero")
                return left // right
            if isinstance(node.op, ast.Mod):
                if right == 0:
                    raise ZeroDivisionError("Modulo by zero")
                return left % right
            if isinstance(node.op, ast.Pow):
                return left ** right
            raise ValueError("Unsupported binary operator")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fname = node.func.id
            if fname not in safe_funcs:
                raise ValueError(f"Function `{fname}` is not allowed")
            args = [_eval_ast(a) for a in node.args]
            return safe_funcs[fname](*args)
        raise ValueError("Disallowed expression construct")

    try:
        result = _eval_ast(parsed)
    except Exception as exc:
        return f"❌ Calculation error: `{exc}`"

    if isinstance(result, float):
        formatted = f"{result:.10g}"
    elif isinstance(result, int):
        formatted = f"{result} (`0x{result:x}` / `0b{result:b}`)" if abs(result) < 10**18 else str(result)
    else:
        formatted = str(result)

    return f"### 🧮 Result\n- **Input:** `{q}`\n- **Value:** **{formatted}**"




def run_codec_command(action: str, raw_arg: str) -> str:
    import base64
    import binascii
    import codecs
    import hashlib
    import json
    from urllib.parse import quote, unquote

    arg = raw_arg.strip()
    if not arg:
        return (
            "### 🔐 DEVCHAT Decoder / Encoder (`/decode` & `/encode`)\n"
            "- **Auto-Detect Decode:** `/decode <payload>` (tries Base64, Hex, URL, JWT)\n"
            "- **Explicit Modes:** `b64`, `url`, `hex`, `bin`, `rot13`, `jwt`, `sha256`\n"
            "- **Examples:** `/decode b64 SGVsbG8=`, `/decode jwt <token>`, `/encode b64 devchat`"
        )

    parts = arg.split(None, 1)
    known_modes = {"b64", "base64", "url", "hex", "bin", "binary", "rot13", "jwt", "sha256", "md5"}
    if len(parts) == 2 and parts[0].lower() in known_modes:
        mode, payload = parts[0].lower(), parts[1].strip()
    else:
        mode, payload = "auto", arg

    def _b64_decode(s: str) -> str:
        padded = s + "=" * (-len(s) % 4)
        return base64.urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8")

    try:
        if action == "encode":
            if mode in ("b64", "base64", "auto"):
                res = base64.b64encode(payload.encode("utf-8")).decode("ascii")
                label = "Base64 Encode"
            elif mode == "url":
                res = quote(payload, safe="")
                label = "URL Encode"
            elif mode == "hex":
                res = payload.encode("utf-8").hex()
                label = "Hex Encode"
            elif mode in ("bin", "binary"):
                res = " ".join(f"{b:08b}" for b in payload.encode("utf-8"))
                label = "Binary (8-bit) Encode"
            elif mode == "rot13":
                res = codecs.encode(payload, "rot_13")
                label = "ROT13"
            elif mode == "sha256":
                res = hashlib.sha256(payload.encode("utf-8")).hexdigest()
                label = "SHA-256 Digest"
            elif mode == "md5":
                res = hashlib.md5(payload.encode("utf-8")).hexdigest()
                label = "MD5 Digest"
            else:
                return f"Unsupported encode mode `{mode}`."
            return f"### 🔐 {label}\n- **Input:** `{payload}`\n- **Output:** `{res}`"

        # Decode modes
        if mode == "jwt" or (mode == "auto" and payload.count(".") == 2 and payload.startswith("eyJ")):
            segs = payload.split(".")
            if len(segs) != 3:
                return "❌ Invalid JWT format (expected 3 dot-separated segments)."
            hdr = json.loads(_b64_decode(segs[0]))
            body = json.loads(_b64_decode(segs[1]))
            fence = "```"
            return (
                "### 🔐 JWT Decoded (Unverified Offline Inspection)\n"
                f"**Header:**\n{fence}json\n{json.dumps(hdr, indent=2)}\n{fence}\n"
                f"**Payload:**\n{fence}json\n{json.dumps(body, indent=2)}\n{fence}"
            )

        if mode in ("b64", "base64"):
            return f"### 🔐 Base64 Decoded\n- **Output:** `{_b64_decode(payload)}`"

        if mode == "url":
            return f"### 🔐 URL Decoded\n- **Output:** `{unquote(payload)}`"

        if mode == "hex":
            clean_hex = payload.replace("0x", "").replace(" ", "").replace(":", "")
            decoded = binascii.unhexlify(clean_hex).decode("utf-8")
            return f"### 🔐 Hex Decoded\n- **Output:** `{decoded}`"

        if mode in ("bin", "binary"):
            bits = "".join(ch for ch in payload if ch in "01")
            if not bits or len(bits) % 8 != 0:
                return "❌ Binary input must be a multiple of 8 bits."
            raw_bytes = bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8))
            return f"### 🔐 Binary Decoded\n- **Output:** `{raw_bytes.decode('utf-8')}`"

        if mode == "rot13":
            return f"### 🔐 ROT13 Decoded\n- **Output:** `{codecs.encode(payload, 'rot_13')}`"

        # Auto-detect fallback
        guesses: list[str] = []
        if "%" in payload or "+" in payload:
            u = unquote(payload)
            if u != payload:
                guesses.append(f"- **URL:** `{u}`")
        clean_hex = payload.replace("0x", "").replace(" ", "")
        if len(clean_hex) >= 4 and len(clean_hex) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in clean_hex):
            try:
                guesses.append(f"- **Hex:** `{binascii.unhexlify(clean_hex).decode('utf-8')}`")
            except Exception:
                pass
        try:
            b = _b64_decode(payload)
            if b and all(ch.isprintable() or ch in "\n\r\t" for ch in b):
                guesses.append(f"- **Base64:** `{b}`")
        except Exception:
            pass
        if guesses:
            nl = chr(10)
            return f"### 🔐 Auto-Decoded Candidates\n{nl.join(guesses)}"
        return "❌ Could not auto-decode payload. Specify mode: `/decode <b64|url|hex|bin|rot13|jwt> <text>`."
    except Exception as exc:
        return f"❌ Codec error: `{exc}`"




def calculate_subnet_info(raw_cidr: str) -> str:
    import ipaddress

    cidr = raw_cidr.strip()
    if not cidr:
        return (
            "### 🌐 DEVCHAT Subnet Calculator (`/subnet <cidr>`)\n"
            "- **IPv4 Example:** `/subnet 192.168.10.0/26`\n"
            "- **IPv6 Example:** `/subnet 2001:db8:abcd::/64`\n"
            "- **Reports:** Network, netmask/prefix, broadcast, usable host range, and host count."
        )

    try:
        net = ipaddress.ip_network(cidr, strict=False)
    except ValueError as exc:
        return f"❌ Invalid CIDR `{cidr}`: `{exc}`"

    nl = chr(10)
    total_addrs = net.num_addresses

    if isinstance(net, ipaddress.IPv4Network):
        hosts = list(net.hosts())
        if net.prefixlen == 32:
            usable_count = 1
            host_range = f"`{net.network_address}` (single host `/32`)"
        elif net.prefixlen == 31:
            usable_count = 2
            host_range = f"`{net.network_address}` – `{net.broadcast_address}` (point-to-point `/31`)"
        else:
            usable_count = max(0, len(hosts))
            host_range = f"`{hosts[0]}` – `{hosts[-1]}`" if hosts else "none"

        lines = [
            f"### 🌐 IPv4 Subnet Breakdown (`{net.with_prefixlen}`)",
            f"- **Network Address:** `{net.network_address}`",
            f"- **Subnet Mask:** `{net.netmask}` (`/{net.prefixlen}`)",
            f"- **Wildcard Mask:** `{net.hostmask}`",
            f"- **Broadcast Address:** `{net.broadcast_address}`",
            f"- **Usable Host Range:** {host_range}",
            f"- **Usable Hosts / Total Addresses:** `{usable_count}` / `{total_addrs}`",
            f"- **Scope:** `{'Private' if net.is_private else 'Global/Public'}`",
        ]
        return nl.join(lines)

    # IPv6 network
    first_addr = net.network_address
    last_addr = net.broadcast_address
    lines = [
        f"### 🌐 IPv6 Subnet Breakdown (`{net.with_prefixlen}`)",
        f"- **Network Prefix:** `{net.network_address}/{net.prefixlen}`",
        f"- **First Address:** `{first_addr}`",
        f"- **Last Address:** `{last_addr}`",
        f"- **Total Addresses:** `{total_addrs}`",
        f"- **Scope:** `{'Private/ULA' if net.is_private else 'Global/Special'}`",
    ]
    return nl.join(lines)




def inspect_file_hash_and_entropy(raw_path: str) -> str:
    import hashlib
    import math

    target_str = raw_path.strip().strip('"').strip("'")
    if not target_str:
        return (
            "### 🔐 DEVCHAT File Hash & Entropy (`/hash <filepath>`)\n"
            "- **Example:** `/hash bot.py` or `/hash data/exports/devchat_export.md`\n"
            "- **Reports:** File size, `MD5`, `SHA-1`, `SHA-256`, and Shannon entropy (`0.0–8.0` bits/byte)."
        )

    target = Path(target_str).expanduser()
    if not target.exists():
        return f"❌ File not found: `{target}`"
    if not target.is_file():
        return f"❌ Path is not a regular file: `{target}`"

    try:
        data = target.read_bytes()
    except Exception as exc:
        return f"❌ Could not read `{target}`: `{exc}`"

    size_bytes = len(data)
    md5_hex = hashlib.md5(data).hexdigest()
    sha1_hex = hashlib.sha1(data).hexdigest()
    sha256_hex = hashlib.sha256(data).hexdigest()

    entropy = 0.0
    if size_bytes > 0:
        counts = [0] * 256
        for b in data:
            counts[b] += 1
        for c in counts:
            if c:
                prob = c / size_bytes
                entropy -= prob * math.log2(prob)

    if entropy >= 7.5:
        profile = "High randomness (compressed, encrypted, or packed binary)"
    elif entropy >= 5.0:
        profile = "Moderate/mixed structure (code, JSON, or structured data)"
    else:
        profile = "Low entropy (repetitive text, zeros, or sparse data)"

    nl = chr(10)
    lines = [
        f"### 🔐 File Hash & Entropy (`{target.as_posix()}`)",
        f"- **Size:** `{size_bytes:,}` bytes",
        f"- **Shannon Entropy:** `{entropy:.4f}` bits/byte — *{profile}*",
        f"- **MD5:** `{md5_hex}`",
        f"- **SHA-1:** `{sha1_hex}`",
        f"- **SHA-256:** `{sha256_hex}`",
    ]
    return nl.join(lines)




def run_repo_audit(repo_root: Path) -> str:
    import json
    data_dir = repo_root / 'data'
    files = sorted(data_dir.rglob('*.json')) if data_dir.exists() else []
    cards, tags, warns, errs, big = 0, set(), [], [], []
    for jf in files:
        rel = jf.relative_to(repo_root).as_posix()
        try:
            data = json.loads(jf.read_text(encoding='utf-8'))
        except Exception as e:
            errs.append(f'`{rel}`: `{e}`'); continue
        if not isinstance(data, list) or not data:
            warns.append(f'`{rel}`: empty or non-list JSON'); continue
        for i, item in enumerate(data):
            if not isinstance(item, dict): continue
            cards += 1
            t = str(item.get('tag', '')).strip()
            if not t: warns.append(f'`{rel}` #{i}: missing tag')
            elif t in tags: warns.append(f'`{rel}`: duplicate tag `{t}`')
            else: tags.add(t)
    for f in repo_root.rglob('*'):
        if '.git' in f.parts or '__pycache__' in f.parts: continue
        if f.is_file() and f.stat().st_size > 262144:
            big.append(f'`{f.relative_to(repo_root).as_posix()}`')
    out = [
        '### 🛡️ DEVCHAT Audit (/audit)',
        f'- **Packs:** `{len(files)}` | **Cards:** `{cards}` | **Tags:** `{len(tags)}`',
        f'- **Errors:** `{len(errs)}` | **Warnings:** `{len(warns)}` | **Large (>256KB):** `{len(big)}`',
    ]
    out.extend(f'  - ❌ {x}' for x in errs[:5])
    out.extend(f'  - ⚠️ {x}' for x in warns[:5])
    out.extend(f'  - 📦 {x}' for x in big[:5])
    if not (errs or warns or big):
        out.append('\n✅ Vault and repository checks passed.')
    return '\n'.join(out)




def export_session_notes(repo_root: Path, note_text: str) -> str:
    import os
    from datetime import datetime
    exports_dir = repo_root / 'data' / 'exports'
    exports_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    target = exports_dir / f'devchat_note_{stamp}.md'
    tmp_path = exports_dir / f'.tmp_{stamp}.md'
    body = note_text.strip() or 'DEVCHAT offline study snapshot.'
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    content = f'# DEVCHAT Export ({now_str})\n\n{body}\n'
    tmp_path.write_text(content, encoding='utf-8')
    os.replace(tmp_path, target)
    rel = target.relative_to(repo_root).as_posix()
    return f'### 📄 Exported Note\n- **File:** `{rel}`\n- **Bytes:** `{target.stat().st_size}`'


def lookup_port_service(raw_query: str) -> str:
    q = raw_query.strip().lower()
    ports = [
        (20, 'FTP Data', 'TCP', 'Active-mode file transfer data channel'),
        (21, 'FTP Control', 'TCP', 'File Transfer Protocol command channel'),
        (22, 'SSH', 'TCP', 'Secure Shell remote login and port forwarding'),
        (23, 'Telnet', 'TCP', 'Unencrypted legacy remote terminal access'),
        (25, 'SMTP', 'TCP', 'Simple Mail Transfer Protocol message relay'),
        (53, 'DNS', 'TCP/UDP', 'Domain Name System queries (UDP) and zone transfers/large replies (TCP)'),
        (67, 'DHCP Server', 'UDP', 'Dynamic Host Configuration Protocol server lease assignment'),
        (68, 'DHCP Client', 'UDP', 'Dynamic Host Configuration Protocol client lease request'),
        (80, 'HTTP', 'TCP', 'Unencrypted Hypertext Transfer Protocol web traffic'),
        (110, 'POP3', 'TCP', 'Post Office Protocol v3 mail retrieval'),
        (123, 'NTP', 'UDP', 'Network Time Protocol clock synchronization'),
        (143, 'IMAP', 'TCP', 'Internet Message Access Protocol mailbox sync'),
        (161, 'SNMP', 'UDP', 'Simple Network Management Protocol agent polling'),
        (389, 'LDAP', 'TCP/UDP', 'Lightweight Directory Access Protocol directory queries'),
        (443, 'HTTPS', 'TCP/UDP', 'TLS-encrypted web traffic (HTTP/1.1, HTTP/2 over TCP; HTTP/3 QUIC over UDP)'),
        (445, 'SMB', 'TCP', 'Server Message Block file and printer sharing'),
        (636, 'LDAPS', 'TCP', 'LDAP over TLS/SSL'),
        (993, 'IMAPS', 'TCP', 'IMAP over TLS/SSL'),
        (995, 'POP3S', 'TCP', 'POP3 over TLS/SSL'),
        (1433, 'MSSQL', 'TCP', 'Microsoft SQL Server default listener port'),
        (3306, 'MySQL', 'TCP', 'MySQL / MariaDB relational database port'),
        (3389, 'RDP', 'TCP/UDP', 'Remote Desktop Protocol graphical session'),
        (5432, 'PostgreSQL', 'TCP', 'PostgreSQL relational database port'),
        (6379, 'Redis', 'TCP', 'In-memory key-value data store'),
        (8080, 'HTTP-Alt', 'TCP', 'Common alternative HTTP / proxy / dev server port'),
        (8443, 'HTTPS-Alt', 'TCP', 'Common alternative TLS web or management port'),
    ]
    if not q:
        sample = ', '.join(f'{num}/{svc}' for num, svc, _, _ in ports[:8])
        return f'### 🔌 Port Lookup (`/port <number|service>`)\n- **Try:** `/port 443`, `/port ssh`, `/port 53`\n- **Includes:** {sample}, and more.'
    matches = []
    for num, svc, proto, desc in ports:
        if q == str(num) or q in svc.lower() or q in desc.lower():
            matches.append(f'- **`{num}` ({proto}) — {svc}:** {desc}')
    if not matches:
        return f'❌ No built-in port match for `{raw_query.strip()}`.'
    nl = chr(10)
    return f'### 🔌 Port Reference (`{raw_query.strip()}`)' + nl + nl.join(matches[:8])


def inspect_file_hash(repo_root: Path, raw_path: str) -> str:
    import hashlib, math
    rel = raw_path.strip()
    if not rel:
        return '### 🔐 File Hash & Entropy (`/hash <path>`)\n- **Usage:** `/hash bot.py` or `/hash data/cybersecurity/major_security_systems_names.json`'
    target = (repo_root / rel).resolve()
    if not target.exists() or not target.is_file():
        return f'❌ File not found: `{rel}`'
    h_md5, h_sha1, h_sha256 = hashlib.md5(), hashlib.sha1(), hashlib.sha256()
    counts = [0] * 256
    total = 0
    with target.open('rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            total += len(chunk)
            h_md5.update(chunk)
            h_sha1.update(chunk)
            h_sha256.update(chunk)
            for b in chunk:
                counts[b] += 1
    entropy = 0.0
    if total > 0:
        for c in counts:
            if c:
                prob = c / total
                entropy -= prob * math.log2(prob)
    nl = chr(10)
    return nl.join([
        f'### 🔐 Integrity & Entropy (`{rel}`)',
        f'- **Size:** `{total:,} bytes` · **Shannon Entropy:** `{entropy:.3f} bits/byte`',
        f'- **SHA-256:** `{h_sha256.hexdigest()}`',
        f'- **SHA-1:** `{h_sha1.hexdigest()}`',
        f'- **MD5:** `{h_md5.hexdigest()}`',
    ])


def calculate_ipv4_subnet(raw_cidr: str) -> str:
    import ipaddress
    expr = raw_cidr.strip()
    if not expr:
        return '### 🌐 CIDR Subnet Calculator (`/subnet <cidr>`)\n- **Usage:** `/subnet 192.168.1.0/24` or `/subnet 10.10.0.5/28`'
    try:
        net = ipaddress.ip_network(expr, strict=False)
    except ValueError as exc:
        return f'❌ Invalid IPv4 CIDR `{expr}`: `{exc}`'
    if net.version != 4:
        return f'❌ Only IPv4 CIDR blocks are supported right now (got `{expr}`).'
    mask = str(net.netmask)
    wildcard = str(net.hostmask)
    total_addrs = net.num_addresses
    hosts = list(net.hosts())
    if net.prefixlen == 32:
        host_range = f'{net.network_address} (single host /32)'
    elif net.prefixlen == 31:
        host_range = f'{net.network_address} – {net.broadcast_address} (point-to-point /31)'
    else:
        host_range = f'{hosts[0]} – {hosts[-1]}' if hosts else 'None'
    nl = chr(10)
    return nl.join([
        f'### 🌐 IPv4 Subnet (`{net.with_prefixlen}`)',
        f'- **Network:** `{net.network_address}` · **Broadcast:** `{net.broadcast_address}`',
        f'- **Subnet Mask:** `{mask}` · **Wildcard:** `{wildcard}`',
        f'- **Usable Hosts:** `{len(hosts):,}` (Total addresses: `{total_addrs:,}`)',
        f'- **Host Range:** `{host_range}`',
    ])


def convert_encoding(raw_args: str) -> str:
    import base64, urllib.parse
    parts = raw_args.strip().split(None, 1)
    if len(parts) < 2:
        return '### 🔤 Codec Converter (`/encode <mode> <text>`)\n- **Modes:** `b64`, `b64d`, `hex`, `hexd`, `bin`, `url`, `urld`\n- **Example:** `/encode b64 devchat-offline`'
    mode, payload = parts[0].lower(), parts[1]
    try:
        if mode == 'b64':
            out = base64.b64encode(payload.encode('utf-8')).decode('ascii')
        elif mode == 'b64d':
            out = base64.b64decode(payload.encode('ascii'), validate=True).decode('utf-8', errors='replace')
        elif mode == 'hex':
            out = payload.encode('utf-8').hex()
        elif mode == 'hexd':
            out = bytes.fromhex(payload.strip()).decode('utf-8', errors='replace')
        elif mode == 'bin':
            out = ' '.join(f'{b:08b}' for b in payload.encode('utf-8'))
        elif mode == 'url':
            out = urllib.parse.quote(payload, safe='')
        elif mode == 'urld':
            out = urllib.parse.unquote(payload)
        else:
            return f'❌ Unsupported mode `{mode}`. Use `b64`, `b64d`, `hex`, `hexd`, `bin`, `url`, or `urld`.'
    except Exception as exc:
        return f'❌ Codec error (`{mode}`): `{exc}`'
    return f'### 🔤 Codec (`{mode}`)\n- **Input:** `{payload}`\n- **Output:** `{out}`'


def analyze_password_strength(raw_pw: str) -> str:
    import math
    pw = raw_pw.strip()
    if not pw:
        return '### 🔒 Password Strength (`/pw <password>`)\n- **Usage:** `/pw <candidate_string>` (evaluated locally offline)'
    pool = 0
    classes = []
    if any(c.islower() for c in pw): pool += 26; classes.append('lower')
    if any(c.isupper() for c in pw): pool += 26; classes.append('upper')
    if any(c.isdigit() for c in pw): pool += 10; classes.append('digits')
    if any(not c.isalnum() for c in pw): pool += 32; classes.append('symbols')
    pool = pool or 95
    bits = len(pw) * math.log2(pool)
    combos = float(pool) ** min(len(pw), 64)
    secs = (combos / 2.0) / 1e10
    if secs < 1: eta = '< 1 second'
    elif secs < 60: eta = f'{secs:.1f} seconds'
    elif secs < 3600: eta = f'{secs/60:.1f} minutes'
    elif secs < 86400: eta = f'{secs/3600:.1f} hours'
    elif secs < 31536000: eta = f'{secs/86400:.1f} days'
    else: eta = f'{secs/31536000:.1e} years'
    rating = 'Weak' if bits < 40 else ('Fair' if bits < 60 else ('Strong' if bits < 80 else 'Very Strong'))
    cls_str = ', '.join(classes) if classes else 'ascii'
    return f'### 🔒 Password Check (`{rating}`)\n- **Length:** `{len(pw)}` · **Charset:** `{cls_str}` (pool `{pool}`)\n- **Estimated Entropy:** `{bits:.1f} bits` · **Avg Est. @10B/s:** `{eta}`'

def get_knowledge_stats() -> list[tuple[str, int, int]]:
    rows: list[tuple[str, int, int]] = []
    if not DATA_DIR.exists():
        return rows
    for folder in sorted(d for d in DATA_DIR.iterdir() if d.is_dir()):
        files = sorted(folder.glob("*.json"))
        count = sum(len(load_json_list(f)) for f in files)
        rows.append((folder.name, len(files), count))
    return rows


def search_all_knowledge(query: str) -> list[tuple[str, str, str]]:
    q = query.strip().lower()
    if not q:
        return []
    hits: list[tuple[str, str, str]] = []
    for item in load_all_knowledge():
        cat = str(item.get("_category", "core"))
        tag = str(item.get("tag", "entry"))
        kws = ", ".join(str(k) for k in item.get("keywords", []))
        body = (
            (item.get("responses") or [None])[0]
            or item.get("bio")
            or item.get("summary")
            or ""
        )
        haystack = f"{cat} {tag} {kws} {body}".lower()
        if q in haystack:
            preview = str(body).replace("\n", " ").strip()
            if len(preview) > 105:
                preview = preview[:102] + "..."
            hits.append((cat, tag, preview))
    return hits[:12]


def find_best_reply(prompt: str, entries: list[dict[str, Any]]) -> str:
    q = prompt.strip().lower()
    if not q:
        return "Type a message or `/help` to get started."
    words = [w for w in q.replace("?", " ").replace(",", " ").split() if len(w) > 1]

    best_score = 0
    best_text: str | None = None

    for item in entries:
        score = 0
        tag = str(item.get("tag", "")).lower()
        keywords = [str(k).lower() for k in item.get("keywords", [])]
        for kw in keywords:
            if kw == q:
                score += 10
            elif kw in q:
                score += 5
        for w in words:
            if w in tag:
                score += 2
            if any(w in kw for kw in keywords):
                score += 2
        if score > best_score:
            candidate = (
                (item.get("responses") or [None])[0]
                or item.get("bio")
                or item.get("summary")
            )
            if candidate:
                best_score = score
                best_text = str(candidate)

    if best_text and best_score >= 2:
        return best_text

    pool = SPICY_FALLBACKS if VIBE_MODE == "spicy" else FALLBACK_RESPONSES
    return random.choice(pool)


def apply_vibe(reply: str, seed_text: str) -> str:
    if VIBE_MODE != "spicy" or not reply:
        return reply
    idx = sum(ord(c) for c in seed_text)
    intro = SPICY_INTROS[idx % len(SPICY_INTROS)]
    outro = SPICY_OUTROS[(idx // 3) % len(SPICY_OUTROS)]
    if reply.startswith(("```", "#", "|", "- ")):
        return f"{intro.strip()}\n\n{reply}{outro}"
    return f"{intro}{reply}{outro}"


def load_memory() -> dict[str, Any]:
    default = {
        "handle": "Operator",
        "role": DEFAULT_USER_ROLE,
        "notes": [],
        "history": [],
        "vibe_mode": "spicy",
        "pinned_goal": "",
        "lang": "en",
        "theme": "cyber",
        "voice_enabled": False,
        "quiz_score": 0,
        "quiz_streak": 0,
        "saved_memories": [],
        "active_project": "general",
        "project_notes": {},
    }
    if not MEMORY_PATH.exists():
        return default
    try:
        data = json.loads(MEMORY_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for k, v in default.items():
                data.setdefault(k, v)
            return data
    except Exception:
        pass
    return default


def save_memory(mem: dict[str, Any]) -> None:
    tmp = MEMORY_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(mem, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, MEMORY_PATH)


class MessageCard(Static):
    def __init__(self, sender: str, body: str, is_user: bool = False) -> None:
        super().__init__(classes="user-bubble" if is_user else "bot-bubble")
        self._sender = sender
        self._body = body

    def compose(self) -> ComposeResult:
        yield Label(
            f"🧑‍💻 {self._sender}" if self.has_class("user-bubble") else f"🤖 {self._sender}",
            classes="user-sender" if self.has_class("user-bubble") else "bot-sender",
            markup=False,
        )
        yield Markdown(self._body)


class DevchatGUI(App[None]):
    CSS = """
    Screen {
        background: #070b14;
        color: #e2e8f0;
    }

    #splash-screen {
        width: 100%;
        height: 100%;
        background: #050811;
        align: center middle;
    }

    #splash-card {
        width: auto;
        height: auto;
        align: center middle;
        padding: 2 4;
    }

    #splash-logo {
        width: auto;
        height: auto;
        content-align: center middle;
        margin-bottom: 2;
    }

    #splash-sub {
        width: auto;
        color: #94a3b8;
        margin-bottom: 2;
    }

    #splash-bar {
        width: 54;
        color: #38bdf8;
        text-style: bold;
        margin-bottom: 2;
    }

    #skip-splash-btn {
        width: auto;
        min-width: 18;
        height: 3;
        background: #1e1b4b;
        color: #e9d5ff;
        border: solid #a855f7;
        text-style: bold;
    }

    #skip-splash-btn:hover {
        background: #312e81;
        color: #ffffff;
    }

    #app-header {
        height: 3;
        width: 100%;
        background: #0d1424;
        border-bottom: solid #1e293b;
        padding: 0 2;
        align: left middle;
    }

    #logo {
        width: auto;
        color: #38bdf8;
        text-style: bold;
        margin-right: 2;
    }

    #pill-vibe {
        width: auto;
        background: #1e1b4b;
        color: #c4b5fd;
        text-style: bold;
        padding: 0 1;
        margin-right: 1;
    }

    #pill-lang {
        width: auto;
        background: #083344;
        color: #67e8f9;
        text-style: bold;
        padding: 0 1;
        margin-right: 2;
    }

    #status-summary {
        width: 1fr;
        color: #94a3b8;
    }

    #live-indicator {
        width: auto;
        color: #34d399;
        text-style: bold;
    }

    #body-split {
        width: 100%;
        height: 1fr;
    }

    #left-panel {
        width: 28;
        height: 100%;
        background: #0b1120;
        border-right: solid #1e293b;
        padding: 1 2;
    }

    .section-lbl {
        color: #64748b;
        text-style: bold;
        margin-top: 1;
        margin-bottom: 1;
    }

    .panel-info {
        color: #cbd5e1;
        margin-bottom: 1;
    }

    #animal-box {
        height: auto;
        padding: 1;
        margin-bottom: 1;
        background: #070d19;
        border: round #1e293b;
    }

    #loader-bar {
        color: #fbbf24;
        margin-bottom: 1;
    }

    #main-column {
        width: 1fr;
        height: 100%;
        background: #070b14;
        padding: 1 3;
    }

    #messages-scroll {
        width: 100%;
        height: 1fr;
        padding: 0 1;
        margin-bottom: 1;
    }

    .user-bubble {
        width: 82%;
        align-horizontal: right;
        background: #0f2942;
        border: round #1d4ed8;
        border-right: thick #38bdf8;
        padding: 1 2;
        margin-bottom: 1;
    }

    .bot-bubble {
        width: 86%;
        align-horizontal: left;
        background: #111827;
        border: round #1f2937;
        border-left: thick #8b5cf6;
        padding: 1 2;
        margin-bottom: 1;
    }

    .rtl-mode .user-bubble {
        align-horizontal: left;
        border-right: round #1d4ed8;
        border-left: thick #38bdf8;
    }

    .rtl-mode .bot-bubble {
        align-horizontal: right;
        border-left: round #1f2937;
        border-right: thick #8b5cf6;
    }

    .rtl-mode #left-panel {
        border-right: none;
        border-left: solid #1e293b;
    }

    .user-sender {
        color: #7dd3fc;
        text-style: bold;
        margin-bottom: 0;
    }

    .bot-sender {
        color: #c4b5fd;
        text-style: bold;
        margin-bottom: 0;
    }

    #quick-bar {
        width: 100%;
        height: 3;
        margin-bottom: 1;
        align: left middle;
    }

    .chip-btn {
        width: auto;
        min-width: 10;
        height: 3;
        margin-right: 1;
        background: #111827;
        color: #cbd5e1;
        border: solid #1e293b;
        padding: 0 2;
    }

    .chip-btn:hover {
        background: #1e293b;
        color: #f8fafc;
        border: solid #38bdf8;
    }

    #composer-row {
        width: 100%;
        height: 3;
        background: #0f172a;
        border: round #38bdf8;
        padding: 0 1;
        align: left middle;
    }

    #chat-input {
        width: 1fr;
        height: 100%;
        border: none;
        background: #0f172a;
        color: #f8fafc;
    }

    #send-action {
        width: auto;
        min-width: 12;
        height: 100%;
        background: #38bdf8;
        color: #051018;
        text-style: bold;
        border: none;
        margin-left: 1;
    }

    #send-action:hover {
        background: #7dd3fc;
    }

    .hidden {
        display: none;
    }
    """

    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+l", "clear_chat", "Clear"),
        ("ctrl+v", "toggle_vibe", "Vibe"),
        ("enter", "skip_splash", "Enter App"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.memory = load_memory()
        global VIBE_MODE, UI_LANG
        saved_vibe = str(self.memory.get("vibe_mode", "spicy")).lower()
        VIBE_MODE = saved_vibe if saved_vibe in {"spicy", "classic"} else "spicy"
        saved_lang = str(self.memory.get("lang", "en")).lower()
        UI_LANG = saved_lang if saved_lang in UI_STRINGS else "en"
        global UI_THEME
        saved_theme = str(self.memory.get("theme", "cyber")).lower()
        UI_THEME = saved_theme if saved_theme in THEMES else "cyber"
        self._last_reply: str = ""
        self._anim_tick: int = 0
        self.voice_enabled: bool = bool(self.memory.get("voice_enabled", False))
        self._active_quiz: dict[str, Any] | None = None
        self._session_log: list[tuple[str, str]] = []
        self._last_topic: str = ""
        self.entries = load_all_knowledge()
        self._busy = False
        self._splash_active = True
        self._splash_task: asyncio.Task[None] | None = None
        self._input_history: list[str] = []
        self._history_idx: int = -1

    def compose(self) -> ComposeResult:
        with Container(id="splash-screen"):
            with Vertical(id="splash-card"):
                yield Static(render_multicolor_logo(0, 0.25), id="splash-logo")
                yield Label(
                    f"OFFLINE KNOWLEDGE ENGINE  ·  {len(self.entries)} ENTRIES  ·  LANG: {UI_LANG.upper()}",
                    id="splash-sub",
                    markup=False,
                )
                yield Label("░░░░░░░░░░░░░░░░░░░░░░░░  0%", id="splash-bar", markup=False)
                yield Button(t("skip_splash"), id="skip-splash-btn")

        with Container(id="main-app", classes="hidden"):
            with Horizontal(id="app-header"):
                yield Label(t("brand"), id="logo", markup=False)
                yield Label(f"🔥 VIBE: {VIBE_MODE.upper()}", id="pill-vibe", markup=False)
                yield Label(f"🌐 LANG: {UI_LANG.upper()}", id="pill-lang", markup=False)
                yield Label(self._header_text(), id="status-summary", markup=False)
                yield Label(t("ready"), id="live-indicator", markup=False)

            with Horizontal(id="body-split"):
                with Vertical(id="left-panel"):
                    yield Label(t("telemetry_title"), id="lbl-telemetry", classes="section-lbl", markup=False)
                    yield Static(self._telemetry_text(), id="vault-telemetry", classes="panel-info", markup=False)
                    yield Static(render_shaded_animal(0, False), id="animal-box", markup=False)
                    yield Static("", id="loader-bar", markup=False)
                    yield Static(render_signal_wave(0, False), id="wave-box", markup=False)
                    yield Label(t("commands_title"), id="lbl-commands", classes="section-lbl", markup=False)
                    yield Static(
                        "/help\n/stats\n/search <term>\n/vibe [spicy|classic]\n/lang [en|ur|ps|ar]\n/remember <note>\n/teach t | k1,k2 | ans",
                        classes="panel-info",
                        markup=False,
                    )
                    yield Label(t("shortcuts_title"), id="lbl-shortcuts", classes="section-lbl", markup=False)
                    yield Static(
                        "Enter · Send message\nCtrl+V · Switch vibe\nCtrl+L · Clear feed\nCtrl+Q · Quit app",
                        classes="panel-info",
                        markup=False,
                    )

                with Vertical(id="main-column"):
                    with VerticalScroll(id="messages-scroll"):
                        yield MessageCard(
                            DEFAULT_BOT_NAME,
                            t("welcome", lang=UI_LANG.upper(), count=len(self.entries)),
                            is_user=False,
                        )
                    with Horizontal(id="quick-bar"):
                        yield Button("📊 /stats", id="chip-stats", classes="chip-btn")
                        yield Button("🌶️ /vibe", id="chip-vibe", classes="chip-btn")
                        yield Button("🌐 /lang", id="chip-lang", classes="chip-btn")
                        yield Button("🎨 /theme", id="chip-theme", classes="chip-btn")
                        yield Button("🔊 /voice", id="chip-voice", classes="chip-btn")
                        yield Button("🎲 /random", id="chip-random", classes="chip-btn")
                        yield Button("🧠 /quiz", id="chip-quiz", classes="chip-btn")
                        yield Button("❓ /help", id="chip-help", classes="chip-btn")
                        yield Button("💾 /export", id="chip-export", classes="chip-btn")
                        yield Button("🧹 Clear", id="chip-clear", classes="chip-btn")
                    with Horizontal(id="composer-row"):
                        yield Input(
                            placeholder=t("placeholder"),
                            id="chat-input",
                        )
                        yield Button(t("send"), id="send-action")

            yield Footer()

    def on_mount(self) -> None:
        self._splash_task = asyncio.create_task(self._run_splash_animation())
        self.set_interval(0.22, self._tick_live_widgets)

    async def _run_splash_animation(self) -> None:
        total_steps = 24
        try:
            for step in range(1, total_steps + 1):
                if not self._splash_active:
                    return
                ratio = min(1.0, step / 12.0)
                pct = int((step / total_steps) * 100)
                filled = int((pct / 100) * 24)
                bar = "█" * filled + "░" * (24 - filled)
                self.query_one("#splash-logo", Static).update(render_multicolor_logo(step, ratio))
                self.query_one("#splash-bar", Label).update(f"{bar}  {pct:3d}%")
                await asyncio.sleep(0.085)

            for shimmer in range(total_steps + 1, total_steps + 7):
                if not self._splash_active:
                    return
                self.query_one("#splash-logo", Static).update(render_multicolor_logo(shimmer, 1.0))
                await asyncio.sleep(0.08)

            self._finish_splash()
        except asyncio.CancelledError:
            return

    def _finish_splash(self) -> None:
        if not self._splash_active:
            return
        self._splash_active = False
        if self._splash_task and not self._splash_task.done():
            self._splash_task.cancel()
        self.query_one("#splash-screen", Container).add_class("hidden")
        self.query_one("#main-app", Container).remove_class("hidden")
        self._apply_theme()
        self.query_one("#chat-input", Input).focus()

    def action_skip_splash(self) -> None:
        if self._splash_active:
            self._finish_splash()

    def _header_text(self) -> str:
        handle = self.memory.get("handle", "Operator")
        return f"OFFLINE ENGINE  ·  {handle}  ·  {len(self.entries)} entries"

    def _telemetry_text(self) -> str:
        packs = len(get_knowledge_stats())
        notes = len(self.memory.get("notes", []))
        return (
            f"Categories : {packs}\n"
            f"Entries    : {len(self.entries)}\n"
            f"Saved Notes: {notes}\n"
            f"Lang       : {UI_LANG.upper()}\n"
            f"Mode       : {VIBE_MODE.upper()}\n"
            f"Quiz Score : {self.memory.get('quiz_score', 0)} (🔥 {self.memory.get('quiz_streak', 0)})"
            + (f"\nGoal       : {self.memory.get('pinned_goal')}" if self.memory.get("pinned_goal") else "")
        )


    def _tick_live_widgets(self) -> None:
        self._anim_tick += 1
        try:
            self.query_one("#wave-box", Static).update(
                render_signal_wave(self._anim_tick, self._busy)
            )
            self.query_one("#animal-box", Static).update(
                render_shaded_animal(self._anim_tick, self._busy)
            )
            loader = self.query_one("#loader-bar", Static)
            if self._busy:
                glyph = SPINNER_GLYPHS[self._anim_tick % len(SPINNER_GLYPHS)]
                pos = self._anim_tick % 14
                bar = "".join("█" if i == pos else "░" for i in range(14))
                loader.update(f"{glyph} [{bar}]")
            else:
                loader.update("")
        except Exception:
            pass

    def _set_live_status(self, text: str, busy: bool = False) -> None:
        self._busy = busy
        lbl = self.query_one("#live-indicator", Label)
        lbl.update(text)
        lbl.styles.color = "#fbbf24" if busy else "#34d399"


    def _apply_theme(self, target_card: MessageCard | None = None) -> None:
        pal = THEMES.get(UI_THEME, THEMES["cyber"])
        rtl = is_rtl_lang(UI_LANG)
        main_app = self.query_one("#main-app", Container)
        if rtl:
            main_app.add_class("rtl-mode")
        else:
            main_app.remove_class("rtl-mode")

        self.query_one("#logo", Label).styles.color = pal["accent"]
        self.query_one("#composer-row", Horizontal).styles.border = ("round", pal["accent"])
        self.query_one("#send-action", Button).styles.background = pal["accent"]

        cards = [target_card] if target_card is not None else list(self.query(MessageCard))
        for card in cards:
            if card is None:
                continue
            if card.has_class("user-bubble"):
                card.styles.background = pal["user_bg"]
                card.styles.border_right = ("thick", pal["accent"]) if not rtl else ("round", "#1d4ed8")
                card.styles.border_left = ("thick", pal["accent"]) if rtl else ("round", "#1d4ed8")
                for lbl in card.query(".user-sender"):
                    lbl.styles.color = pal["user_label"]
            else:
                card.styles.border_left = ("thick", pal["bot_accent"]) if not rtl else ("round", "#1f2937")
                card.styles.border_right = ("thick", pal["bot_accent"]) if rtl else ("round", "#1f2937")
                for lbl in card.query(".bot-sender"):
                    lbl.styles.color = pal["bot_label"]

    def _refresh_hud(self) -> None:
        self.query_one("#logo", Label).update(t("brand"))
        self.query_one("#pill-vibe", Label).update(f"🔥 VIBE: {VIBE_MODE.upper()}")
        self.query_one("#pill-lang", Label).update(f"🌐 LANG: {UI_LANG.upper()}")
        self.query_one("#status-summary", Label).update(self._header_text())
        self.query_one("#live-indicator", Label).update(t("thinking") if self._busy else t("ready"))
        self.query_one("#lbl-telemetry", Label).update(t("telemetry_title"))
        self.query_one("#lbl-commands", Label).update(t("commands_title"))
        self.query_one("#lbl-shortcuts", Label).update(t("shortcuts_title"))
        self.query_one("#vault-telemetry", Static).update(self._telemetry_text())
        self.query_one("#chat-input", Input).placeholder = t("placeholder")
        self.query_one("#send-action", Button).label = t("send")
        self._apply_theme()

    async def _push_card(self, sender: str, text: str, is_user: bool) -> None:
        scroll = self.query_one("#messages-scroll", VerticalScroll)
        if not is_user:
            self._last_reply = text
        card = MessageCard(sender, text, is_user=is_user)
        await scroll.mount(card)
        self._apply_theme(target_card=card)
        scroll.scroll_end(animate=False)

    async def _send_prompt(self, override_text: str | None = None) -> None:
        if self._busy:
            return
        inp = self.query_one("#chat-input", Input)
        raw = (override_text if override_text is not None else inp.value).strip()
        if not raw:
            inp.focus()
            return
        if override_text is None:
            inp.value = ""
            if not self._input_history or self._input_history[-1] != raw:
                self._input_history.append(raw)
            self._history_idx = len(self._input_history)

        handle = str(self.memory.get("handle", "Operator"))
        await self._push_card(handle, raw, is_user=True)

        self._set_live_status(t("thinking"), busy=True)
        await asyncio.sleep(0.01)
        self._session_log.append(("user", raw))
        reply = await self._route_prompt(raw)
        self._session_log.append(("bot", reply))
        if self.voice_enabled and not raw.lower().startswith("/voice"):
            speak_offline(reply, UI_LANG)
        await self._push_card(DEFAULT_BOT_NAME, reply, is_user=False)
        self._set_live_status(t("ready"), busy=False)

        hist = list(self.memory.get("history", []))
        hist.append({"ts": datetime.now().isoformat(timespec="seconds"), "q": raw, "a": reply})
        self.memory["history"] = hist[-100:]
        save_memory(self.memory)
        self._refresh_hud()
        inp.focus()

    async def _route_prompt(self, raw: str) -> str:
        global VIBE_MODE, UI_LANG
        lower = raw.lower()

        if lower == "/help":
            return (
                "**Commands:** `/stats`, `/search <term>`, `/vibe [spicy|classic]`, "
                "`/lang [en|ur|ps|ar]`, `/remember <note>`, `/memory`, `/teach tag | kw1, kw2 | reply`"
            )


        if lower == "/doctor":
            if not DATA_DIR.exists():
                return "Vault check: `data/` directory is missing."
            json_files = sorted(DATA_DIR.rglob("*.json"))
            bad_files: list[str] = []
            thin_entries: list[str] = []
            total_items = 0
            for jf in json_files:
                try:
                    parsed = json.loads(jf.read_text(encoding="utf-8"))
                except Exception as exc:
                    bad_files.append(f"`{jf.relative_to(APP_DIR)}` ({exc})")
                    continue
                if not isinstance(parsed, list):
                    bad_files.append(f"`{jf.relative_to(APP_DIR)}` (root is not a JSON list)")
                    continue
                for idx, entry in enumerate(parsed):
                    total_items += 1
                    if not isinstance(entry, dict):
                        thin_entries.append(f"`{jf.name}`#{idx} (non-object)")
                        continue
                    kws = entry.get("keywords") or []
                    body = (
                        (entry.get("responses") or [None])[0]
                        or entry.get("bio")
                        or entry.get("summary")
                        or ""
                    )
                    if not kws or not str(body).strip():
                        thin_entries.append(f"`{jf.name}`:`{entry.get('tag', idx)}` (missing keywords or reply)")

            summary = [
                "**Vault Doctor Report**",
                f"- JSON files scanned: **{len(json_files)}**",
                f"- Total entries: **{total_items}**",
                f"- Broken JSON files: **{len(bad_files)}**",
                f"- Incomplete entries: **{len(thin_entries)}**",
            ]
            if bad_files:
                summary.append("**Errors:** " + ", ".join(bad_files[:6]))
            if thin_entries:
                summary.append("**Warnings:** " + ", ".join(thin_entries[:6]))
            if not bad_files and not thin_entries:
                summary.append("- Status: **Healthy — zero structural issues found.**")
            return "\n".join(summary)

        if lower.startswith("/history"):
            term = raw[len("/history"):].strip().lower()
            hist = list(self.memory.get("history", []))
            if not hist:
                return "Session history is currently empty."
            if not term:
                recent = hist[-6:]
                return "**Recent Session Turns:**\n" + "\n".join(
                    f"- `[{h.get('ts', '')}]` **{h.get('q', '')}** → {str(h.get('a', '')).splitlines()[0][:80]}"
                    for h in recent
                )
            matches = [
                h for h in hist
                if term in str(h.get("q", "")).lower() or term in str(h.get("a", "")).lower()
            ]
            if not matches:
                return f"No history turns matched **`{term}`**."
            return f"**History Matches for `{term}`:**\n" + "\n".join(
                f"- `[{h.get('ts', '')}]` **{h.get('q', '')}** → {str(h.get('a', '')).splitlines()[0][:85]}"
                for h in matches[-8:]
            )





        if lower.startswith("/remember"):
            fact = raw[len("/remember"):].strip()
            if not fact:
                return "Usage: `/remember <fact or preference to save>`"
            memories = self.memory.setdefault("saved_memories", [])
            if any(str(m).lower() == fact.lower() for m in memories):
                return f"🧠 Already in saved memory:\n> {fact}"
            memories.append(fact)
            save_memory(self.memory)
            return f"🧠 **Saved to Memory** (`#{len(memories)}`):\n> {fact}"

        if lower == "/memories":
            memories = self.memory.get("saved_memories", [])
            if not memories:
                return "🧠 No saved memories yet. Add one with `/remember <fact>`."
            lines = [f"{idx}. {m}" for idx, m in enumerate(memories, start=1)]
            return "### 🧠 Saved Memories (`memory.json`)\n" + "\n".join(lines)

        if lower.startswith("/forget"):
            arg = raw[len("/forget"):].strip()
            memories = self.memory.get("saved_memories", [])
            if not arg.isdigit():
                return "Usage: `/forget <number>` (see `/memories` for numbers)"
            idx = int(arg) - 1
            if idx < 0 or idx >= len(memories):
                return f"Memory `#{arg}` not found. Run `/memories` to view valid IDs."
            removed = memories.pop(idx)
            save_memory(self.memory)
            return f"🗑️ Removed memory `#{arg}`:\n> {removed}"

        if lower.startswith("/fix"):
            target = raw[len("/fix"):].strip()
            if not target:
                return "Usage: `/fix <sentence to check and clean up>`"
            changed, corrected, notes = suggest_sentence_correction(target)
            if not changed:
                return f"✅ Looks solid already:\n> {target}"
            detail = ", ".join(notes) if notes else "cleaned spacing/punctuation"
            return (
                f"✍️ **Suggested Correction** ({detail}):\n"
                f"> {corrected}"
            )

        if lower.startswith("/voice"):
            arg = raw[len("/voice"):].strip().lower()
            if arg == "on":
                self.voice_enabled = True
            elif arg == "off":
                self.voice_enabled = False
            elif arg == "test":
                ok, status_msg = speak_offline("DEVCHAT offline voice system online.", UI_LANG)
                return status_msg
            elif not arg:
                self.voice_enabled = not self.voice_enabled
            else:
                return "Usage: `/voice [on|off|test]`"
            self.memory["voice_enabled"] = self.voice_enabled
            save_memory(self.memory)
            state_label = "ON 🔊" if self.voice_enabled else "OFF 🔇"
            return f"Offline voice output set to **{state_label}** and saved to `memory.json`."


        if lower.startswith("/img"):
            img_prompt = raw[len("/img"):].strip()
            if not img_prompt:
                return "Usage: `/img <description of image to generate in CLI>`"
            art_block = generate_cli_art(img_prompt)
            png_path = write_png_file(img_prompt)
            return (
                f"### 🖼️ CLI Image Generated: `{img_prompt}`\n"
                f"- **Saved PNG:** `{png_path.as_posix()}`\n\n"
                f"```text\n{art_block}\n```"
            )

        if lower == "/pulse":
            rows = get_knowledge_stats()
            top_cats = ", ".join(f"`{c}` ({e})" for c, _, e in rows[:4]) or "none"
            turns = len(self.memory.get("history", []))
            notes = len(self.memory.get("notes", []))
            goal = self.memory.get("pinned_goal") or "none"
            return (
                "### ⚡ DEVCHAT System Pulse\n"
                f"- **Handle:** `{self.memory.get('handle', 'Operator')}`\n"
                f"- **Language / Theme / Vibe:** `{UI_LANG.upper()}` · `{UI_THEME.upper()}` · `{VIBE_MODE.upper()}`\n"
                f"- **Vault Entries:** **{len(self.entries)}** across {top_cats}\n"
                f"- **Session Turns / Notes:** **{turns}** turns · **{notes}** notes\n"
                f"- **Pinned Goal:** `{goal}`"
            )

        if lower == "/stats":
            rows = get_knowledge_stats()
            if not rows:
                return "No `data/` folders found."
            lines = ["| Category | Packs | Entries |", "|---|---:|---:|"]
            tot_p = tot_e = 0
            for cat, p_cnt, e_cnt in rows:
                tot_p += p_cnt
                tot_e += e_cnt
                lines.append(f"| `{cat}` | {p_cnt} | {e_cnt} |")
            lines.append(f"| **Total** | **{tot_p}** | **{tot_e}** |")
            return "\n".join(lines)

        if lower.startswith("/search"):
            term = raw[len("/search"):].strip()
            if not term:
                return "Usage: `/search <keyword>`"
            hits = search_all_knowledge(term)
            if not hits:
                return t("no_matches", term=term)
            return "\n".join(f"- **[{cat}] `{tag}`** — {prev}" for cat, tag, prev in hits)

        if lower.startswith("/lang"):
            arg = raw[len("/lang"):].strip().lower()
            if arg in UI_STRINGS:
                UI_LANG = arg
            elif not arg:
                order = ["en", "ur", "ps", "ar"]
                UI_LANG = order[(order.index(UI_LANG) + 1) % len(order)] if UI_LANG in order else "en"
            else:
                return t("lang_usage")
            self.memory["lang"] = UI_LANG
            save_memory(self.memory)
            self._refresh_hud()
            return t("lang_switched", lang=UI_LANG.upper())


        if lower.startswith("/theme"):
            arg = raw[len("/theme"):].strip().lower()
            if arg in THEMES:
                UI_THEME = arg
            elif not arg:
                order = list(THEMES.keys())
                UI_THEME = order[(order.index(UI_THEME) + 1) % len(order)] if UI_THEME in order else "cyber"
            else:
                return "Usage: `/theme [cyber|emerald|amber|rose]`"
            self.memory["theme"] = UI_THEME
            save_memory(self.memory)
            self._refresh_hud()
            return f"🎨 Theme switched to **{UI_THEME.upper()}** and saved to `memory.json`! ✅"

        if lower.startswith("/name"):
            new_handle = raw[len("/name"):].strip()
            if not new_handle:
                return f"Current handle: **{self.memory.get('handle', 'Operator')}**. Usage: `/name <your_name>`"
            self.memory["handle"] = new_handle
            save_memory(self.memory)
            self._refresh_hud()
            return f"🏷️ Display handle updated to **{new_handle}**! ✅"

        if lower == "/reload":
            self.entries = load_all_knowledge()
            self._refresh_hud()
            return f"🔄 Reloaded offline vault from `data/` — 📚 **{len(self.entries)}** entries active! ✅"


        if lower.startswith("/pin"):
            goal = raw[len("/pin"):].strip()
            if not goal:
                self.memory["pinned_goal"] = ""
                save_memory(self.memory)
                self._refresh_hud()
                return "🧹 Cleared pinned goal from sidebar telemetry."
            self.memory["pinned_goal"] = goal
            save_memory(self.memory)
            self._refresh_hud()
            return f"📌 Pinned active goal: **{goal}**! 🎯"

        if lower == "/copy":
            if not self._last_reply:
                return "No **DEVCHAT** reply available yet to copy."
            export_dir = APP_DIR / "exports"
            export_dir.mkdir(parents=True, exist_ok=True)
            out_file = export_dir / "last_reply.md"
            out_file.write_text(self._last_reply.strip() + "\n", encoding="utf-8")
            return "📋 Saved latest reply to `exports/last_reply.md`! ✅"


        if lower == "/quiz":
            candidates = [
                e for e in self.entries
                if (e.get("keywords") or []) and (
                    (e.get("responses") or [None])[0] or e.get("bio") or e.get("summary")
                )
            ]
            if not candidates:
                return "No quiz-ready entries found in `data/`."
            item = random.choice(candidates)
            self._active_quiz = item
            cat = str(item.get("_category", "core"))
            kws = [str(k) for k in item.get("keywords", [])]
            clue_kws = ", ".join(f"`{k}`" for k in kws[:3])
            body = str(
                (item.get("responses") or [None])[0]
                or item.get("bio")
                or item.get("summary")
                or ""
            )
            masked_body = body
            for k in kws:
                if len(k) > 2:
                    masked_body = masked_body.replace(k, "████").replace(k.title(), "████").replace(k.upper(), "████")
            return (
                f"### 🧠 Active Recall Quiz (`{cat}`)\n"
                f"**Clue Keywords:** {clue_kws}\n\n"
                f"> {masked_body}\n\n"
                "Reply with `/answer <your guess>` or type `/quiz` for another card!"
            )

        if lower.startswith("/answer"):
            if not self._active_quiz:
                return "No active quiz right now — type `/quiz` or tap **🧠 /quiz** first!"
            guess = raw[len("/answer"):].strip().lower()
            if not guess:
                return "Usage: `/answer <your guess>`"
            item = self._active_quiz
            tag = str(item.get("tag", "entry"))
            kws = [str(k).lower() for k in item.get("keywords", [])]
            body = str(
                (item.get("responses") or [None])[0]
                or item.get("bio")
                or item.get("summary")
                or ""
            )
            tag_words = [w for w in tag.lower().split("_") if len(w) > 2]
            matched = (
                any(guess in k or k in guess for k in kws)
                or any(w in guess for w in tag_words)
            )
            self._active_quiz = None
            if matched:
                score = int(self.memory.get("quiz_score", 0)) + 10
                streak = int(self.memory.get("quiz_streak", 0)) + 1
                self.memory["quiz_score"] = score
                self.memory["quiz_streak"] = streak
                save_memory(self.memory)
                self._refresh_hud()
                return (
                    f"✅ **Correct!** (`{tag}`) — **+10 pts** | Score: **{score}** | Streak: **🔥 {streak}**\n\n"
                    f"{body}"
                )
            self.memory["quiz_streak"] = 0
            save_memory(self.memory)
            self._refresh_hud()
            return (
                f"❌ **Not quite!** The answer was **`{tag}`** (streak reset to 0).\n\n"
                f"{body}"
            )

        if lower == "/random":
            if not self.entries:
                return "Your `data/` vault has no entries yet."
            item = random.choice(self.entries)
            cat = str(item.get("_category", "core"))
            tag = str(item.get("tag", "entry"))
            body = (
                (item.get("responses") or [None])[0]
                or item.get("bio")
                or item.get("summary")
                or ""
            )
            return apply_vibe(f"**[{cat} / `{tag}`]**\n\n{body}", tag)

        if lower.startswith("/vibe"):
            arg = raw[len("/vibe"):].strip().lower()
            VIBE_MODE = arg if arg in {"spicy", "classic"} else ("classic" if VIBE_MODE == "spicy" else "spicy")
            self.memory["vibe_mode"] = VIBE_MODE
            save_memory(self.memory)
            return t("vibe_switched", vibe=VIBE_MODE.upper())

        if lower.startswith("/remember "):
            note = raw[len("/remember "):].strip()
            if note:
                notes = list(self.memory.get("notes", []))
                notes.append(note)
                self.memory["notes"] = notes
                save_memory(self.memory)
                return t("saved_note", note=note)
            return "Usage: `/remember <note>`"


        if lower == "/export":
            export_dir = APP_DIR / "exports"
            export_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            out_file = export_dir / f"devchat_{stamp}.md"
            recent_hist = self.memory.get("history", [])[-30:]
            md_lines = [f"# DEVCHAT Session Export ({stamp})", ""]
            for turn in recent_hist:
                ts = turn.get("ts", "")
                q = turn.get("q", "")
                a = turn.get("a", "")
                md_lines.append(f"### [{ts}] Operator")
                md_lines.append(str(q))
                md_lines.append("")
                md_lines.append("### DEVCHAT")
                md_lines.append(str(a))
                md_lines.append("")
            out_file.write_text("\n".join(md_lines).strip() + "\n", encoding="utf-8")
            return "💾 Exported session transcript to `exports/" + out_file.name + "`! ✅"

        if lower == "/memory":
            notes = self.memory.get("notes", [])
            if not notes:
                return t("no_notes")
            return "**Saved Notes:**\n" + "\n".join(f"- {n}" for n in notes[-10:])

        if lower.startswith("/teach "):
            parts = [x.strip() for x in raw[len("/teach "):].split("|")]
            if len(parts) < 3 or not parts[0] or not parts[2]:
                return "Usage: `/teach tag | kw1, kw2 | response text`"
            tag = parts[0].lower().replace(" ", "_")
            kws = [k.strip().lower() for k in parts[1].split(",") if k.strip()]
            ans = "|".join(parts[2:]).strip()
            target = DATA_DIR / "core" / "general.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            items = load_json_list(target)
            items.append({"tag": tag, "keywords": kws or [tag], "responses": [ans]})
            target.write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            self.entries = load_all_knowledge()
            return f"🧠 Learned **`{tag}`** (total entries: 📚 **{len(self.entries)}**)! ✅"

        return apply_vibe(find_best_reply(raw, self.entries), raw)

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "chat-input":
            await self._send_prompt()

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid == "skip-splash-btn":
            self._finish_splash()
        elif bid == "send-action":
            await self._send_prompt()
        elif bid == "chip-stats":
            await self._send_prompt("/stats")
        elif bid == "chip-vibe":
            await self._send_prompt("/vibe")
        elif bid == "chip-lang":
            await self._send_prompt("/lang")
        elif bid == "chip-theme":
            await self._send_prompt("/theme")
        elif bid == "chip-voice":
            await self._send_prompt("/voice")
        elif bid == "chip-export":
            await self._send_prompt("/export")
        elif bid == "chip-random":
            await self._send_prompt("/random")
        elif bid == "chip-quiz":
            await self._send_prompt("/quiz")
        elif bid == "chip-help":
            await self._send_prompt("/help")
        elif bid == "chip-clear":
            self.action_clear_chat()
            self.query_one("#chat-input", Input).focus()


    def on_key(self, event: events.Key) -> None:
        if self._splash_active:
            return
        inp = self.query_one("#chat-input", Input)
        if not inp.has_focus or not self._input_history:
            return
        if event.key == "up":
            event.prevent_default()
            if self._history_idx > 0:
                self._history_idx -= 1
            else:
                self._history_idx = 0
            inp.value = self._input_history[self._history_idx]
            inp.cursor_position = len(inp.value)
        elif event.key == "down":
            event.prevent_default()
            if self._history_idx < len(self._input_history) - 1:
                self._history_idx += 1
                inp.value = self._input_history[self._history_idx]
                inp.cursor_position = len(inp.value)
            else:
                self._history_idx = len(self._input_history)
                inp.value = ""

    def action_clear_chat(self) -> None:
        scroll = self.query_one("#messages-scroll", VerticalScroll)
        for child in list(scroll.children):
            child.remove()

    def action_toggle_vibe(self) -> None:
        global VIBE_MODE
        VIBE_MODE = "classic" if VIBE_MODE == "spicy" else "spicy"
        self.memory["vibe_mode"] = VIBE_MODE
        save_memory(self.memory)
        self._refresh_hud()


def main() -> None:
    DevchatGUI().run()


if __name__ == "__main__":
    main()
