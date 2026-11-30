#!/usr/bin/env python3
"""Check a folder of collected AI answers before scoring.

Usage: python3 check_collection.py aeo [--answers aeo/answers] [--csv aeo/answers-log.csv]
Reads aeo/prompts.md and aeo/answers/<engine>/<id>.md plus the optional <id>.meta.json
records written during browser collection (see references/browser-collection.md).
Reports, per engine: prompts with no answer, blocked/errored collections, answers that look
like error or login text, answers with no URLs on engines that normally cite, and answers
without metadata. Exits 1 if anything needs fixing; missing metadata is only a note. Only Python's standard library.
"""
import argparse
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python3 -I too
from score_answers import URL_RE, load_prompts  # noqa: E402

STATUSES = {"ok", "none", "blocked", "error"}
# Engines whose consumer apps normally show sources; an answer with no URL there is suspicious.
CITING = {"chatgpt", "perplexity", "aimode", "aioverview", "copilot"}
SUSPECT = re.compile(
    r"something went wrong|an error occurred|network error|too many requests|rate limit|"
    r"unusual traffic|verify (?:you are|you're) (?:a )?human|captcha|log ?in to continue|"
    r"sign ?in to continue|please (?:log|sign) ?in|i'll need your permission|session expired",
    re.I)
MIN_CHARS = 80
ID_RE = re.compile(r"[pb]\d+")


def scan(answers_dir):
    """{engine: {id: {"text": str|None, "meta": dict|None}}}"""
    out = {}
    for engine in sorted(os.listdir(answers_dir)):
        edir = os.path.join(answers_dir, engine)
        if not os.path.isdir(edir):
            continue
        items = out.setdefault(engine, {})
        for fname in sorted(os.listdir(edir)):
            path = os.path.join(edir, fname)
            if fname.endswith(".meta.json"):
                pid = fname[: -len(".meta.json")]
                if ID_RE.fullmatch(pid):
                    try:
                        meta = json.load(open(path, encoding="utf-8"))
                    except (ValueError, OSError) as e:
                        meta = {"status": "unreadable", "notes": str(e)}
                    items.setdefault(pid, {"text": None, "meta": None})["meta"] = meta
            elif fname.endswith((".md", ".txt")):
                pid = os.path.splitext(fname)[0]
                if ID_RE.fullmatch(pid):
                    text = open(path, encoding="utf-8", errors="replace").read()
                    items.setdefault(pid, {"text": None, "meta": None})["text"] = text
    return out


def check(prompts, found):
    """Return (problems, notes, rows): problems need fixing, notes are informational, rows feed the log."""
    problems, notes, rows = [], [], []
    for engine, items in found.items():
        missing = [p for p in prompts if p not in items]
        if missing:
            problems.append(f"{engine}: no answer or record for {', '.join(missing)}")
        for pid, it in sorted(items.items()):
            text, meta = it["text"], it["meta"] or {}
            status = meta.get("status", "ok" if text is not None else "missing")
            where = f"{engine}/{pid}"
            if prompts and pid not in prompts:
                problems.append(f"{where}: id not in prompts.md")
            if meta and status not in STATUSES:
                problems.append(f"{where}: unknown status {status!r}")
            if status in ("blocked", "error"):
                problems.append(f"{where}: {status}" + (f" ({meta['notes']})" if meta.get("notes") else "") + ", recollect it")
            if status == "ok" and text is None:
                problems.append(f"{where}: metadata says ok but there is no answer file")
            if text is not None:
                if status in ("none", "blocked", "error"):
                    problems.append(f"{where}: status is {status} but an answer file exists; it will be scored")
                if not meta:
                    notes.append(f"{where}: no {pid}.meta.json (fine for hand-pasted answers; record date and session in the report)")
                stripped = text.strip()
                if len(stripped) < MIN_CHARS:
                    problems.append(f"{where}: only {len(stripped)} characters; check it's the full answer")
                m = SUSPECT.search(text)
                if m and len(stripped) < 600:
                    problems.append(f"{where}: looks like error or login text ({m.group(0)!r})")
                if engine.split("-")[0] in CITING and not URL_RE.search(text) and not meta.get("cited_urls"):
                    problems.append(f"{where}: no cited URLs; {engine} normally cites, check the sources were captured")
                if meta.get("prompt") and pid in prompts and meta["prompt"].strip() != prompts[pid]["prompt"].strip():
                    problems.append(f"{where}: prompt text differs from prompts.md")
            urls = meta.get("cited_urls") or (URL_RE.findall(text) if text else [])
            rows.append({
                "answer_id": f"{engine}-{pid}", "prompt_id": pid,
                "cohort": prompts.get(pid, {}).get("words") or prompts.get(pid, {}).get("type", ""),
                "engine": engine, "surface": meta.get("surface", ""),
                "logged_in": {True: "yes", False: "no"}.get(meta.get("logged_in"), ""),
                "country": meta.get("country", ""), "language": meta.get("language", ""),
                "collected_at": meta.get("collected_at", ""), "status": status,
                "cited_urls": "; ".join(urls),
                "file": f"{engine}/{pid}.md" if text is not None else "",
            })
    return problems, notes, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", help="the aeo/ folder")
    ap.add_argument("--answers", help="answers folder (default <folder>/answers)")
    ap.add_argument("--csv", help="also write a collection log in the answers-log.csv template format")
    args = ap.parse_args()
    answers_dir = args.answers or os.path.join(args.folder, "answers")
    if not os.path.isdir(answers_dir):
        sys.exit(f"No answers folder at {answers_dir}")
    prompts = load_prompts(os.path.join(args.folder, "prompts.md"))
    found = scan(answers_dir)
    problems, notes, rows = check(prompts, found)
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["answer_id"])
            w.writeheader()
            w.writerows(rows)
    ok = sum(1 for r in rows if r["status"] == "ok")
    print(f"{len(found)} engines, {len(prompts)} prompts, {ok} answers ok, {len(rows) - ok} other records")
    for p in problems:
        print("-", p)
    if notes:
        print(f"{len(notes)} note(s):")
        for n in notes:
            print("  ·", n)
    if not problems:
        print("Nothing to fix. Score it.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
