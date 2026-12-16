#!/usr/bin/env python3
"""AI memory: automatic recall (Claude Code UserPromptSubmit hook).
https://github.com/sskghub/ai-memory (MIT)

When a message talks about the past ("last week", "we decided", "again", "like before"), search the
daily summaries (recall.py, in this folder) and attach the best 3 matching past turns: your message,
the reply that closed it, the date and the session id.
Any other message: no search, no output, no cost. Free: plain word search, no AI, no API key.

Never blocks or breaks a message: every failure exits 0 with no output.
Folder searched: $AI_MEMORY_SESSIONS, default ~/ai-memory/sessions.
Off switch: create ~/.claude/auto-recall-off
Test:  echo '{"prompt":"what did we decide about the music last month?"}' | python3 auto_recall.py
"""
import json, os, re, sys
from pathlib import Path

SESSIONS = Path(os.environ.get("AI_MEMORY_SESSIONS", Path.home() / "ai-memory" / "sessions"))
TOP, MAX_CHARS, REPLY_CHARS = 3, 350, 220

PAST = re.compile(r"\b(yesterday|last (week|month|time|night|year)|(few|couple of|two|2|three|3) (days|weeks|months) ago"
                  r"|earlier|before|previous(ly)?|we (decided|discussed|agreed|said|talked|did|made|built|changed|fixed)"
                  r"|did (we|i)|i (said|told|asked|complained|mentioned)|remember|again|same as|like last"
                  r"|what was|when did|why did|mundu|inthaku mundu|appudu|malli|gurtu)\b", re.I)
sys.path.insert(0, str(Path(__file__).resolve().parent))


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
    import recall                                      # the shared search: your message and the reply together
    recall.SESSIONS = SESSIONS
    keys = [k for k in recall.keywords(past_part) if not PAST.fullmatch(k)] or recall.keywords(prompt)
    if not keys or not SESSIONS.is_dir():
        return
    found, sessions = [], set()
    for h in recall.search(prompt, TOP * 3, keys=keys):
        if h["session"] in sessions:
            continue                                   # one turn per session, so 3 different chats
        sessions.add(h["session"])
        line = f"- {h['day']} {h['time']}, session {h['session'][:8]}: \"{recall.around(h['ask'], keys, MAX_CHARS)}\""
        if h["reply"].strip():
            line += f"\n  Reply then: \"{recall.around(h['reply'], keys, REPLY_CHARS)}\""
        found.append(line)
        if len(found) == TOP:
            break
    if found:
        print("<past_memory>\nPossibly related past turns, found automatically by word search in the AI memory "
              f"({SESSIONS}). Use them only if they fit this request; ignore them otherwise. "
              "Open the day file or the full conversation (session id) before relying on details. "
              f"Search for more: python3 {Path(__file__).resolve().with_name('recall.py')} \"question\".\n"
              + "\n".join(found) + "\n</past_memory>")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
