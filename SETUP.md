# AI memory: setup instructions for the AI assistant

You are an AI coding assistant (Claude Code, Codex, Cursor, Gemini CLI or similar). The person asked you to set up AI memory from this repository. Follow these steps in order. Do not skip ahead.

## What you are setting up

1. **Keep every conversation.** Claude Code deletes conversations after 30 days by default. Change that setting.
2. **A free summary, updated every hour.** `memory_digest.py` (plain Python, no AI, no API key) writes one Markdown file per day to `~/ai-memory/sessions/YYYY/MM/YYYY-MM-DD.md`, from Claude Code and Codex: what the person asked, the AI's last reply in each turn, the files changed and the session id. Passwords and keys are hidden. Text the person puts between `<private>` and `</private>` is never saved.
3. **A backup copy.** If the person has an external drive, the full conversations (Claude Code and Codex) and the daily summaries are copied to it. It runs with the hourly job, and on a Mac also the moment the drive is plugged in.
4. **Recall.** `recall.py` searches the summaries (the person's message and the AI's reply together). Every AI tool gets one instruction: search the memory first when asked about the past.
5. **A decisions list.** `sessions/decisions/YYYY-MM.md`: the messages where the person set a rule or corrected the AI, newest first.
6. **Automatic recall and session-start memory (optional, Claude Code).** One hook (`auto_recall.py`) attaches the 3 best matching past turns whenever a message talks about the past. A second hook (`recall.py --session-start`) tells a new session what the last sessions in that folder were.

If `~/ai-memory` already exists from an earlier setup, go to "Updating an older setup" at the end instead of starting again.

## Rules for you

- Detect the operating system first (macOS, Windows or Linux) and use only the commands for that system.
- Check before you change. Read each existing file before editing it. Never overwrite or delete a settings or instructions file: add to it, and show the person what you added.
- Everything here is free. Nothing needs an account, a key or a payment. If something seems to cost money, stop and say so.
- Put the memory folder in the home folder (`~/ai-memory`, Windows `%USERPROFILE%\ai-memory`), never in Desktop, Documents or a cloud-synced folder (iCloud, OneDrive, Dropbox, Google Drive).
- If any step fails, stop and explain the error in plain words. Never guess a fix that deletes or moves the person's files.
- Never read conversation files aloud or paste their content into the chat beyond the short test at the end. They can hold private information.
- Explain each step in one plain sentence before you run it. The person may not be technical.

## Step 1. Interview first. Change nothing until the person says yes.

**Hard rule.** Do not install, download, edit a setting or create a scheduled job until this interview is finished and the person has said "yes" to the plan. Even if they say "just do it" or "quickly", ask the questions first, **one per message**: every answer changes what gets installed. Never replace the questions with a table of your own recommended answers; a recommendation goes with its question, and the person answers each one. The only thing you may write before the "yes" is the answers file below.

### 1a. Look before you ask

Find out yourself first, without changing anything, so you never ask what you can check:
- the operating system and version;
- Python 3.9 or newer (`python3 --version`, Windows `py -3 --version`);
- which AI tools are used: `~/.claude/projects` (Claude Code), `~/.codex/sessions` (Codex), `~/.gemini` (Gemini CLI), a Cursor install;
- how big the Claude Code conversations are, and how many days they go back;
- free space on the computer's disk;
- drives that are plugged in now (macOS `/Volumes`, Windows drive letters, Linux `/media` and `/run/media`);
- whether `~/ai-memory` or an earlier setup already exists.

Tell the person in 3 or 4 plain lines what you found.

### 1b. The questions

Ask **one question per message** and stop there, even in plan mode. With each question, give **your recommended answer and why**, based on what you found, so the person can just say "yes" or correct you. Wait for the answer before the next question. Skip a question when an earlier answer makes it unneeded. Use plain words; the person may not be technical.

