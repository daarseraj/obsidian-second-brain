#!/usr/bin/env python3
"""Convert a claude.ai data export (conversations.json) into Obsidian notes.

Usage: python3 import_claude_export.py <conversations.json or export.zip> <vault>/raw/chats
One note per conversation: YYYY-MM/<date> <title>.md. Re-running updates changed chats
(matched by conversation id in frontmatter) and skips unchanged ones.
Titles matching any regex line in import_exclude.txt (next to this script) are skipped.
Every note is marked visibility: private.
The owner's turns are labelled OWNER below; check_vault.py uses the same label.
"""
import json, os, re, sys, zipfile, io

OWNER = 'Me'

def load(path):
    if path.endswith('.zip'):
        with zipfile.ZipFile(path) as z:
            name = next(n for n in z.namelist() if n.endswith('conversations.json'))
            return json.load(io.TextIOWrapper(z.open(name), encoding='utf-8'))
    with open(path, encoding='utf-8') as f:
        return json.load(f)

def msg_text(m):
    parts = []
    for c in m.get('content') or []:
        if isinstance(c, dict) and c.get('type') == 'text' and c.get('text'):
            parts.append(c['text'])
    if not parts and m.get('text'):
        parts.append(m['text'])
    for a in m.get('attachments') or []:
        n = a.get('file_name') or 'attachment'
        parts.append(f"[attachment: {n}]")
    return '\n\n'.join(parts).strip()

def slug(s):
    s = re.sub(r'[\\/:*?"<>|#^\[\]]', ' ', s or 'Untitled').strip()
    return re.sub(r'\s+', ' ', s)[:80] or 'Untitled'

def main(src, out):
    convs = load(src)
    if isinstance(convs, dict):
        convs = convs.get('conversations') or convs.get('data') or []
    existing = {}
    for root, _, files in os.walk(out):
        for fn in files:
            if fn.endswith('.md'):
                p = os.path.join(root, fn)
                head = open(p, encoding='utf-8').read(600)
                m = re.search(r'^chat_id: (\S+)$', head, re.M)
                u = re.search(r'^updated: (\S+)$', head, re.M)
                if m: existing[m.group(1)] = (p, u.group(1) if u else '')
    ex_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'import_exclude.txt')
    excludes = []
    if os.path.exists(ex_path):
        for ln in open(ex_path, encoding='utf-8'):
            ln = ln.strip()
            if ln and not ln.startswith('#'):
                excludes.append(re.compile(ln, re.I))
    new = upd = same = skipped = 0
    for c in convs:
        cid = c.get('uuid') or c.get('id')
        msgs = c.get('chat_messages') or c.get('messages') or []
        if not cid or not msgs: continue
        if not any(msg_text(m) for m in msgs): continue
        created = (c.get('created_at') or '')[:10] or 'unknown'
        updated = c.get('updated_at') or created
        if cid in existing and existing[cid][1] == updated:
            same += 1; continue
        name = c.get('name') or ''
        if not name.strip():
            first = next((msg_text(m) for m in msgs if (m.get('sender') or m.get('role')) in ('human','user') and msg_text(m)), '')
            name = (first.split('\n')[0][:60] or 'Untitled').strip()
        title = slug(name)
        if any(x.search(title) for x in excludes):
            skipped += 1; continue
        lines = ['---', 'type: chat', f'chat_id: {cid}', f'title: "{title}"',
                 f'created: {created}', f'updated: {updated}', 'summary: ' + json.dumps((c.get('summary') or '')[:500]),
                 f'project: {c.get("project_uuid") or (c.get("project") or {}).get("uuid","") if isinstance(c.get("project"),dict) else c.get("project_uuid","")}',
                 'source: claude.ai data export', 'author: export', 'visibility: private', '---',
                 f'# {title}', '']
        for m in msgs:
            who = OWNER if (m.get('sender') or m.get('role')) in ('human', 'user') else 'Claude'
            t = msg_text(m)
            if not t: continue
            lines += [f'### {who} · {(m.get("created_at") or "")[:16].replace("T"," ")}', '', t, '']
        body = '\n'.join(lines)
        if cid in existing:
            path = existing[cid][0]; upd += 1
        else:
            d = os.path.join(out, created[:7]); os.makedirs(d, exist_ok=True)
            path = os.path.join(d, f'{created} {title}.md')
            i = 2
            while os.path.exists(path):
                path = os.path.join(d, f'{created} {title} ({i}).md'); i += 1
            new += 1
        open(path, 'w', encoding='utf-8').write(body)
    print(f'new {new}, updated {upd}, unchanged {same}, skipped by exclude list {skipped}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
