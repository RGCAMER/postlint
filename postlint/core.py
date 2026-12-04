"""Rules engine. Each finding is (severity, code, message)."""
from __future__ import annotations

import json
import re
from importlib import resources

URL_RE = re.compile(r"(https?://\S+|www\.\S+|\b[\w-]+\.(?:com|net|org|io|co|app|me|ly)\b/?\S*)", re.I)
TAG_RE = re.compile(r"(?<!\w)#[^\W_][\w]*", re.UNICODE)
PHONE_RE = re.compile(r"(?<!\d)(\+?\d[\d\s\-]{8,}\d)(?!\d)")
CAPS_WORD = re.compile(r"\b[A-Z]{4,}\b")


def load_rules(path: str | None = None) -> dict:
    if path:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = json.loads(resources.files("postlint").joinpath("data/rules.json").read_text("utf-8"))
    return {k: v for k, v in data.items() if not k.startswith("_")}


def lint(text: str, platform: str, rules: dict) -> list[tuple[str, str, str]]:
    if platform not in rules:
        raise KeyError(f"unknown platform {platform!r}; choose from {', '.join(sorted(rules))}")
    r = rules[platform]
    out: list[tuple[str, str, str]] = []
    n = len(text)
    if n == 0 or not text.strip():
        return [("error", "empty", "post is empty")]
    if n > r["max_caption"]:
        out.append(("error", "too-long", f"{n} characters, limit is {r['max_caption']}"))

    tags = TAG_RE.findall(text)
    if len(tags) > r["max_hashtags"]:
        out.append(("error", "too-many-hashtags", f"{len(tags)} hashtags, limit is {r['max_hashtags']}"))
    elif len(tags) > r["warn_hashtags_over"]:
        out.append(("warn", "many-hashtags", f"{len(tags)} hashtags; more than {r['warn_hashtags_over']} looks spammy"))
    dupes = {t.lower() for t in tags if [x.lower() for x in tags].count(t.lower()) > 1}
    if dupes:
        out.append(("warn", "duplicate-hashtag", "repeated: " + ", ".join(sorted(dupes))))

    if not r["allow_links"] and URL_RE.search(text):
        out.append(("warn", "link-in-caption", "links in captions can be flagged as spam; put it in the bio"))
    if not r["allow_links"] and PHONE_RE.search(text):
        out.append(("warn", "phone-in-caption", "phone number in caption; keep contact details in bio or a pinned comment"))

    first = text.strip().split("\n")[0][: r["hook_chars"]]
    if first.lstrip().startswith("#"):
        out.append(("warn", "weak-hook", "post starts with a hashtag; lead with the hook"))
    if len(CAPS_WORD.findall(text)) >= 3:
        out.append(("warn", "shouting", "three or more ALL-CAPS words"))
    if re.search(r"([!?])\1{2,}", text):
        out.append(("warn", "punctuation-spam", "repeated !!! or ???"))
    if re.search(r"(.)\1{5,}", text):
        out.append(("warn", "repeated-chars", "long run of the same character"))
    if re.search(r"(?<![a-z0-9])(follow\s*for\s*follow|f4f|l4l|like\s*for\s*like|sub4sub|guaranteed\s*followers)(?![a-z0-9])", text, re.I):
        out.append(("error", "engagement-bait", "engagement-trading phrases are against most platform rules"))
    if platform in ("tiktok", "instagram") and len(first) >= r["hook_chars"] and "\n" not in text[: r["hook_chars"]] and "?" not in first and "!" not in first:
        out.append(("info", "long-opener", f"first {r['hook_chars']} characters are what viewers see before 'more'; make them count"))
    return out


def summarize(findings) -> str:
    if any(s == "error" for s, _, _ in findings):
        return "fail"
    if any(s == "warn" for s, _, _ in findings):
        return "warn"
    return "pass"
