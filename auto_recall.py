#!/usr/bin/env python3
"""AI memory: automatic recall (Claude Code UserPromptSubmit hook).
https://github.com/sskghub/ai-memory (MIT)

When a message talks about the past ("last week", "we decided", "again", "like before"), search the
daily summaries and attach the best 3 matching past messages, each with its date and session id.
Any other message: no search, no output, no cost. Free: plain word search, no AI, no API key.

Never blocks or breaks a message: every failure exits 0 with no output.
Folder searched: $AI_MEMORY_SESSIONS, default ~/ai-memory/sessions.
Off switch: create ~/.claude/auto-recall-off
Test:  echo '{"prompt":"what did we decide about the music last month?"}' | python3 auto_recall.py
"""
import json, math, os, re, sys
from pathlib import Path

SESSIONS = Path(os.environ.get("AI_MEMORY_SESSIONS", Path.home() / "ai-memory" / "sessions"))
TOP, MAX_CHARS = 3, 350

PAST = re.compile(r"\b(yesterday|last (week|month|time|night|year)|(few|couple of|two|2|three|3) (days|weeks|months) ago"
                  r"|earlier|before|previous(ly)?|we (decided|discussed|agreed|said|talked|did|made|built|changed|fixed)"
                  r"|did (we|i)|i (said|told|asked|complained|mentioned)|remember|recall|again|same as|like last"
                  r"|what was|when did|why did|mundu|inthaku mundu|appudu|malli|gurtu)\b", re.I)
STOP = set("""about above after again against all also although always among another anything around because been
before being below between both cannot could does doing done down during each either else even every few from
further gonna have having here hers herself himself however into itself just know last like made make many more
most much must myself need never once only other ours ourselves over own please really same should since some
something still such than that their theirs them themselves then there these they thing things this those though
through today together tomorrow under until upon very want week weeks month months what when where which while
whom whose will with within without would year years your yours yourself yesterday earlier previous previously
decided discussed agreed said talked remember recall told asked mentioned complained exactly little bit okay
yeah guys going right think let know tell check okay video videos time times post posts reel reels keep way edit good looks fine""".split())
DECISION = re.compile(r"\b(make sure|never|always|from now|now on|don't|do not|stop|remember|rule|decided|decide"
                      r"|instead|should|must|only|complain\w*|too loud|wrong|mistake)\b", re.I)
MSG = re.compile(r"^\*\*(Sai|You) \((\d\d:\d\d)\):\*\*\s*(.*)")


def keywords(prompt):
    words = re.findall(r"[a-z][a-z0-9.+-]{3,}", prompt.lower())
    seen = []
    for w in words:
        w = w.strip(".-+")
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]                                 # "hashtags" also finds "hashtag"
        if len(w) >= 4 and w not in STOP and not PAST.fullmatch(w) and w not in seen:
            seen.append(w)
    return seen[:15]


def search(keys):
    lines_seen, df, cands = 0, {k: 0 for k in keys}, []
    for day_file in sorted(SESSIONS.glob("*/*/*.md")):
        day, session = day_file.name[:10], ""
        try:
            lines = day_file.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in lines:
            if line.startswith("- Session:"):
                session = line.split("`")[1] if "`" in line else line[10:].strip()
                continue
            m = MSG.match(line)
            if not m or "continued from a previous conversation" in line:
                continue
            lines_seen += 1
            low = m.group(3).lower()
            found = [k for k in keys if k in low]
            for k in found:
                df[k] += 1
            if len(found) >= min(2, len(keys)):
                cands.append((found, day, m.group(2), session, m.group(3)))
    if not cands:
        return []
    # Rare words count more than common ones ("clone" beats "telugu"); a match on common words only is dropped.
    idf = {k: math.log((lines_seen + 1) / (df[k] + 1)) for k in keys}
    floor = max(idf.values()) * 0.8
    # Decisions and corrections ("make sure", "never", "from now on") are what a later chat needs most.
    bonus = max(idf.values()) * 0.6
    scored = [(sum(idf[k] for k in f) + (bonus if DECISION.search(text) else 0), day, hhmm, ses, text)
              for f, day, hhmm, ses, text in cands]
    scored = [h for h in scored if h[0] - (bonus if DECISION.search(h[4]) else 0) >= floor]
    scored.sort(key=lambda h: (round(h[0], 1), h[1], h[2]), reverse=True)
    out, used = [], set()
    for score, day, hhmm, session, text in scored:
        if (day, session) in used:
            continue                                   # one line per session, so 3 different chats
        used.add((day, session))
        short = text if len(text) <= MAX_CHARS else text[:MAX_CHARS].rstrip() + " ..."
        out.append(f"- {day} {hhmm}, session {session[:8]}: \"{short}\"")
        if len(out) == TOP:
            break
    return out


def main():
    if (Path.home() / ".claude" / "auto-recall-off").exists():
        return
    prompt = (json.load(sys.stdin).get("prompt") or "")[:1500]
    if not prompt.strip() or prompt.lstrip().startswith("<") or not PAST.search(prompt):
        return                                         # not about the past: nothing to do
    # Key words come from the sentences that talk about the past, so a long message stays on topic.
    parts = re.split(r"(?<=[.?!\n])\s+", prompt)    # each past sentence plus the one before it ("add the
    past_part = " ".join(" ".join(parts[max(0, i - 1):i + 1])   # music. Keep it the way we decided.")
                         for i, x in enumerate(parts) if PAST.search(x))
    keys = keywords(past_part) or keywords(prompt)
    if not keys or not SESSIONS.is_dir():
        return
    found = search(keys)
    if found:
        print("<past_memory>\nPossibly related past messages, found automatically by word search in the AI memory "
              f"({SESSIONS}). Use them only if they fit this request; ignore them otherwise. "
              "Open the day file or the full conversation (session id) before relying on details.\n"
              + "\n".join(found) + "\n</past_memory>")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
