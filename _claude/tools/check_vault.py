#!/usr/bin/env python3
"""Vault checks for rule 14 in CLAUDE.md. Run from the vault root:  python3 -I _claude/tools/check_vault.py
Checks the wiki (everything outside raw/, _templates/, .obsidian/):
  1. every [[link]] resolves to a real file
  2. every "quote" ([[source]]) is found word for word in that source (the owner's turns only, for chats)
  3. every wiki note outside the system folders has at least one inbound link from another wiki note
  4. every Claude-written connection, idea, like and reflection fills every section of its template
     (a section holding only a comment counts as empty)
Exit code 0 when clean, 1 when anything fails. Read-only: it never changes a file."""
import os, re, sys, collections
V = os.getcwd()
SKIP = {'.obsidian', '.git', '.trash', 'node_modules'}
OWNER = 'Me'  # speaker label the importer gives the owner's turns in raw/chats
files = []
for root, dirs, fs in os.walk(V):
    dirs[:] = [d for d in dirs if d not in SKIP]
    for f in fs:
        if f != '.DS_Store': files.append(os.path.relpath(os.path.join(root, f), V))
md = [f for f in files if f.lower().endswith('.md')]
byname = collections.defaultdict(list); bypath = {}
for f in files:
    base = os.path.basename(f); stem = base[:-3] if base.lower().endswith('.md') else base
    byname[stem.lower()].append(f); bypath[(f[:-3] if f.lower().endswith('.md') else f).lower()] = f; bypath[f.lower()] = f
def resolve(t):
    tl = t.strip().lower()
    if tl in bypath: return bypath[tl]
    base = tl.split('/')[-1]
    if base.endswith('.md'): base = base[:-3]
    c = byname.get(base, [])
    return sorted(c, key=len)[0] if c else None
def is_wiki(f): return not f.startswith(('raw/', '_templates/'))
SYSTEM = ('_claude/', '40-archive/', '50-daily/', '00-inbox/')
ROOT_OK = {'index.md', 'log.md', 'CLAUDE.md', 'Home.md', 'README.md'}
LINK = re.compile(r'!?\[\[([^\]\n]+?)\]\]'); FENCE = re.compile(r'```.*?```', re.S); INLINE = re.compile(r'`[^`\n]*`')
QUOTE = re.compile(r'"([^"\n]{12,500})"\s*\(\[\[([^\]|#\n]+)')
def norm(s):
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), (' ', ' ')): s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip().lower()
cache = {}
def source_text(path):
    if path not in cache:
        t = open(os.path.join(V, path), encoding='utf-8', errors='replace').read()
        if path.startswith('raw/chats/'):
            parts = re.split(r'\n### (' + re.escape(OWNER) + r'|Claude) · [^\n]*\n', '\n' + t)
            t = '\n'.join(parts[i + 1] for i in range(1, len(parts), 2) if parts[i] == OWNER)
        cache[path] = norm(t)
    return cache[path]
broken = collections.defaultdict(set); badq = []; inbound = collections.defaultdict(set); nq = 0
for f in md:
    if not is_wiki(f): continue
    txt = open(os.path.join(V, f), encoding='utf-8', errors='replace').read()
    body = INLINE.sub('', FENCE.sub('', txt))
    for tgt in LINK.findall(body):
        t = tgt.split('|')[0].split('#')[0].split('^')[0].strip()
        if not t: continue
        r = resolve(t)
        if r is None: broken[t].add(f)
        elif r != f and not f.startswith(SYSTEM) and f not in ('index.md', 'log.md'): inbound[r].add(f)
    if f.startswith(('_claude/', '40-archive/', '50-daily/')): continue
    for q, src in QUOTE.findall(txt):
        r = resolve(src.strip()); nq += 1
        if r is None or not r.lower().endswith('.md'): badq.append((f, src, q[:90], 'source not found')); continue
        if norm(q) not in source_text(r): badq.append((f, src, q[:90], 'quote not in source'))
orphans = sorted(f for f in md if is_wiki(f) and not f.startswith(SYSTEM) and f not in ROOT_OK and not inbound.get(f))
DEPTH_TYPES = ('connection', 'idea', 'like', 'reflection'); COMMENT = re.compile(r'<!--.*?-->', re.S)
def front(t):
    m = re.match(r'---\n(.*?)\n---\n', t, re.S)
    return dict(re.findall(r'^(\w+):[ \t]*(.*)$', m.group(1), re.M)) if m else {}
def sections(t):
    t = COMMENT.sub('', re.sub(r'^---\n.*?\n---\n', '', t, flags=re.S)); out = {}; cur = None
    for line in t.split('\n'):
        h = re.match(r'##\s+(.+?)\s*$', line)
        if h: cur = h.group(1).strip().lower(); out[cur] = []; continue
        if cur is not None and not line.startswith('Up: [['): out[cur].append(line)
    return {k: '\n'.join(v).strip() for k, v in out.items()}
tmpl = {ty: list(sections(open(os.path.join(V, '_templates', ty.capitalize() + '.md'), encoding='utf-8').read())) for ty in DEPTH_TYPES}
thin = []; nd = 0
for f in md:
    if not is_wiki(f) or f.startswith('40-archive/'): continue
    t = open(os.path.join(V, f), encoding='utf-8', errors='replace').read(); m = front(t); ty = m.get('type', '').strip()
    if ty not in DEPTH_TYPES or m.get('author', '').strip() != 'claude': continue
    nd += 1; s = sections(t); miss = [h for h in tmpl[ty] if not s.get(h)]
    if ty == 'connection':
        lk = re.search(r'\*\*The link:\*\*(.*)', COMMENT.sub('', t))
        if not lk or not lk.group(1).strip(): miss.insert(0, 'the link')
    if miss: thin.append((f, ', '.join(miss)))
show_raw = '--all' in sys.argv
hard = {t: s for t, s in broken.items() if any(not x.startswith(('_claude/reports/', '40-archive/')) for x in s)}
print('notes: %d wiki, %d total | quotes checked: %d' % (sum(1 for f in md if is_wiki(f)), len(md), nq))
print('broken links: %d (in old reports and archive only: %d)' % (len(hard), len(broken) - len(hard)))
for t in sorted(hard): print('  [[%s]] <- %s' % (t, '; '.join(sorted(hard[t])[:3])))
print('quotes not found: %d' % len(badq))
for b in badq: print('  %s | [[%s]] | "%s" | %s' % b)
print('orphans: %d' % len(orphans))
for o in orphans: print('  ' + o)
print('thin notes: %d (of %d thinking-layer notes checked)' % (len(thin), nd))
for f, miss in thin: print('  %s | empty: %s' % (f, miss))
sys.exit(1 if (hard or badq or orphans or thin) else 0)
