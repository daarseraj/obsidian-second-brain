# Obsidian Second Brain for Claude

An Obsidian vault that Claude keeps for you. You capture stories, ideas and things you like in your own words, and Claude files them, links them and tells you what it notices, without ever putting words in your mouth.

Use it if your Claude chats don't remember each other, your notes never talk to each other or you want one place that holds who you are, what you do and what you want.

## How it works

```mermaid
flowchart LR
    A[You capture<br/>chat, inbox, clipper, files, interviews] --> B[raw/<br/>your words, read-only]
    B --> C[Compile<br/>Claude ingests and links]
    C --> D[Wiki<br/>people, projects, topics]
    C --> E[Thinking<br/>ideas, connections, taste]
    D --> F[Reflect<br/>weekly note back to you]
    E --> F
    C --> G[check_vault.py<br/>links and quotes verified]
```

There are three layers.

| Layer | Folder | Who writes it |
|---|---|---|
| Sources | `raw/` | You, imports and the Web Clipper. Claude only reads it |
| Wiki | `10-projects/` to `40-archive/` | Claude, with a link to the source for every claim |
| Thinking | `30-resources/ideas/`, `connections/`, `taste/`, `reflections/` | Claude, quoting you word for word and labelling its own readings |

`CLAUDE.md` holds the rules Claude follows in every session. It is the engine of the kit. Read it once before you start.

## What makes it different

- **Your words stay yours.** Claude never rewrites your prose. Quotes are exact and anything Claude infers is labelled as a reading.
- **Claims are checked by a script.** `check_vault.py` fails a run when a link is broken, a quote can't be found in its source, a note is orphaned or a thinking note leaves a section empty. A Stop hook runs it at the end of every Claude Code turn.
- **Private by default.** Every note is private until you mark it public. Only you can. Anything public reads only notes marked `visibility: public`.
- **Connections earn their place.** Claude writes at most two a run, each with evidence from different parts of your life, why it is not obvious and where it may be wrong.
- **Draft only.** Claude never sends, posts or messages anyone from the vault.

## Quick start

You need [Obsidian](https://obsidian.md), [Claude Code](https://code.claude.com) and Python 3.

1. Click **Use this template** at the top of this page to make your own copy. Keep it private.
2. Clone your copy, then open the folder in Obsidian as a vault.
3. Open `CLAUDE.md` and put your name where it says `{{your name}}`. Edit the Writing section and the list of how you want Claude to work.
4. Open Claude Code in the vault folder and say `interview me about` and a moment that mattered to you.
5. Type anything in `00-inbox/Capture.md` during the week, then say `compile`.

## What you can say

| Say | What Claude does |
|---|---|
| `compile` | Files the inbox and new sources, links them and writes a brief in `_claude/reports/` |
| `interview me about ...` | Asks one question at a time and saves your answers word for word as a story |
| `connect` | Looks for links between notes from different parts of your life |
| `reflect` | Writes the weekly note back to you, including what you said next to what you did |
| `lint` | Fixes broken links and orphans and reports stale claims and conflicts |

Compile and reflect work best as scheduled tasks, daily and weekly.

## Bring in your Claude chats

Request a data export from claude.ai, drop the zip in `00-inbox/claude-export/` and say `compile`. The importer turns each conversation into a private note in `raw/chats/`. Titles that match a line in `_claude/tools/import_exclude.txt` are skipped, which is the place to keep out anything confidential, such as work chats.

## Keeping it private

Your vault holds your life. The `.gitignore` keeps everything in `raw/` and the chat export folder out of git by default. If you back the vault up to GitHub, use a private repository.

## What's inside

```
CLAUDE.md          the rules Claude follows
Home.md            your way in
index.md, log.md   the catalogue and the history
_templates/        Story, Idea, Connection, Like, Reflection, Session and more
_claude/tools/     check_vault.py, stop_hook.py, import_claude_export.py
.claude/           the Stop hook setting for Claude Code
.obsidian/         attachment, template and daily note settings
```

## Licence

MIT. See [LICENSE](LICENSE).
