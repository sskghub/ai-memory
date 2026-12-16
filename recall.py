#!/usr/bin/env python3
"""AI memory: search, session-start memory and the decisions list.
https://github.com/sskghub/ai-memory (MIT)

Free and local: plain Python, no AI, no API key, no packages. Reads the daily summaries in
$AI_MEMORY_SESSIONS (default ~/ai-memory/sessions).

  recall.py "what did we decide about the music"     # best 5 past turns (your message + the reply)
  recall.py "thumbnail model" -k 8 --month 2026-11   # only one month
  recall.py --decisions                              # rewrite sessions/decisions/YYYY-MM.md
  recall.py --session-start                          # Claude Code SessionStart hook (reads the hook JSON)

A turn is one message of yours plus the reply that closed it: the reply often says the decision in
clean words, so both are searched together. Ranking is BM25 on the words of the question; rare
words count more, and a turn where you set a rule ("never", "from now on") gets a small bonus.
"""
import argparse, json, math, os, re, sys
from pathlib import Path

SESSIONS = Path(os.environ.get("AI_MEMORY_SESSIONS", Path.home() / "ai-memory" / "sessions"))
ASK = re.compile(r"^\*\*(?:Sai|You) \((\d\d:\d\d)\):\*\*\s*(.*)")
REPLY = re.compile(r"^\*\*(?:AI|Claude|Codex|Antigravity|Gemini):\*\*\s*(.*)")
META = re.compile(r"^- (Tool|Folder|Session|Full transcript):\s*(.*)")
TAIL = re.compile(r"^(Files (written|changed)|Commits): ")
STOP = set("""about above after again against all also although always among another anything around because been
before being below between both cannot could does doing done down during each either else even every few from
further gonna have having here hers herself himself however into itself just know last like made make many more
most much must myself need never once only other ours ourselves over own please really same should since some
something still such than that their theirs them themselves then there these they thing things this those though
through today together tomorrow under until upon very want week weeks month months what when where which while
whom whose will with within without would year years your yours yourself yesterday earlier previous previously
decided discussed agreed said talked remember recall told asked mentioned complained exactly little bit okay
yeah guys going right think let tell check time times keep way good looks fine happen happened""".split())
# A message that sets a rule or corrects the AI: what a later chat needs most.
DECISION = re.compile(r"\b(from now on|now onwards?|going forward|hard rule|make sure (you|we|it|that|to)|never (do|use|say|add|"
                      r"send|post|open|make|put|show|ask|give|write|mention)|always (use|do|keep|make|check|add|ask|show)|"
                      r"don'?t ever|do not ever|no more|stop (doing|using|adding|asking|sending)|remember this|keep this as a rule|"
                      r"we are not going to|we will follow|i (already )?told you|too loud|that'?s wrong|this is wrong)\b", re.I)


def keywords(text):
    seen = []
    for w in re.findall(r"[a-z][a-z0-9.+-]{2,}|[a-z]\d+|\d+[a-z]+", text.lower()):
        w = w.strip(".-+")
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]                                  # "thumbnails" also finds "thumbnail"
        if w not in STOP and w not in seen:
            seen.append(w)
    return seen[:16]


def parse(f):
    """The turns of one day file: day, time, session id, folder, title, tool, ask, reply."""
    day = f.name[:10]
    try:
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return
    head = {"title": "", "Session": "", "Folder": "", "Tool": ""}
    cur, part = None, None
    for n, line in enumerate(lines):
        # A session heading is followed by its "- Tool:" / "- Folder:" lines; a "## " inside a message is not.
        if line.startswith("## ") and any(l.startswith(("- Tool:", "- Folder:")) for l in lines[n + 1:n + 3]):
            if cur:
                yield cur
            cur, part = None, None
            head = {"title": line[3:].strip(), "Session": "", "Folder": "", "Tool": ""}
            continue
        m = META.match(line)
        if m and cur is None:
            head[m.group(1)] = m.group(2).strip().strip("`")
            continue
        a = ASK.match(line)
        if a:
            if cur:
                yield cur
            cur = {"day": day, "time": a.group(1), "session": head["Session"], "folder": head["Folder"],
                   "title": head["title"], "tool": head["Tool"] or "Claude", "ask": a.group(2), "reply": ""}
            part = "ask"
            continue
        r = REPLY.match(line)
        if r:
            if cur:
                cur["reply"], part = r.group(1), "reply"
            continue
        if cur and part and not TAIL.match(line):
            cur[part] += "\n" + line
    if cur:
        yield cur


def turns(month=None):
    """Every turn in the day files, oldest first."""
    for f in sorted(SESSIONS.glob("*/*/*.md")):
        if not month or f.name.startswith(month):
            yield from parse(f)


