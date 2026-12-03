import re

TEMPLATES = {
    ("python", "json"): (
        "Read and write JSON safely in Python",
        "```python\nimport json\nfrom pathlib import Path\n\ndef load_json(path: Path, default):\n    if not path.exists():\n        return default\n    return json.loads(path.read_text(encoding=\"utf-8\"))\n\ndef save_json(path: Path, data) -> None:\n    path.write_text(json.dumps(data, indent=2) + \"\\n\", encoding=\"utf-8\")\n```",
    ),
    ("python", "cli"): (
        "CLI argument parser with argparse",
        "```python\nimport argparse\n\ndef main() -> None:\n    parser = argparse.ArgumentParser(description=\"CLI tool\")\n    parser.add_argument(\"target\")\n    args = parser.parse_args()\n    print(args.target)\n\nif __name__ == \"__main__\":\n    main()\n```",
    ),
    ("bash", "script"): (
        "Starter Bash script with strict mode",
        "```bash\n#!/usr/bin/env bash\nset -euo pipefail\n\necho \"Running script...\"\n```",
    ),
    ("sql", "query"): (
        "Create and query a table in SQL",
        "```sql\nCREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL);\nSELECT id, name FROM items ORDER BY id DESC;\n```",
    ),
}

LANG_MAP = {"py": "python", "python": "python", "sh": "bash", "bash": "bash", "sql": "sql"}


def generate_code_snippet(prompt: str, forced_lang=None, forced_topic=None):
    lower = prompt.lower()
    tokens = set(re.findall(r"[a-z0-9_+-]+", lower))
    intent = {"code", "snippet", "script", "write", "generate", "function", "query"}

    lang = LANG_MAP.get((forced_lang or "").lower())
    if not lang:
        for k, v in LANG_MAP.items():
            if k in tokens:
                lang = v
                break

    if not forced_lang and not (tokens & intent):
        return None

    lang = lang or "python"
    topic = (forced_topic or "").lower()
    if not topic:
        for _, t in TEMPLATES:
            if t in tokens:
                topic = t
                break

    if (lang, topic) in TEMPLATES:
        title, block = TEMPLATES[(lang, topic)]
        return f"**{title}**\n\n{block}", f"code:{lang}"

    for (t_lang, _), (title, block) in TEMPLATES.items():
        if t_lang == lang:
            return f"**{title}**\n\n{block}", f"code:{lang}"

    return None
