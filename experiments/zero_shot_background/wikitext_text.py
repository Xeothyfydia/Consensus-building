"""Wikitext to plain sentences. Copied verbatim from fetch_wiki_revision_diffs.py (branch claude/project-thread-2noj61, lines 118-243)."""
import re

REF = re.compile(r'<ref[^>/]*/>|<ref[^>]*>.*?</ref>', re.S | re.I)
COMMENT = re.compile(r'<!--.*?-->', re.S)
TAG = re.compile(r'<[^>]+>')
LINK = re.compile(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]')
EXT = re.compile(r'\[https?://\S+\s*([^\]]*)\]')
FMT = re.compile(r"'{2,}")


RATING = re.compile(r'\{\{\s*(Solid|Safe|Likely|Lean|Tilt|Tossup|Toss-up)\s*(?:\|\s*([A-Za-z]+)\s*)?(?:\|[^{}]*)?\}\}', re.I)


def keep_ratings(text):
    return RATING.sub(lambda m: (m.group(1).title() + (' ' + m.group(2) if m.group(2) else '')), text)


def strip_templates(text):
    out, depth, i = [], 0, 0
    while i < len(text):
        if text.startswith('{{', i):
            depth += 1
            i += 2
        elif text.startswith('}}', i) and depth:
            depth -= 1
            i += 2
        else:
            if not depth:
                out.append(text[i])
            i += 1
    return ''.join(out)


def clean_inline(line):
    line = LINK.sub(r'\1', line)
    line = EXT.sub(r'\1', line)
    return ' '.join(FMT.sub('', TAG.sub('', line)).split())


CELL_ATTR = re.compile(r'^\s*(?:[a-z-]+\s*=\s*("[^"]*"|\S+)\s*)+\|(?!\|)(.*)$', re.S | re.I)


def table_rows(lines):
    """Flatten wikitable rows. Data rows are paired with the header row when the cell counts match,
    e.g. 'Poll source: Emerson College, Date: May 1-3, 2026, Barrett: 45%, Smith: 42%'."""
    rows, cells, header, is_header = [], [], None, False

    def flush():
        nonlocal header
        if not cells:
            return
        if is_header and header is None:
            header = cells[:]
            return
        if header and len(header) == len(cells):
            rows.append(', '.join(f'{h}: {c}' for h, c in zip(header, cells) if c and h))
        else:
            rows.append('; '.join(c for c in cells if c))

    for line in lines:
        if line.startswith('|-') or line.startswith('|}'):
            flush()
            cells, is_header = [], False
            continue
        if line.startswith(('|+', '{|')):
            continue
        if line.startswith(('|', '!')):
            is_header = is_header or line.startswith('!')
            for cell in re.split(r'\|\||!!', line[1:]):
                m = CELL_ATTR.match(cell)
                if m:
                    cell = m.group(2)  # drop cell attributes like style="..."|
                cells.append(clean_inline(cell))
        elif cells:
            cells[-1] = (cells[-1] + ' ' + clean_inline(line)).strip()
    flush()
    return [r for r in rows if len(re.findall(r'[A-Za-z]{2,}', r)) >= 3]


def sentences(raw, section=None):
    """Rough plain-text sentences and table rows with their heading path. Templates are dropped.

    section: keep only text under a heading whose title contains this string, including its subsections.
    """
    text = COMMENT.sub('', raw)
    text = REF.sub('', text)
    text = strip_templates(keep_ratings(text))
    stack, result, in_table, table = [], [], False, []

    def path():
        return ' > '.join(t for _, t in stack)

    sec_re = re.compile(r'\b' + re.escape(section) + r'\b', re.I) if section else None

    def wanted():  # word-boundary match, so 'District 1' does not match 'District 12'
        return not section or any(sec_re.search(t) for _, t in stack)

    for line in text.split('\n'):
        if in_table:
            table.append(line.strip())
            if line.strip().startswith('|}'):
                in_table = False
                if wanted():
                    result.extend((path(), 'Table row: ' + r) for r in table_rows(table))
                table = []
            continue
        if line.strip().startswith('{|'):
            in_table, table = True, [line.strip()]
            continue
        h = re.match(r'^(=+)\s*(.*?)\s*\1\s*$', line)
        if h:
            level = len(h.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, h.group(2)))
            continue
        if not wanted():
            continue
        line = line.lstrip('*#:; ').strip()
        if not line or line.startswith(('[[File:', '[[Image:', '[[Category:', '|', '!')):
            continue
        line = clean_inline(line)
        for s in re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"(])', line):
            s = ' '.join(s.split())
            if len(s) >= 25:
                result.append((path(), s))
    return result