1. **Tools.** "You use <tools found>. Should the memory cover all of them?" Recommend: all of them.
2. **Computers.** "Is this the only computer you use for AI work?" If they use two, tell them each computer keeps its own memory, and they should run this setup on both.
3. **New computer.** "Is this a new computer, with an old drive that already has an AI Memory folder?" If yes, Step 4b restores it.
4. **Backup drive.** "Do you have an external drive for the backup? It keeps your memory safe if this computer breaks, and moves with you to a new one." Recommend yes. If yes: plug it in and tell me its name, exactly as the computer shows it. Check that it appears. If no: everything stays on this computer, with no second copy.
5. **How long on this computer** (only with a drive). "Keep full conversations on this computer for 10 years, or only 90 days and let the drive keep the rest?" Recommend from the numbers: 90 days if free space is under 50 GB or the conversations are already over 5 GB, otherwise 10 years. With 90 days, they must plug the drive in at least once a month.
6. **Automatic memory** (only if they use Claude Code). "When your message talks about the past, like 'do it the way we decided last time', Claude Code can get your 3 best matching old turns without you asking. A new session can also start with a short list of your last sessions in that folder. Turn both on?" Recommend yes.
7. **Anything else.** "Anything about your setup I should know? For example a work computer with IT rules, or client files you never want copied to a drive." If it is a managed work computer, tell them to check with their IT team before scheduling jobs, and stop if they are not sure.

### 1c. Save every answer

Before the first question, create `~/ai-memory/SETUP_ANSWERS.md` (create the folder if needed) with today's date and what you found in 1a. After **each** answer, add it to the file before you ask the next question. If a later answer changes an earlier one, correct it. The file is the record of this setup; if the chat is lost, you can continue from it.

### 1d. Show the plan and wait for "yes"

When the questions are done, show the plan as a short table: what you will install, where, the drive and its path, 10 years or 90 days, that the job runs every hour, automatic memory on or off, restore or not, and what will be added to which settings and instruction files. Say: "Nothing is changed yet. Shall I start?" Start Step 2 only after a clear yes. If they change something, update the answers file and show the plan again.

Find the drive path from the name: macOS `/Volumes/<name>`, Windows the drive letter such as `E:\`, Linux `/media/<user>/<name>` or `/run/media/<user>/<name>`. Check the path exists before you use it.

## Step 2. Check Python and the conversations

- Python 3.9 or newer: `python3 --version` (Windows: `py -3 --version`). If it is missing, tell the person to install it from python.org (Windows: tick "Add python.exe to PATH"). No packages are needed.
- Claude Code conversations: `~/.claude/projects` (Windows `%USERPROFILE%\.claude\projects`). If it does not exist and there is no drive to restore from, Claude Code was never used here: tell the person and stop.

## Step 3. Keep every conversation (do this before anything else)

Open `~/.claude/settings.json` (Windows `%USERPROFILE%\.claude\settings.json`). Create it as `{}` if it does not exist. Add or change only this key and keep everything else:

```json
"cleanupPeriodDays": 3650
```

Use `90` instead if the person chose 90 days. Verify the file is still valid JSON. (0 is not allowed. 3650 is 10 years.) Tell the person: chats that Claude Code already deleted cannot come back; everything from today is kept.

## Step 4. Install the memory folder

Create `~/ai-memory` and put the three scripts from this repository in it, byte for byte. If you have a local copy of the repository, copy them. Otherwise download them:

macOS / Linux:

```bash
mkdir -p ~/ai-memory
curl -fsSL https://raw.githubusercontent.com/sskghub/ai-memory/main/memory_digest.py -o ~/ai-memory/memory_digest.py
curl -fsSL https://raw.githubusercontent.com/sskghub/ai-memory/main/auto_recall.py -o ~/ai-memory/auto_recall.py
curl -fsSL https://raw.githubusercontent.com/sskghub/ai-memory/main/recall.py -o ~/ai-memory/recall.py
```

Windows (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\ai-memory" | Out-Null
Invoke-WebRequest https://raw.githubusercontent.com/sskghub/ai-memory/main/memory_digest.py -OutFile "$env:USERPROFILE\ai-memory\memory_digest.py"
Invoke-WebRequest https://raw.githubusercontent.com/sskghub/ai-memory/main/auto_recall.py -OutFile "$env:USERPROFILE\ai-memory\auto_recall.py"
Invoke-WebRequest https://raw.githubusercontent.com/sskghub/ai-memory/main/recall.py -OutFile "$env:USERPROFILE\ai-memory\recall.py"
```

Verify the three files exist and start with `#!/usr/bin/env python3`.

### Step 4b. Only for a new computer with an old drive

Copy back, never overwriting a file that already exists:
- `<drive>/AI Memory/summaries/` into `~/ai-memory/sessions/`
- `<drive>/AI Memory/claude-transcripts/` into `~/.claude/projects/`

