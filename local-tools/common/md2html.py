#!/usr/bin/env python3
"""Minimal markdown -> HTML body (stdlib only): # headings, -/*/1. lists (nested by indent), | tables |, ``` fences,
> quotes, --- rules, paragraphs; inline **bold**, *em*, `code`, [text](url), ~~del~~. Enough for reports, notes, EVAL.md.
An HTML comment outside a code fence is not shown. A line `<!-- part -->` marks the block under it `data-part`: phone-shot
starts a new picture there (phone-cuts.js). A paragraph that is one picture is `<p class="pic">`, as wide as the page."""
import html, re, sys

def inline(t):
    t = html.escape(t, quote=False)
    spans = []

    def keep(m):
        spans.append('<code>%s</code>' % m.group(1))
        return '\x01%d\x02' % (len(spans) - 1)

    t = re.sub(r'`([^`]+)`', keep, t)   # code is set aside: emphasis and links inside it are plain text
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?!\w)', r'<em>\1</em>', t)
    t = re.sub(r'(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)', r'<em>\1</em>', t)
    t = re.sub(r'~~(.+?)~~', r'<del>\1</del>', t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img alt="\1" src="\2">', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', t)
    return re.sub('\x01(\\d+)\x02', lambda m: spans[int(m.group(1))], t)

def cells(line):
    line = line.strip()
    if line.startswith('|'): line = line[1:]
    if line.endswith('|'): line = line[:-1]
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line)]

PART = '\x00part'

class Blocks(list):
    """the blocks of a page; the one added after a part mark carries data-part"""
    part = False
    def append(self, h):
        if self.part: h = re.sub(r'^(<\w+[^>]*?)>', r'\1 data-part>', h, count=1); self.part = False
        list.append(self, h)

def comments(text):
    """text without its HTML comments, a `<!-- part -->` line turned into the part mark; code fences are left alone"""
    out = []
    for k, seg in enumerate(re.split(r'(?m)(^```.*?^```[^\n]*$)', text, flags=re.S)):
        if k % 2 == 0:
            seg = re.sub(r'(?m)^[ \t]*<!--\s*part\s*-->[ \t]*$', PART, seg)
            seg = re.sub(r'[ \t]*<!--.*?-->', '', seg, flags=re.S)
        out.append(seg)
    return ''.join(out)

def render(lines):
    out, i, n = Blocks(), 0, len(lines)
    para = []
    def flush():
        if para:
            t = inline(' '.join(para)); para.clear()
            out.append('<p%s>%s</p>' % (' class="pic"' if re.fullmatch(r'<img [^>]*>', t) else '', t))
    while i < n:
        l = lines[i]
        if l == PART:
            flush(); out.part = True; i += 1; continue
        if l.startswith('```'):
            flush(); j = i + 1; buf = []
            while j < n and not lines[j].startswith('```'): buf.append(lines[j]); j += 1
            out.append('<pre class="code"><code>%s</code></pre>' % html.escape('\n'.join(buf))); i = j + 1; continue
        m = re.match(r'^(#{1,6})\s+(.*)$', l)
        if m:
            flush(); out.append('<h%d>%s</h%d>' % (len(m.group(1)), inline(m.group(2).rstrip('# ')), len(m.group(1)))); i += 1; continue
        if re.match(r'^\s*([-*_])(\s*\1){2,}\s*$', l):
            flush(); out.append('<hr>'); i += 1; continue
        if l.strip().startswith('|') and i + 1 < n and re.match(r'^\s*\|?\s*:?-{2,}', lines[i + 1]):
            flush(); head = cells(l); j = i + 2; rows = []
            while j < n and lines[j].strip().startswith('|'): rows.append(cells(lines[j])); j += 1
            t = ['<table><thead><tr>%s</tr></thead><tbody>' % ''.join('<th>%s</th>' % inline(c) for c in head)]
            for r in rows: t.append('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in r))
            t.append('</tbody></table>'); out.append(''.join(t)); i = j; continue
        if l.startswith('>'):
            flush(); buf = []
            while i < n and lines[i].startswith('>'): buf.append(lines[i][1:].lstrip()); i += 1
            out.append('<blockquote>%s</blockquote>' % render(buf)); continue
        m = re.match(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$', l)
        if m:
            flush(); out.append(render_list(lines, i)[0]); i = render_list(lines, i)[1]; continue
        if not l.strip():
            flush(); i += 1; continue
        para.append(l.strip()); i += 1
    flush()
    return '\n'.join(out)

def render_list(lines, i):
    n = len(lines)
    m = re.match(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$', lines[i])
    ind = len(m.group(1)); ordered = m.group(2)[0].isdigit()
    tag = 'ol' if ordered else 'ul'; items = []
    while i < n:
        m = re.match(r'^(\s*)([-*+]|\d+[.)])\s+(.*)$', lines[i])
        if m and len(m.group(1)) == ind:
            text = m.group(3); i += 1; sub = []
            while i < n and (lines[i].startswith(' ' * (ind + 2)) and lines[i].strip() or (lines[i].strip() and not re.match(r'^(\s*)([-*+]|\d+[.)])\s+', lines[i]) and not lines[i].startswith('#') and not lines[i].strip().startswith('|'))):
                sub.append(lines[i]); i += 1
            body = inline(text)
            if sub:
                if re.match(r'^\s*([-*+]|\d+[.)])\s+', sub[0]): body += render(sub)
                else: body += ' ' + inline(' '.join(s.strip() for s in sub))
            items.append('<li>%s</li>' % body)
        elif m and len(m.group(1)) > ind:
            h, i = render_list(lines, i); items[-1] = items[-1][:-5] + h + '</li>'
        else: break
    return '<%s>%s</%s>' % (tag, ''.join(items), tag), i

if __name__ == '__main__':   # md2screens.py imports inline() from here
    src = sys.argv[1] if len(sys.argv) > 1 else '/dev/stdin'
    text = open(src, encoding='utf-8', errors='replace').read()
    text = re.sub(r'^---\n.*?\n---\n', '', text, count=1, flags=re.S)  # frontmatter
    sys.stdout.write(render(comments(text.replace('\r', '')).split('\n')))