def search(query, k=5, month=None, keys=None):
    keys = keys or keywords(query)
    if not keys or not SESSIONS.is_dir():
        return []
    n, total, df, cands = 0, 0, {w: 0 for w in keys}, []
    for t in turns(month):
        if "continued from a previous conversation" in t["ask"][:200]:
            continue
        low = (t["title"] + "\n" + t["ask"] + "\n" + t["reply"]).lower()
        n += 1
        total += len(low)
        tf = {w: low.count(w) for w in keys if w in low}
        for w in tf:
            df[w] += 1
        if tf:
            cands.append((tf, len(low), t))
    if not cands:
        return []
    avg = total / n
    idf = {w: math.log(1 + (n - df[w] + 0.5) / (df[w] + 0.5)) for w in keys}
    top = max(idf.values())
    scored = []
    for tf, length, t in cands:
        if max(idf[w] for w in tf) < top * 0.5 and len(tf) < 2:
            continue                                    # one common word only: not a match
        s = sum(idf[w] * c * 2.4 / (c + 1.4 * (0.25 + 0.75 * length / avg)) for w, c in tf.items())
        s *= 1 + 0.25 * (len(tf) - 1) / len(keys)       # more of the question's words in one turn
        if DECISION.search(t["ask"]):
            s *= 1.15
        scored.append((s, t["day"], t["time"], t))
    scored.sort(key=lambda x: (round(x[0], 2), x[1], x[2]), reverse=True)   # on a tie the newer turn wins
    out, seen = [], set()
    for s, _, _, t in scored:
        key = (t["day"], t["time"], t["ask"][:80])       # a forked session repeats the same turn
        if key not in seen:
            seen.add(key)
            out.append(dict(t, score=round(s, 2)))
            if len(out) == k:
                break
    return out


def short(text, limit):
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[:limit].rstrip() + " ..."


def around(text, keys, limit):
    """The part of a long text where the question's words are, not just its first lines."""
    flat = re.sub(r"\s+", " ", text).strip()
    if len(flat) <= limit:
        return flat
    low = flat.lower()
    hits = sorted(i for w in keys for i in [low.find(w)] if i >= 0)
    start = max(0, (hits[len(hits) // 2] if hits else 0) - limit // 3)
    start = min(start, len(flat) - limit)
    return ("... " if start else "") + flat[start:start + limit].strip() + (" ..." if start + limit < len(flat) else "")


def decisions():
    """One file per month of the messages where you set a rule or corrected the AI, newest first.
    A later decision on the same subject stands above the older one; nothing is removed."""
    by_month = {}
    for t in turns():
        m = DECISION.search(t["ask"])
        if not m or "continued from a previous conversation" in t["ask"][:200]:
            continue
        flat = re.sub(r"\s+", " ", t["ask"]).strip()
        i = flat.lower().find(m.group(0).lower())
        a = max(flat.rfind(". ", 0, max(0, i - 120)) + 2, 0) if i > 160 else 0
        text = flat[a:a + 420].strip() + (" ..." if a + 420 < len(flat) else "")
        by_month.setdefault(t["day"][:7], []).append(
            f"- **{t['day']} {t['time']}** ({short(t['title'], 60)}; session `{t['session'][:8]}`): {text}")
    out = SESSIONS / "decisions"
    written = []
    for month, rows in by_month.items():
        body = (f"# Decisions and corrections {month}\n\nMade by recall.py from the daily summaries: the messages "
                "where a rule was set or the AI was corrected. Newest first; when two disagree, the newer one "
                "stands. Open the day file or the session for the full text.\n\n" + "\n".join(reversed(rows)) + "\n")
        p = out / f"{month}.md"
        if not p.exists() or p.read_text(encoding="utf-8") != body:
            out.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")
            written.append(p)
    return written


def session_start():
    """SessionStart hook: the last sessions in this folder, so a new chat (or one just compacted) knows
    what came before. Prints nothing when there is no history. Never fails a session."""
    try:
        cwd = (json.load(sys.stdin).get("cwd") or "").rstrip("/")
    except ValueError:
        cwd = ""
    if not cwd or (Path.home() / ".claude" / "auto-recall-off").exists():
        return
    seen, rows = set(), []
    for f in sorted(SESSIONS.glob("*/*/*.md"), reverse=True)[:40]:      # newest day files first
        day_rows = []
        for t in parse(f):
            if t["folder"].rstrip("/") != cwd or t["session"] in seen or t["ask"].lstrip().startswith(("[Request", "This session is being continued")):
                continue
            seen.add(t["session"])
            day_rows.append(f"- {t['day']} {t['time']} [{t['tool']}] {short(t['title'], 70)} "
                            f"(session {t['session'][:8]}): \"{short(t['ask'], 140)}\"")
        rows += reversed(day_rows)
        if len(rows) >= 6:
            break
    if rows:
        print("<past_sessions>\nThe most recent AI sessions in this folder, from the AI memory "
              f"({SESSIONS}). For anything discussed before, search it: python3 {Path(__file__).resolve()} \"question\". "
              "Open the day file for the full text.\n" + "\n".join(rows[:6]) + "\n</past_sessions>")


def main():
    ap = argparse.ArgumentParser(description="Search the AI memory.")
    ap.add_argument("query", nargs="?")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--month", help="YYYY-MM, or YYYY for a year")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--decisions", action="store_true")
    ap.add_argument("--session-start", action="store_true")
    a = ap.parse_args()
    if a.session_start:
        try:
            session_start()
        except Exception:
            pass
        return
    if a.decisions:
        print(f"{len(decisions())} decisions file(s) written to {SESSIONS / 'decisions'}")
        return
    if not a.query:
        ap.error("give a question")
    hits = search(a.query, a.k, a.month)
    if a.json:
        print(json.dumps(hits, indent=2))
        return
    keys = keywords(a.query)
    for h in hits:
        print(f"{h['day']} {h['time']}  [{h['tool']}] {short(h['title'], 70)}\n  session {h['session']}  folder {h['folder']}\n"
              f"  You: {around(h['ask'], keys, 500)}\n  AI:  {around(h['reply'], keys, 400)}\n")
    if not hits:
        print("No match. Try other words, or another spelling.")


if __name__ == "__main__":
    main()