macOS / Linux: `rsync -a --ignore-existing "<drive>/AI Memory/summaries/" ~/ai-memory/sessions/` and the same for the transcripts. Windows: `robocopy "<drive>\AI Memory\summaries" "%USERPROFILE%\ai-memory\sessions" /E /XC /XN /XO`. Step 3 must already be done, or Claude Code deletes the old restored conversations on its next start.

## Step 5. The first run

macOS / Linux:

```bash
AI_MEMORY_DRIVE="<drive path or empty>" python3 ~/ai-memory/memory_digest.py --all
```

Windows (PowerShell):

```powershell
$env:AI_MEMORY_DRIVE = "<drive path or empty>"; py -3 "$env:USERPROFILE\ai-memory\memory_digest.py" --all
```

The drive path is the drive itself, not a folder inside it. Leave it empty for no backup. The script makes an `AI Memory` folder on the drive, and never writes to the computer's own disk when the drive is unplugged. Verify: the output says how many day files were written, and `~/ai-memory/sessions/` has year and month folders and a `decisions` folder. Codex sessions that Codex has compressed (`.zst`) need Python 3.14 or the `zstd` command; without either they are skipped, and the Claude Code summary still works. Open one day file and show the person its first few lines (not private content beyond that). The first backup can take several minutes.

## Step 6. Run it automatically

The job runs every hour, so a chat is in the memory within the hour. It catches up by itself: if the computer was off for 3 days, the next run writes all 3 days.

**macOS.** Find the full Python path with `command -v python3`. Create `~/Library/LaunchAgents/com.ai-memory.nightly.plist` (replace `<PYTHON>`, `<HOME>` and `<DRIVE>`):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.ai-memory.nightly</string>
  <key>ProgramArguments</key>
  <array><string><PYTHON></string><string><HOME>/ai-memory/memory_digest.py</string></array>
  <key>EnvironmentVariables</key>
  <dict><key>AI_MEMORY_DRIVE</key><string><DRIVE></string></dict>
  <key>StartInterval</key><integer>3600</integer>
  <key>RunAtLoad</key><true/>
  <key>StartOnMount</key><true/>
  <key>StandardOutPath</key><string><HOME>/ai-memory/nightly.log</string>
  <key>StandardErrorPath</key><string><HOME>/ai-memory/nightly.log</string>
</dict>
</plist>
```

```bash
plutil -lint ~/Library/LaunchAgents/com.ai-memory.nightly.plist
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.ai-memory.nightly.plist
launchctl kickstart gui/$(id -u)/com.ai-memory.nightly
```

A sleeping Mac runs the job when it wakes. `StartOnMount` starts it whenever any drive is plugged in, so the backup begins the moment the backup drive is connected; another drive (a USB stick) also starts it, and the script then skips the copy. Verify it with the person: ask them to eject the backup drive and plug it in again, wait one minute, then check that `~/ai-memory/nightly.log` has a new run that ends with "files copied", and that the drive has an `AI Memory` folder. If macOS asks whether Python may access files on a removable volume, tell the person to click Allow, or the copy cannot run.

**Windows (PowerShell).** Use the real Python path, not the Microsoft Store shortcut:

```powershell
[Environment]::SetEnvironmentVariable("AI_MEMORY_DRIVE", "<DRIVE>", "User")
$py = py -3 -c "import sys; print(sys.executable)"
$action = New-ScheduledTaskAction -Execute $py -Argument "`"$env:USERPROFILE\ai-memory\memory_digest.py`""
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1)
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
Register-ScheduledTask -TaskName "AI Memory" -Action $action -Trigger $trigger -Settings $settings
Start-ScheduledTask -TaskName "AI Memory"
```

Windows does not start the copy when the drive is plugged in. Tell the person: the copy starts at the next hourly run after they plug the drive in, or they can run the script once by hand.

**Linux.** Add one line with `crontab -e` (same note as Windows about the drive):

```
0 * * * * AI_MEMORY_DRIVE="<DRIVE>" /usr/bin/python3 $HOME/ai-memory/memory_digest.py >> $HOME/ai-memory/nightly.log 2>&1
```

Verify: the run finished and `~/ai-memory/.last_run` holds today's date.

## Step 7. Tell every AI where the memory is

Add this section, unchanged, to the end of each global instructions file that exists (create the Claude Code one if it is missing). Remove nothing.

