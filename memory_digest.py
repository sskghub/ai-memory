#!/usr/bin/env python3
"""AI memory: a summary of your Claude Code and Codex conversations, plus a copy to a backup drive.
https://github.com/sskghub/ai-memory (MIT)

Free, no AI, no API key. Reads ~/.claude/projects/*/*.jsonl and ~/.codex/sessions, and writes one
Markdown file per day:
  ~/ai-memory/sessions/YYYY/MM/YYYY-MM-DD.md
Each conversation gets its folder, session id, time, what you asked and the reply that closed
each turn, and the files it changed. Passwords and keys are hidden, and anything you put between
<private> and </private> is never saved. The session id leads to the full conversation file.
It also keeps sessions/decisions/YYYY-MM.md, the list of rules you set (needs recall.py beside it).

  python3 memory_digest.py              # every day since the last run (the hourly job)
  python3 memory_digest.py --all        # every day still on disk (first run)
  python3 memory_digest.py --date 2026-12-01
"""
import argparse, json, os, re, shutil, subprocess, sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
PROJECTS = Path(os.environ.get("AI_MEMORY_PROJECTS", HOME / ".claude" / "projects"))
OUT = Path(os.environ.get("AI_MEMORY_DIR", HOME / "ai-memory"))
DRIVE = os.environ.get("AI_MEMORY_DRIVE", "")         # the backup drive itself: /Volumes/MyDrive, E:\ or /media/me/MyDrive
STAMP = OUT / ".last_run"
CODEX = HOME / ".codex" / "sessions"
ASK_MAX, REPLY_MAX = 4000, 2500
PRIVATE = re.compile(r"<private>.*?(</private>|\Z)", re.S | re.I)

SECRET = re.compile(
    r"(sk-[A-Za-z0-9_\-]{20,}|ghp_[A-Za-z0-9]{20,}|xox[abp]-[A-Za-z0-9\-]{10,}|AKIA[0-9A-Z]{16}"
    r"|AIza[0-9A-Za-z_\-]{30,}|eyJ[A-Za-z0-9_\-]{16,}(\.[A-Za-z0-9_\-]{10,}){0,2}"
    r"|(?i:(api[_-]?key|token|secret|password|authorization)[\"']?\s*[:=]\s*[\"']?)[^\s'\"]{8,}"
    r"|(?i:bearer\s+)[A-Za-z0-9._\-]{16,})")


def clean(text, limit):
    text = SECRET.sub("[hidden]", PRIVATE.sub("[private]", text or "")).strip()
    return text if len(text) <= limit else text[:limit].rstrip() + " ..."


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text")


