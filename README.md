# AI memory

Free, unlimited long-term memory for your AI coding agent. No subscription, no account, no API key. Everything stays on your computer.

- **Keeps every conversation.** Claude Code deletes conversations after 30 days by default. This keeps them.
- **A free daily summary.** Every night a small script (no AI inside) writes one file per day: what you asked, the AI's reply, the files changed and the session ID.
- **Recall.** Ask "what did we decide about X last month?" and your AI answers with the date and the proof. Works in Claude Code, Codex, Gemini CLI and Cursor.
- **Automatic recall.** When your message talks about the past ("like last time"), Claude Code gets your 3 best matching past messages without you asking.
- **A backup on your own drive.** On a Mac it starts the moment you plug the drive in.

## Set it up

Open Claude Code (or Codex, Cursor) and paste:

```
Set up my AI memory from https://github.com/sskghub/ai-memory. Read SETUP.md and follow it.
```

Your AI does not install anything right away. It first looks at your computer, then asks you a few questions one at a time (your tools, your backup drive, how long to keep chats, the time, automatic recall), each with a recommended answer. It shows you the plan, and starts only after you say yes. It asks before every command. Tested on macOS; on Windows and Linux your AI follows the same steps for that system.

## What you need

- Claude Code, already used (the memory is built from its conversations). Codex is optional.
- Python 3.9 or newer (free; your AI checks it).
- An external drive: optional, but it keeps your memory safe and moves with you to a new computer.

## Good to know

- Your memory files stay on your computer. When your AI uses them, it reads only the part it needs, like any other file you give it.
- The search is by words. If it misses, ask again with different words.
- The summary is written at night: today's work shows up tomorrow (or run `python3 ~/ai-memory/memory_digest.py`).
- Chats on the Claude website and ChatGPT are not on your computer. Export them yourself.
- Codex chats are backed up to the drive but are not in the daily summary yet.
- Keep `~/ai-memory` out of iCloud, Google Drive and OneDrive. The script hides common keys and passwords, not everything. Never share the folder.

## Files

| File | What it does |
|---|---|
| `SETUP.md` | Step-by-step instructions your AI follows |
| `memory_digest.py` | The nightly summary and backup (Python, standard library only) |
| `auto_recall.py` | The automatic recall hook for Claude Code |

MIT licence. Made by SSKTECHY.