- Claude Code: `~/.claude/CLAUDE.md`
- Codex: `~/.codex/AGENTS.md`
- Gemini CLI: `~/.gemini/GEMINI.md`
- Cursor: tell the person to paste it as a User Rule in Cursor's settings.

```markdown
## My AI memory

Every hour my past AI conversations are summarized in ~/ai-memory/sessions/YYYY/MM/YYYY-MM-DD.md (one file per day). The rules I set are listed in ~/ai-memory/sessions/decisions/YYYY-MM.md, newest first.
When I ask about something we discussed or decided before ("what did we decide about X", "last month", "a few weeks ago"):
1. Search first: python3 ~/ai-memory/recall.py "the question in a few key words" (add --month YYYY-MM for one month, -k 10 for more). Try other words and spellings if it misses.
2. Read the matching part of the day file and answer with the date and the session id. When two decisions disagree, the newer one stands.
3. If the summary is not enough, open the full conversation: ~/.claude/projects/<folder>/<session id>.jsonl, or the "AI Memory" folder on my backup drive.
Never edit or delete these files.
```

## Step 8. Automatic memory (only if the person said yes)

Add these two hooks to `~/.claude/settings.json`, keeping every existing hook. If `hooks.UserPromptSubmit` or `hooks.SessionStart` already exists, append one more entry to its list:

```json
"hooks": {
  "UserPromptSubmit": [
    {"matcher": "", "hooks": [{"type": "command", "command": "python3 ~/ai-memory/auto_recall.py", "timeout": 5}]}
  ],
  "SessionStart": [
    {"matcher": "", "hooks": [{"type": "command", "command": "python3 ~/ai-memory/recall.py --session-start", "timeout": 5}]}
  ]
}
```

On Windows use the real Python path and the full script path, for example `"C:\\Python312\\python.exe C:\\Users\\<name>\\ai-memory\\auto_recall.py"`. Verify: the file is valid JSON, and each test prints a block (`<past_memory>`, `<past_sessions>`) or nothing (both are fine; a Python error is not):

```bash
echo '{"prompt":"what did we decide last week about the website?"}' | python3 ~/ai-memory/auto_recall.py
echo "{\"cwd\":\"$PWD\"}" | python3 ~/ai-memory/recall.py --session-start
```

Tell the person: to turn both off, create the file `~/.claude/auto-recall-off`.

## Final check

1. The person opens a **new** session of their AI tool, so it reads the new instructions.
2. They ask: "Using my AI memory, what did I work on yesterday? Give the date and the session id." (Pick a day that has a file in `~/ai-memory/sessions/`.)
3. It passes when the answer names real work from that day and a session id from the day file. If they use Codex too, ask the same question there.

Then tell the person, in plain words:
- where the memory folder is, and that the job runs every hour;
- where the backup goes, and (Mac) that plugging the drive in starts the copy;
- how long the computer keeps full conversations (10 years or 90 days);
- the one-line way to recall something, and that `claude --resume <session id>`, run from the folder shown in the day file, reopens an old conversation;
- what is not covered: chats on the Claude website and ChatGPT (export them monthly), and Gemini CLI and Cursor chats (those tools can search the memory, but their own chats are not in the summary).
- that text between `<private>` and `</private>` in a message is never saved.

## Updating an older setup

For a computer where `~/ai-memory` already exists. Tell the person what changes before you start, and wait for a yes: the summary now runs every hour, includes Codex, keeps longer messages and replies, adds a search script, a decisions list and session-start memory.

1. Download the three scripts again (Step 4). They replace the old `memory_digest.py` and `auto_recall.py`; the summaries and conversations are not touched.
2. Run `python3 ~/ai-memory/memory_digest.py --all` once (with `AI_MEMORY_DRIVE` set as before). It rewrites the day files with the longer limits and adds Codex. A day whose conversations are no longer on the computer keeps its old file.
3. Change the schedule to hourly (Step 6). macOS: edit the plist as shown, then `launchctl bootout gui/$(id -u)/com.ai-memory.nightly` and bootstrap it again. Windows: register the task again with the new trigger (`-Force`). Linux: change the crontab line.
4. Replace the "My AI memory" section in each instructions file with the new text from Step 7.
5. If the person wants session-start memory, add the `SessionStart` hook from Step 8.
6. Run the Final check.
