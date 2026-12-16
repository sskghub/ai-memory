# AI memory

Free, unlimited long-term memory for your AI coding agent. No subscription, no account, no API key. Everything stays on your computer.

- **Keeps every conversation.** Claude Code deletes conversations after 30 days by default. This keeps them.
- **A free summary, every hour.** A small script (no AI inside) writes one file per day from Claude Code and Codex: what you asked, the AI's reply, the files changed and the session ID.
- **Recall.** Ask "what did we decide about X last month?" and your AI answers with the date and the proof. Works in Claude Code, Codex, Gemini CLI and Cursor.
- **Automatic recall.** When your message talks about the past ("like last time"), Claude Code gets your 3 best matching past turns without you asking.
- **Memory at session start.** A new Claude Code session knows what your last sessions in that folder were.
- **A decisions list.** One file a month of the rules you set and the corrections you made, newest first.
- **A backup on your own drive.** On a Mac it starts the moment you plug the drive in.

## Set it up

Open Claude Code (or Codex, Cursor) and paste:

```
Set up my AI memory from https://github.com/sskghub/ai-memory. Read SETUP.md and follow it.
```

Your AI does not install anything right away. It first looks at your computer, then asks you a few questions one at a time (your tools, your backup drive, how long to keep chats, automatic memory), each with a recommended answer. It shows you the plan, and starts only after you say yes. It asks before every command. Tested on macOS; on Windows and Linux your AI follows the same steps for that system.

## What you need

- Claude Code, already used (the memory is built from its conversations). Codex is optional.
- Python 3.9 or newer (free; your AI checks it).
- An external drive: optional, but it keeps your memory safe and moves with you to a new computer.

## Good to know

- Your memory files stay on your computer. When your AI uses them, it reads only the part it needs, like any other file you give it.
- The search is by words, over your message and the AI's reply together. If it misses, ask again with different words. On our own test of 18 real past decisions it found 12 in the top 3; the first version found 7.
- The summary is written every hour: a chat is in the memory within the hour.
- Chats on the Claude website and ChatGPT are not on your computer. Export them yourself.
- Gemini CLI and Cursor can search the memory, but their own chats are not in the summary.
- Write `<private>` and `</private>` around text in a message, and that text is never saved in the summary.
- Keep `~/ai-memory` out of iCloud, Google Drive and OneDrive. The script hides common keys and passwords, not everything. Never share the folder.

## Files

| File | What it does |
|---|---|
| `SETUP.md` | Step-by-step instructions your AI follows |
| `memory_digest.py` | The hourly summary and backup (Python, standard library only) |
| `recall.py` | The search, the decisions list and session-start memory |
| `auto_recall.py` | The automatic recall hook for Claude Code |

## Already set up?

Paste this in your AI tool: `Update my AI memory from https://github.com/sskghub/ai-memory. Read "Updating an older setup" in SETUP.md and follow it.`

MIT licence. Made by SSKTECHY.
