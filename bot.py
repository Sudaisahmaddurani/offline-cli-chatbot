import json
import random
import re
import sys
import time
from datetime import datetime
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path
from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text
from code_gen import generate_code_snippet

DEFAULT_USER_ROLE = "Developer"
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
KB_PATH = DATA_DIR / "core" / "general.json"
PEOPLE_PATH = DATA_DIR / "people" / "famous_people.json"
GEO_PATH = DATA_DIR / "geography" / "world_geography.json"
MEMORY_PATH = BASE_DIR / "memory.json"
console = Console(highlight=False)
LAST_RESPONSES: dict[str, str] = {}
PEOPLE_CACHE: list[dict] = []
GEOGRAPHY_CACHE: list[dict] = []

CAT_FRAMES = [
    " /\\_/\\  \n( o.o ) \n > ^ <  ",
    " /\\_/\\  \n( -.- ) \n > ^ <  ",
    " /\\_/\\  \n( o.o )~\n > ^ <  ",
    " /\\_/\\  \n( ^.^ )~\n > ^ <  ",
]


def now_stamp() -> str:
    return datetime.now().strftime("%H:%M")


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def default_memory() -> dict:
    return {
        "user": {
            "handle": "",
            "role": DEFAULT_USER_ROLE,
            "facts": [],
        },
        "history": [],
    }


def load_memory(path: Path) -> dict:
    if not path.exists():
        data = default_memory()
        save_memory(path, data)
        return data
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        data = default_memory()
    data.setdefault("user", default_memory()["user"])
    data["user"].setdefault("handle", "")
    data["user"].setdefault("role", DEFAULT_USER_ROLE)
    data["user"].setdefault("facts", [])
    data.setdefault("history", [])
    return data


def save_memory(path: Path, memory: dict) -> None:
    path.write_text(json.dumps(memory, indent=2) + "\n", encoding="utf-8")


def get_user_handle(memory: dict) -> str:
    return (memory.get("user", {}).get("handle") or "").strip()


def get_user_role(memory: dict) -> str:
    return (memory.get("user", {}).get("role") or DEFAULT_USER_ROLE).strip()