def local_day(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d")


def read_session(path):
    turns, files, sid, cwd, times = [], set(), path.stem, "", []
    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") not in ("user", "assistant") or d.get("isSidechain") or not d.get("timestamp"):
            continue
        cwd = cwd or d.get("cwd", "")
        times.append(d["timestamp"])
        content = (d.get("message") or {}).get("content")
        if d["type"] == "user":
            txt = text_of(content)
            if d.get("isMeta") or not txt.strip() or txt.lstrip().startswith("<"):
                continue                                  # tool results and system notes, not you
            turns.append({"ask": txt, "time": d["timestamp"], "reply": ""})
        else:
            for b in content if isinstance(content, list) else []:
                if b.get("type") == "text" and turns and b.get("text", "").strip():
                    turns[-1]["reply"] = b["text"]       # keep the last reply of the turn
                elif b.get("type") == "tool_use" and b.get("name") in ("Write", "Edit", "NotebookEdit"):
                    p = (b.get("input") or {}).get("file_path")
                    if p:
                        files.add(p)
    return {"id": sid, "cwd": cwd, "times": times, "turns": turns, "files": sorted(files), "tool": "Claude"}


def codex_lines(path):
    raw = path.read_bytes()
    if path.suffix == ".zst":                               # newer Codex versions compress old sessions
        try:
            import compression.zstd as zstd                 # Python 3.14+
            raw = zstd.decompress(raw)
        except ImportError:
            raw = subprocess.run(["zstd", "-dc", str(path)], capture_output=True, check=True).stdout
    return raw.decode("utf-8", "replace").splitlines()


def read_codex(path):
    """One Codex session (CLI, desktop or IDE). Returns None for subagent threads and unreadable files."""
    try:
        lines = codex_lines(path)
    except (OSError, subprocess.CalledProcessError, FileNotFoundError):
        return None
    meta, turns, files, times = {}, [], set(), []
    for line in lines:
        try:
            d = json.loads(line)
        except ValueError:
            continue
        p = d.get("payload") or {}
        if d.get("type") == "session_meta":
            meta = p
            continue
        if d.get("type") != "event_msg" or p.get("type") != "item_completed" or not d.get("timestamp"):
            continue
        item = p.get("item") or {}
        txt = "\n".join(b.get("text", "") for b in item.get("content") or [] if isinstance(b, dict))
        if item.get("type") == "UserMessage":
            txt = txt.split("## My request for Codex:", 1)[-1]     # drop the editor-context preamble
            if txt.strip():
                times.append(d["timestamp"])
                turns.append({"ask": txt, "time": d["timestamp"], "reply": ""})
        elif item.get("type") == "AgentMessage" and turns and txt.strip():
            turns[-1]["reply"] = txt
        elif item.get("type") == "FileChange":
            files.update(item.get("changes") or {})
    if not isinstance(meta.get("source"), str) or not turns:
        return None
    return {"id": meta.get("id") or path.stem, "cwd": meta.get("cwd") or "?", "times": times, "turns": turns,
            "files": sorted(files), "tool": "Codex"}


def write_days(days):
    by_day = defaultdict(list)
    for f in PROJECTS.glob("*/*.jsonl"):
        if datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d") < min(days):
            continue                                      # not touched since before the first day
        s = read_session(f)
        for day in {local_day(t["time"]) for t in s["turns"]} & set(days):
            by_day[day].append(s)
    for f in CODEX.glob("**/*.jsonl*") if CODEX.is_dir() else []:
        if datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d") < min(days):
            continue
        s = read_codex(f)
        for day in ({local_day(t["time"]) for t in s["turns"]} & set(days)) if s else ():
            by_day[day].append(s)
    written = []
    for day in sorted(by_day):
        lines = [f"# AI conversations {day}", "",
                 f"Made by memory_digest.py. Full conversation: `{PROJECTS}/<folder>/<session id>.jsonl` "
                 f"(Codex: `{CODEX}`).", ""]
        for s in sorted(by_day[day], key=lambda s: s["times"][0]):
            turns = [t for t in s["turns"] if local_day(t["time"]) == day]
            first = clean(turns[0]["ask"].splitlines()[0], 80)
            lines += [f"## {first}", f"- Tool: {s['tool']}", f"- Folder: `{s['cwd']}`", f"- Session: `{s['id']}`", ""]
            for t in turns:
                hhmm = datetime.fromisoformat(t["time"].replace("Z", "+00:00")).astimezone().strftime("%H:%M")
                lines.append(f"**You ({hhmm}):** {clean(t['ask'], ASK_MAX)}")
                if t["reply"]:
                    lines.append(f"**AI:** {clean(t['reply'], REPLY_MAX)}")
                lines.append("")
            if s["files"]:
                lines += ["Files changed: " + ", ".join(f"`{p}`" for p in s["files"]), ""]
        out = OUT / "sessions" / day[:4] / day[5:7] / f"{day}.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        text = "\n".join(lines)
        if out.exists() and text.count("\n**You (") < out.read_text(encoding="utf-8", errors="replace").count("\n**You ("):
            continue                                      # some chats of that day are gone: the old file knows more
        out.write_text(text, encoding="utf-8")
        written.append(out)
    return written


def backup():
    """Copy new or changed conversation files to the backup drive, if it is plugged in."""
    if not DRIVE:
        return "no backup drive set"
    if not Path(DRIVE).is_dir() or Path(DRIVE).resolve() in (Path("/Volumes"), Path("/media"), Path("/")):
        return f"backup drive not plugged in ({DRIVE}), skipped"   # never write onto the computer's own disk
    root = Path(DRIVE) / "AI Memory"
    n = 0
    sources = [(PROJECTS, "claude-transcripts", "*/*.jsonl"), (CODEX, "codex-sessions", "**/*.jsonl*"),
               (OUT / "sessions", "summaries", "**/*.md")]        # the daily summaries too, for a new computer
    for src, name, pattern in sources:
        if not src.is_dir():
            continue
        for f in src.glob(pattern):
            dest = root / name / f.relative_to(src)
            if dest.exists() and dest.stat().st_size == f.stat().st_size:
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            n += 1
    return f"backup: {n} files copied to {root}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--date")
    a = ap.parse_args()
    today = datetime.now().date()
    if a.date:
        days = [a.date]
    elif a.all or not STAMP.exists():
        oldest = min((datetime.fromtimestamp(f.stat().st_mtime).date() for f in PROJECTS.glob("*/*.jsonl")),
                     default=today)
        days = [str(oldest - timedelta(days=30) + timedelta(days=i)) for i in range((today - oldest).days + 31)]
    else:
        last = datetime.fromisoformat(STAMP.read_text().strip()).date()
        days = [str(last + timedelta(days=i)) for i in range((today - last).days + 1)]  # catch up missed days
    written = write_days(days)
    OUT.mkdir(parents=True, exist_ok=True)
    STAMP.write_text(str(today))
    print(f"{len(written)} day file(s) written to {OUT / 'sessions'}")
    try:                                                  # the decisions list is an extra: never fail the run for it
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import recall
        recall.SESSIONS = OUT / "sessions"
        print(f"{len(recall.decisions())} decisions file(s) updated")
    except ImportError:
        pass
    except Exception as e:
        print(f"decisions list skipped: {type(e).__name__}: {e}", file=sys.stderr)
    print(backup())


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"AI MEMORY -- failed: {type(e).__name__}: {e}", file=sys.stderr)
        raise