def extract_user_name(raw_input: str) -> str:
    cleaned = raw_input.strip()
    cleaned = re.sub(r"^(?:hi|hello|hey|salam)[,\s!]+", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(
        r"^(?:my name is|i am|im|i\'m|call me|it is|its|it\'s)\s+",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    cleaned = re.sub(r"^[^a-zA-Z0-9_-]+|[^a-zA-Z0-9_.-]+$", "", cleaned)
    return cleaned[:32] if cleaned else "guest"


def set_user_handle(memory: dict, name: str) -> str:
    handle = extract_user_name(name)
    memory["user"]["handle"] = handle
    save_memory(MEMORY_PATH, memory)
    return handle


def add_user_fact(memory: dict, fact: str) -> None:
    cleaned = fact.strip()
    if not cleaned:
        return
    facts = memory["user"]["facts"]
    if cleaned not in facts:
        facts.append(cleaned)
    save_memory(MEMORY_PATH, memory)


def record_turn(memory: dict, role: str, text: str, topic: str | None = None) -> None:
    entry = {
        "time": now_iso(),
        "role": role,
        "text": text,
    }
    if topic:
        entry["topic"] = topic
    memory["history"].append(entry)
    memory["history"] = memory["history"][-60:]
    save_memory(MEMORY_PATH, memory)


def personalize_text(text: str, user_handle: str) -> str:
    updated = re.sub(r"\bsudaisahmaddurani\b", user_handle, text, flags=re.IGNORECASE)
    if user_handle.lower() in updated.lower():
        return updated
    return f"{user_handle}, {updated[0].lower() + updated[1:]}" if updated else user_handle


def load_json_list(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_knowledge(path: Path) -> list[dict]:
    entries: list[dict] = []
    if DATA_DIR.exists():
        for json_file in sorted(DATA_DIR.rglob("*.json")):
            if json_file.parent.name in {"people", "geography"}:
                continue
            for item in load_json_list(json_file):
                if "responses" not in item:
                    fallback_text = item.get("summary") or item.get("bio") or item.get("answer")
                    if fallback_text:
                        item = {**item, "responses": [fallback_text]}
                entries.append(item)
    return entries or load_json_list(path)


def load_people(path: Path) -> list[dict]:
    return load_json_list(path)


def load_geography(path: Path) -> list[dict]:
    return load_json_list(path)


def teach_knowledge(path: Path, tag: str, keywords: list[str], response: str) -> None:
    entries = load_json_list(path)
    clean_tag = re.sub(r"[^a-z0-9_-]+", "_", tag.strip().lower()).strip("_") or "custom"
    clean_kws = [k.strip().lower() for k in keywords if k.strip()]
    clean_resp = response.strip()
    if not clean_resp:
        return
    for entry in entries:
        if entry.get("tag") == clean_tag:
            existing_kws = {str(k).lower() for k in entry.get("keywords", [])}
            for kw in clean_kws:
                if kw not in existing_kws:
                    entry.setdefault("keywords", []).append(kw)
                    existing_kws.add(kw)
            entry.setdefault("responses", []).append(clean_resp)
            path.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
            return
    entries.append({
        "tag": clean_tag,
        "keywords": clean_kws or [clean_tag],
        "responses": [clean_resp],
    })
    path.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


def lookup_people(normalized_text: str, people: list[dict]) -> tuple[str, str] | None:
    if not normalized_text or not people:
        return None
    tokens = set(normalized_text.split())
    padded = f" {normalized_text} "
    best_person = None
    best_score = 0
    for person in people:
        score = 0
        for kw in person.get("keywords", []):
            kw_clean = " ".join(re.findall(r"[a-z0-9_+-]+", kw.lower()))
            if not kw_clean:
                continue
            if " " in kw_clean:
                if f" {kw_clean} " in padded:
                    score += 4
            elif kw_clean in tokens:
                score += 2
        if score > best_score:
            best_score = score
            best_person = person
    if best_person and best_score >= 2:
        return best_person["bio"], best_person.get("tag", "biography")
    return None


def lookup_geography(normalized_text: str, geo_entries: list[dict]) -> tuple[str, str] | None:
    if not normalized_text or not geo_entries:
        return None
    tokens = set(normalized_text.split())
    padded = f" {normalized_text} "
    best_entry = None
    best_score = 0
    for item in geo_entries:
        score = 0
        for kw in item.get("keywords", []):
            kw_clean = " ".join(re.findall(r"[a-z0-9_+-]+", kw.lower()))
            if not kw_clean:
                continue
            if " " in kw_clean:
                if f" {kw_clean} " in padded:
                    score += 3
            elif kw_clean in tokens:
                score += 2
        if score > best_score:
            best_score = score
            best_entry = item
    if best_entry and best_score >= 2:
        return best_entry["summary"], best_entry.get("tag", "geography")
    return None


def build_vocabulary(knowledge: list[dict]) -> tuple[set[str], list[str]]:
    single_words: set[str] = set()
    phrases: list[str] = []
    for entry in knowledge + PEOPLE_CACHE + GEOGRAPHY_CACHE:
        for kw in entry.get("keywords", []):
            clean = " ".join(re.findall(r"[a-z0-9_+-]+", kw.lower()))
            if not clean:
                continue
            if " " in clean:
                phrases.append(clean)
            else:
                single_words.add(clean)
            for part in clean.split():
                if len(part) >= 3:
                    single_words.add(part)
    return single_words, phrases


def autocorrect_query(
    normalized_text: str, single_words: set[str], phrases: list[str]
) -> tuple[str, str | None]:
    if not normalized_text:
        return normalized_text, None

    best_phrase = None
    best_ratio = 0.0
    for phrase in phrases:
        ratio = SequenceMatcher(None, normalized_text, phrase).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_phrase = phrase

    if best_phrase and best_ratio >= 0.78 and best_phrase != normalized_text:
        return best_phrase, best_phrase

    words = normalized_text.split()
    corrected_words: list[str] = []
    changed = False

    for word in words:
        if len(word) < 3 or word in single_words:
            corrected_words.append(word)
            continue
        cutoff = 0.80 if len(word) <= 4 else 0.74
        matches = get_close_matches(word, single_words, n=1, cutoff=cutoff)
        if matches and matches[0] != word:
            corrected_words.append(matches[0])
            changed = True
        else:
            corrected_words.append(word)

    corrected_text = " ".join(corrected_words)
    return corrected_text, (corrected_text if changed else None)


def generate_reply(
    user_text: str, knowledge: list[dict], memory: dict, last_topic: str | None
) -> tuple[str, str | None]:
    user_handle = get_user_handle(memory) or "Developer"
    raw_normalized = " ".join(re.findall(r"[a-z0-9_+-]+", user_text.lower()))
    single_words, phrases = build_vocabulary(knowledge)
    normalized_text, fixed_to = autocorrect_query(raw_normalized, single_words, phrases)
    tokens = set(normalized_text.split())

    def attach_typo_note(reply_text: str) -> str:
        msg = personalize_text(reply_text, user_handle)
        if fixed_to:
            return f"_Auto-corrected typo → `{fixed_to}`_\n\n{msg}"
        return msg

    name_change = re.match(
        r"^(?:my name is|call me|change my name to)\s+(.+)$",
        user_text.strip(),
        flags=re.IGNORECASE,
    )
    if name_change:
        new_handle = set_user_handle(memory, name_change.group(1))
        return f"Got it! I have updated your name to **{new_handle}** in **the Arcane Vault**.", "profile"

    if any(phrase in f" {normalized_text} " for phrase in {" what is my name ", " whats my name "}):
        return f"You are **{user_handle}** ({get_user_role(memory)}), sealed inside **the Arcane Vault**.", "profile"

    geo_hit = lookup_geography(normalized_text, GEOGRAPHY_CACHE)
    if geo_hit:
        geo_text, geo_tag = geo_hit
        return attach_typo_note(geo_text), geo_tag

    person_hit = lookup_people(normalized_text, PEOPLE_CACHE)
    if person_hit:
        bio_text, person_tag = person_hit
        return attach_typo_note(bio_text), person_tag

    code_result = generate_code_snippet(normalized_text)
    if code_result:
        snippet_md, topic_tag = code_result
        return attach_typo_note(f"Here is a starter snippet for you:\n\n{snippet_md}"), topic_tag

    if any(phrase in f" {normalized_text} " for phrase in {" what do you remember ", " my notes ", " my memory ", " what do you know about me "}):
        facts = memory["user"].get("facts", [])
        if facts:
            bullet_list = "\n".join(f"- {item}" for item in facts)
            return attach_typo_note(f"Here is what I have sealed inside **the Arcane Vault**:\n{bullet_list}"), "memory"
        return attach_typo_note("You haven\'t saved any personal notes yet. Use `/remember <fact>` to seal one in **the Arcane Vault**."), "memory"

    best_entry = None
    best_score = 0

    for entry in knowledge:
        keywords = entry.get("keywords", [])
        score = 0
        for kw in keywords:
            kw_clean = " ".join(re.findall(r"[a-z0-9_+-]+", kw.lower()))
            if not kw_clean:
                continue
            if " " in kw_clean:
                if f" {kw_clean} " in f" {normalized_text} ":
                    score += 2
            elif kw_clean in tokens:
                score += 1
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry and best_score > 0:
        tag = best_entry.get("tag", "general")
        choices = best_entry.get("responses", ["Got it."])
        last_used = LAST_RESPONSES.get(tag)
        pool = [c for c in choices if c != last_used] or choices
        reply = random.choice(pool)
        LAST_RESPONSES[tag] = reply
        return attach_typo_note(reply), tag

    if last_topic and any(word in tokens for word in {"more", "another", "example", "tip"}):
        for entry in knowledge:
            if entry.get("tag") == last_topic and entry.get("responses"):
                return attach_typo_note(random.choice(entry["responses"])), last_topic

    fallbacks = [
        f"Hey {user_handle}, I don\'t have a scroll for that yet. Ask about **git**, **linux**, **python**, **cybersecurity**, **geography**, or **famous personalities**, or save a note with `/remember`.",
        f"No match found in the local scrolls for that, {user_handle}. Type `/help` for commands or teach me with `/teach`.",
    ]
    return attach_typo_note(random.choice(fallbacks)), "general"


def build_banner_panel(memory: dict, frame_idx: int = 0) -> Panel:
    user_handle = get_user_handle(memory) or "New User"
    user_role = get_user_role(memory)
    facts_count = len(memory["user"].get("facts", []))

    logo = Text()
    logo.append("◆ ", style="bold cyan")
    logo.append("DEVCHAT", style="bold white")
    logo.append("  //  ", style="dim")
    logo.append("Local Offline Studio", style="cyan")

    meta = Text()
    meta.append(user_handle, style="bold white")
    meta.append(f" ({user_role})", style="cyan")
    meta.append(f"  ·  vault: {facts_count} notes", style="green")

    cmds = Text("/help  /vibe  /stats  /search  /code  /remember  /teach  /memory  /exit", style="dim")

    left_col = Text.assemble(logo, "\n", meta, "\n", cmds)
    cat_art = Text(CAT_FRAMES[frame_idx % len(CAT_FRAMES)], style="grey42")

    grid = Table.grid(expand=True)
    grid.add_column(ratio=1)
    grid.add_column(justify="right", width=11)
    grid.add_row(left_col, cat_art)

    return Panel(
        grid,
        border_style="grey30",
        padding=(0, 2),
    )


def animate_cat_banner(memory: dict, cycles: int = 8, delay: float = 0.13) -> None:
    with Live(
        build_banner_panel(memory, 0),
        console=console,
        refresh_per_second=12,
        transient=True,
    ) as live:
        for i in range(cycles):
            live.update(build_banner_panel(memory, i))
            time.sleep(delay)
    console.print(build_banner_panel(memory, 0))


def show_header(memory: dict) -> None:
    console.clear()
    console.print()
    animate_cat_banner(memory, cycles=8, delay=0.13)
    console.print()


def render_user_message(text: str, stamp: str, memory: dict) -> None:
    user_handle = get_user_handle(memory) or "Guest"
    user_role = get_user_role(memory)
    max_width = max(24, min(console.width - 6, 72))
    header = Text(justify="right")
    header.append(f"{user_handle} · {user_role}", style="bold cyan")
    header.append(f"  {stamp}", style="dim")

    body = Text(text, style="white", justify="left")
    bubble = Panel(
        Text.assemble(header, "\n", body),
        border_style="cyan",
        padding=(0, 2),
        width=min(max_width, max(len(text) + 6, len(f"{user_handle} · {user_role}  {stamp}") + 6)),
    )
    console.print(Align.right(bubble))
    console.print()


def animate_thinking() -> None:
    cat_steps = ["(=^･ω･^=)  thinking.", "(=^･-･^=)  thinking..", "(=^･ω･^=)ﾉ thinking..."]
    with Live(console=console, refresh_per_second=12, transient=True) as live:
        for step in cat_steps:
            live.update(Text(f"  {step}", style="grey50"))
            time.sleep(0.18)


def stream_assistant_message(markdown_text: str, topic: str | None, stamp: str) -> None:
    max_width = max(28, min(console.width - 6, 78))
    header = Text()
    header.append("Assistant", style="bold green")
    header.append(f"  {stamp}", style="dim")
    if topic:
        header.append(f"  ·  {topic}", style="dim")

    words = markdown_text.split(" ")
    current = ""
    with Live(console=console, refresh_per_second=24, transient=True) as live:
        for idx, word in enumerate(words):
            current = word if idx == 0 else f"{current} {word}"
            panel = Panel(
                Group(header, Text(""), Markdown(current)),
                border_style="grey37",
                padding=(0, 2),
                width=max_width,
            )
            live.update(Align.left(panel))
            time.sleep(0.03)

    final_panel = Panel(
        Group(header, Text(""), Markdown(markdown_text)),
        border_style="grey37",
        padding=(0, 2),
        width=max_width,
    )
    console.print(Align.left(final_panel))
    console.print(Rule(style="grey15"))
    console.print()


VIBE_MODE = "spicy"

SPICY_INTROS = [
    "Alright, check this out — ",
    "Easy one. ",
    "Here is the real deal: ",
    "Straight from the local vault: ",
    "Boom — got you covered: ",
]

SPICY_OUTROS = [
    "\n\n*Clean, offline, zero cloud drama.*",
    "\n\n*Drop another question whenever you are ready.*",
    "\n\n*Keep that terminal cooking.*",
    "\n\n*No Wi-Fi needed for that one.*",
]

SPICY_FALLBACKS = [
    "My offline scrolls are drawing a blank on that one. Teach me with `/teach topic | kw1, kw2 | reply` or try `/search <word>`.",
    "Not in my local brain yet—and I refuse to hallucinate. Drop `/teach` to wire it into my `data/` vault.",
    "Zero hits in the offline archive. Hit `/help` or teach me that answer so I never miss it twice.",
]


def apply_vibe(reply: str, seed_text: str) -> str:
    if VIBE_MODE != "spicy" or not reply:
        return reply
    idx = sum(ord(c) for c in seed_text)
    intro = SPICY_INTROS[idx % len(SPICY_INTROS)]
    outro = SPICY_OUTROS[(idx // 3) % len(SPICY_OUTROS)]
    if reply.startswith(("```", "#", "|", "- ")):
        return f"{intro.strip()}\n\n{reply}{outro}"
    return f"{intro}{reply}{outro}"


def get_knowledge_stats() -> list[tuple[str, int, int]]:
    rows: list[tuple[str, int, int]] = []
    if not DATA_DIR.exists():
        return rows
    for folder in sorted(d for d in DATA_DIR.iterdir() if d.is_dir()):
        files = sorted(folder.glob("*.json"))
        entry_count = sum(len(load_json_list(f)) for f in files)
        rows.append((folder.name, len(files), entry_count))
    return rows


def search_all_knowledge(query: str) -> list[tuple[str, str, str]]:
    q = query.strip().lower()
    if not q:
        return []
    hits: list[tuple[str, str, str]] = []
    if DATA_DIR.exists():
        for json_file in sorted(DATA_DIR.rglob("*.json")):
            category = json_file.parent.name
            for item in load_json_list(json_file):
                tag = str(item.get("tag", "entry"))
                kws = ", ".join(str(k) for k in item.get("keywords", []))
                body = (
                    (item.get("responses") or [None])[0]
                    or item.get("bio")
                    or item.get("summary")
                    or ""
                )
                haystack = f"{category} {tag} {kws} {body}".lower()
                if q in haystack:
                    preview = body.replace("\n", " ").strip()
                    if len(preview) > 110:
                        preview = preview[:107] + "..."
                    hits.append((category, tag, preview))
    return hits[:12]


def render_prompt_dock(handle: str, role: str, draft: str = "") -> None:
    width = max(36, min(console.width - 8, 76))
    body_text = draft if draft else f"Type your message as {handle}..."
    body_style = "white" if draft else "dim italic"

    prompt_line = Text()
    prompt_line.append("› ", style="bold cyan")
    prompt_line.append(body_text, style=body_style)

    send_btn = Text(" [ Send ↵ ] ", style="bold black on cyan")

    bar = Table.grid(expand=True)
    bar.add_column(ratio=1)
    bar.add_column(justify="right", width=13)
    bar.add_row(prompt_line, send_btn)

    panel = Panel(
        bar,
        title=f"{handle} · {role}",
        title_align="center",
        border_style="cyan",
        padding=(0, 2),
        width=width,
    )
    console.print(Align.center(panel))


def read_centered_prompt(handle: str, role: str) -> str:
    render_prompt_dock(handle, role)
    pad = max(0, (console.width - 44) // 2)
    prefix = Text(" " * pad)
    prefix.append("Send (↵)", style="bold black on cyan")
    prefix.append(" › ", style="bold cyan")
    return console.input(prefix).strip()


def onboard_user_if_needed(memory: dict) -> None:
    if get_user_handle(memory):
        return

    ask_msg = "Welcome to **DEVCHAT**! Before we begin—**what\'s your name?**"
    stream_assistant_message(ask_msg, "onboarding", now_stamp())

    while not get_user_handle(memory):
        try:
            answer = read_centered_prompt("Guest", DEFAULT_USER_ROLE)
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Session closed.[/dim]")
            sys.exit(0)

        if not answer:
            continue
        if answer.lower() in {"/exit", "/quit"}:
            console.print("[dim]Session closed.[/dim]")
            sys.exit(0)

        handle = set_user_handle(memory, answer)
        render_user_message(answer, now_stamp(), memory)
        record_turn(memory, "user", answer, "onboarding")
        animate_thinking()
        welcome = (
            f"Nice to meet you, **{handle}**! I have sealed your profile inside **the Arcane Vault**.\n\n"
            "Ask about code, cybersecurity, geography, or famous personalities, or switch names anytime with `/name <new_name>`."
        )
        record_turn(memory, "assistant", welcome, "onboarding")
        stream_assistant_message(welcome, "onboarding", now_stamp())


def main() -> None:
    global VIBE_MODE
    global PEOPLE_CACHE, GEOGRAPHY_CACHE
    knowledge = load_knowledge(KB_PATH)
    PEOPLE_CACHE = load_people(PEOPLE_PATH)
    GEOGRAPHY_CACHE = load_geography(GEO_PATH)
    memory = load_memory(MEMORY_PATH)
    saved_vibe = memory.get("vibe_mode")
    if isinstance(saved_vibe, str) and saved_vibe.lower() in {"spicy", "classic"}:
        VIBE_MODE = saved_vibe.lower()
    last_topic: str | None = None
    show_header(memory)
    onboard_user_if_needed(memory)

    while True:
        user_handle = get_user_handle(memory) or "Guest"
        user_role = get_user_role(memory)
        try:
            user_input = read_centered_prompt(user_handle, user_role)
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Session closed.[/dim]")
            sys.exit(0)

        if not user_input:
            continue

        lower = user_input.lower()
        if lower in {"/exit", "/quit"}:
            console.print("[dim]Session closed.[/dim]")
            break

        if lower == "/clear":
            last_topic = None
            show_header(memory)
            console.print("[dim]Screen cleared (records remain safe inside the Arcane Vault).[/dim]\n")
            continue

        if lower.startswith("/name"):
            new_name = user_input[len("/name"):].strip()
            if new_name:
                updated = set_user_handle(memory, new_name)
                console.print(f"[green]Active user sealed in the Arcane Vault:[/green] [bold cyan]{updated}[/bold cyan]\n")
            else:
                console.print("[yellow]Usage: /name <your_name>[/yellow]\n")
            continue

        if lower.startswith("/remember "):
            fact = user_input[len("/remember "):].strip()
            if fact:
                add_user_fact(memory, fact)
                console.print(f"[green]Sealed inside the Arcane Vault:[/green] {fact}\n")
            else:
                console.print("[yellow]Usage: /remember <note or fact>[/yellow]\n")
            continue

        if lower.startswith("/teach "):
            raw = user_input[len("/teach "):].strip()
            parts = [p.strip() for p in raw.split("|", 2)]
            if len(parts) == 3 and all(parts):
                t_tag, t_kws_raw, t_resp = parts
                t_kws = [k.strip() for k in t_kws_raw.split(",") if k.strip()]
                teach_knowledge(KB_PATH, t_tag, t_kws, t_resp)
                knowledge = load_knowledge(KB_PATH)
                console.print(f"[green]Added to local scrolls[/green] under topic [cyan]{t_tag}[/cyan].\n")
            else:
                console.print("[yellow]Usage: /teach <topic> | <kw1, kw2> | <response text>[/yellow]\n")
            continue

        if lower.startswith("/code"):
            parts = user_input.split(maxsplit=2)
            forced_lang = parts[1] if len(parts) >= 2 else None
            forced_topic = parts[2] if len(parts) >= 3 else None
            generated = generate_code_snippet(
                user_input, forced_lang=forced_lang, forced_topic=forced_topic
            )
            if generated:
                snippet_md, topic_tag = generated
                reply = personalize_text(f"Here is a starter snippet for you:\n\n{snippet_md}", user_handle)
                stamp = now_stamp()
                render_user_message(user_input, stamp, memory)
                record_turn(memory, "user", user_input)
                animate_thinking()
                record_turn(memory, "assistant", reply, topic_tag)
                stream_assistant_message(reply, topic_tag, now_stamp())
            else:
                console.print("[yellow]Usage: /code <python|bash|sql> [json|cli|script|query][/yellow]\n")
            continue

        if lower == "/memory":
            facts = memory["user"].get("facts", [])
            turns_count = len(memory.get("history", []))
            lines = [
                f"- **User:** `{user_handle}` ({user_role})",
                f"- **Saved turns:** `{turns_count}` inside **the Arcane Vault**",
            ]
            if facts:
                lines.append("- **Sealed notes:**")
                lines.extend(f"  - {item}" for item in facts)
            else:
                lines.append("- **Sealed notes:** None yet (`/remember <note>`)")
            console.print(
                Align.left(
                    Panel(
                        Markdown("\n".join(lines)),
                        title="The Arcane Vault",
                        title_align="left",
                        border_style="grey37",
                        padding=(0, 2),
                        width=max(28, min(console.width - 6, 74)),
                    )
                )
            )
            console.print()
            continue

        if lower.startswith("/vibe"):
            arg = user_input[len("/vibe"):].strip().lower()
            if arg in {"spicy", "classic"}:
                VIBE_MODE = arg
            else:
                VIBE_MODE = "classic" if VIBE_MODE == "spicy" else "spicy"
            memory["vibe_mode"] = VIBE_MODE
            save_memory(MEMORY_PATH, memory)
            console.print(f"[bold cyan]Vibe switched to:[/bold cyan] [bold]{VIBE_MODE.upper()}[/bold] [dim](saved to memory.json)[/dim]\n")
            continue

        if lower == "/stats":
            stats_rows = get_knowledge_stats()
            table = Table(title="DEVCHAT Offline Knowledge Stats", border_style="cyan")
            table.add_column("Category", style="bold cyan")
            table.add_column("JSON Packs", justify="right", style="white")
            table.add_column("Entries", justify="right", style="bold green")
            total_files = 0
            total_entries = 0
            for cat_name, f_count, e_count in stats_rows:
                total_files += f_count
                total_entries += e_count
                table.add_row(cat_name, str(f_count), str(e_count))
            table.add_section()
            table.add_row("Total", str(total_files), str(total_entries), style="bold")
            console.print(Align.left(table))
            console.print()
            continue

        if lower.startswith("/search"):
            term = user_input[len("/search"):].strip()
            if not term:
                console.print("[yellow]Usage: /search <keyword or topic>[/yellow]\n")
                continue
            matches = search_all_knowledge(term)
            if not matches:
                console.print(f"[dim]No matches found for [bold]{term}[/bold] across data/.[/dim]\n")
                continue
            lines = [f"- **[{cat}] `{tag}`** — {preview}" for cat, tag, preview in matches]
            console.print(
                Align.left(
                    Panel(
                        Markdown("\n".join(lines)),
                        title=f"Search Results for '{term}' ({len(matches)})",
                        title_align="left",
                        border_style="cyan",
                        padding=(0, 2),
                        width=max(32, min(console.width - 6, 80)),
                    )
                )
            )
            console.print()
            continue

        if lower == "/help":
            help_body = (
                "- `/help` — Show available commands\n"
                "- `/name <name>` — Switch or update the active user name\n"
                "- `/code <lang> [topic]` — Generate an offline code snippet\n"
                "- `/remember <note>` — Seal a note inside **the Arcane Vault**\n"
                "- `/teach <topic> | <kw1, kw2> | <reply>` — Add offline knowledge\n"
                "- `/stats` — Show loaded JSON pack and entry counts\n"
                "- `/search <term>` — Search across all offline knowledge packs\n"
                "- `/memory` — Inspect records sealed in **the Arcane Vault**\n"
                "- `/clear` — Clear screen and reset current topic\n"
                "- `/exit` — Close the chat"
            )
            console.print(
                Align.left(
                    Panel(
                        Markdown(help_body),
                        title="Commands",
                        title_align="left",
                        border_style="grey37",
                        padding=(0, 2),
                        width=max(28, min(console.width - 6, 72)),
                    )
                )
            )
            console.print()
            continue

        stamp = now_stamp()
        render_user_message(user_input, stamp, memory)
        record_turn(memory, "user", user_input)
        animate_thinking()
        reply, last_topic = generate_reply(user_input, knowledge, memory, last_topic)
        record_turn(memory, "assistant", reply, last_topic)
        stream_assistant_message(reply, last_topic, now_stamp())


if __name__ == "__main__":
    main()
