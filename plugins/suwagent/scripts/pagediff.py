"""What changed in a suwagent page against the repository's base branch, marked in a copy of the page for publishing.

Only the text a reader reads is compared: a block that only changed its look (a list turned into two columns, a
sentence moved into a card) is not marked. A Mermaid diagram is compared by its source, so its own new nodes and
arrows are drawn green and the removed ones red. Standard library only, like vdoc.py."""

import base64
import difflib
import hashlib
import html
import mimetypes
import re
import subprocess
from pathlib import Path

CONTENT = re.compile(r"(<!-- CONTENT START -->)(.*?)(<!-- CONTENT END -->)", re.S)
FIGURE = re.compile(r'<figure class="diagram"[^>]*>.*?</figure>', re.S)
MERMAID = re.compile(r'<script type="text/x-mermaid"([^>]*)>(.*?)</script>', re.S)
UNREAD = re.compile(r"<(svg|script|style|template)\b.*?</\1>|<figure class=\"diagram\"[^>]*>.*?</figure>|<!--.*?-->",
                    re.S | re.I)
TOKEN = re.compile(r"<[^>]+>|\s+|[^\s<]+")
BLOCK = re.compile(r"</?(p|li|ul|ol|h[1-6]|div|section|header|footer|table|thead|tbody|tr|td|th|figure|figcaption|"
                   r"dl|dt|dd|blockquote|pre|details|summary|form|fieldset|legend|label|br)\b", re.I)
SMALL_GAP = 6
BREAK = "\n"

LABELS = {
    "en": {"against": "Changes against {base}", "previous": "Changes against the previous version", "earlier": "Previous change", "next": "Next change",
           "moved_down": "moved down ↓", "moved_up": "moved up ↑", "added": "new", "removed": "removed",
           "was": "was", "before": "before", "after": "after"},
    "pl": {"against": "Zmiany względem {base}", "previous": "Zmiany względem poprzedniej wersji", "earlier": "Poprzednia zmiana", "next": "Następna zmiana",
           "moved_down": "przeniesione niżej ↓", "moved_up": "przeniesione wyżej ↑", "added": "nowe",
           "removed": "usunięte", "was": "było", "before": "przed", "after": "po"},
}


def git(cwd, *args):
    """git's answer, or None when git fails or is not installed: then there is nothing to compare with."""
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def base_branch(cwd):
    """The branch changes are merged into: `git config suwagent.diffBase`, else the remote's default branch, else
    main or master, whichever exists."""
    chosen = git(cwd, "config", "suwagent.diffBase") or git(cwd, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if chosen:
        return chosen
    return next((b for b in ("main", "master", "origin/main", "origin/master")
                 if git(cwd, "rev-parse", "--verify", "--quiet", b)), None)


def base_version(path):
    """(text of the page in the base, its name for the reader as "main" or None for the previous version, the
    commit it was read from), or None when there is nothing to compare: not in git, no base branch, or a page the
    base never had."""
    path = Path(path).resolve()
    cwd = path.parent
    rel = git(cwd, "ls-files", "--full-name", "--", path.name)
    branch = base_branch(cwd)
    fork = branch and git(cwd, "merge-base", "HEAD", branch)
    if not rel or not fork:
        return None
    current = path.read_text(encoding="utf-8")
    old = git(cwd, "show", f"{fork}:{rel}")
    if old is not None and old.strip() != current.strip():
        return old, branch.removeprefix("origin/"), fork
    last = git(cwd, "log", "-1", "--format=%H", fork, "--", f":(top){rel}")
    previous = last and git(cwd, "show", f"{last}~1:{rel}")
    return (previous, None, f"{last}~1") if previous else None


def media_of(path, commit):
    """media(side, src): the bytes of a file the page shows, from the working tree for "new" and from the commit
    for "old"; None when it is not there."""
    path = Path(path).resolve()
    rel_dir = Path(git(path.parent, "ls-files", "--full-name", "--", path.name) or path.name).parent

    def media(side, src):
        if src.startswith(("data:", "http://", "https://")):
            return None
        if side == "new":
            file = path.parent / src
            return file.read_bytes() if file.is_file() else None
        r = subprocess.run(["git", "show", f"{commit}:{(rel_dir / src).as_posix()}"], cwd=path.parent, capture_output=True)
        return r.stdout if r.returncode == 0 else None
    return media


def read_tokens(body):
    """The body as tokens; a stretch nobody reads as text (a drawing, a script, a comment) is one tag-like token."""
    out, pos = [], 0
    for m in UNREAD.finditer(body):
        out += TOKEN.findall(body[pos:m.start()])
        out.append("<" + m.group(0)[1:])
        pos = m.end()
    return out + TOKEN.findall(body[pos:])


MEDIA = re.compile(r'<(img|video)\b[^>]*?\bsrc="([^"]+)"', re.I)


def words(tokens, media_key=lambda src: src):
    """(index into tokens, comparable word) of each word, with one BREAK where a block starts or ends, so that two
    blocks never share a run of words but a change of the block's tags alone changes nothing. A picture or a
    recording is one word, named by its file and what the file holds, so a replaced picture is a changed word."""
    out = []
    for i, t in enumerate(tokens):
        media = MEDIA.match(t)
        if media:
            out.append((i, "\0" + media_key(media[2])))
        elif t.startswith("<"):
            if BLOCK.match(t):
                while out and out[-1][1] == " ":
                    out.pop()
                if out and out[-1][1] != BREAK:
                    out.append((i, BREAK))
        elif t.isspace():
            if out and out[-1][1] != BREAK:
                out.append((i, " "))
        else:
            out.append((i, html.unescape(t)))
    return out


def slid(ops, a, b):
    """The opcodes with each pure insertion or deletion moved, over words it repeats, to start right after a block
    boundary when it can, so a new paragraph is marked whole instead of borrowing the end of the one beside it."""
    ops = [list(op) for op in ops]
    for before, op, after in zip(ops, ops[1:], ops[2:]):
        if op[0] not in ("insert", "delete") or before[0] != "equal" or after[0] != "equal":
            continue
        seq, lo, hi = (b, 3, 4) if op[0] == "insert" else (a, 1, 2)

        def starts_block(start):
            return start == 0 or seq[start - 1][1] == BREAK
        shifts = [0]
        while op[lo] + shifts[-1] > before[lo] and seq[op[lo] + shifts[-1] - 1][1] == seq[op[hi] + shifts[-1] - 1][1]:
            shifts.append(shifts[-1] - 1)
        right = 0
        while op[hi] + right < after[hi] and seq[op[lo] + right][1] == seq[op[hi] + right][1]:
            right += 1
            shifts.append(right)
        best = next((sh for sh in sorted(shifts, key=abs) if starts_block(op[lo] + sh)), 0)
        for i in (1, 2, 3, 4):
            op[i] += best
        before[2] += best
        before[4] += best
        after[1] += best
        after[3] += best
    return [tuple(op) for op in ops]


def plain(seq):
    return [w for _, w in seq if w not in (" ", BREAK)]


def segments(seq):
    """(start, end) of each block of a word list, a block ending with its boundary, covering the whole list."""
    out, start = [], 0
    for k, (_, w) in enumerate(seq):
        if w == BREAK:
            out.append((start, k + 1))
            start = k + 1
    return out + ([(start, len(seq))] if start < len(seq) else [])


def changes(a, b):
    """Opcodes of the word lists. Whole blocks are matched first, so a paragraph that kept its words stays put and
    one that moved is lost in one place and added in another; words are compared only inside unmatched blocks, and
    a change split there by a few equal words is joined into one."""
    sa, sb = segments(a), segments(b)
    out = []
    blocks_ = difflib.SequenceMatcher(None, [tuple(plain(a[lo:hi])) for lo, hi in sa],
                                      [tuple(plain(b[lo:hi])) for lo, hi in sb], autojunk=False)
    for op, x1, x2, y1, y2 in blocks_.get_opcodes():
        if op == "equal":
            continue
        i1 = sa[x1][0] if x1 < len(sa) else len(a)
        i2 = sa[x2 - 1][1] if x2 > x1 else i1
        j1 = sb[y1][0] if y1 < len(sb) else len(b)
        j2 = sb[y2 - 1][1] if y2 > y1 else j1
        out += word_changes(a, b, i1, i2, j1, j2)
    return out


def word_changes(a, b, i1, i2, j1, j2):
    raw = difflib.SequenceMatcher(None, [w for _, w in a[i1:i2]], [w for _, w in b[j1:j2]], autojunk=False).get_opcodes()
    shifted = [(op, p1 + i1, p2 + i1, q1 + j1, q2 + j1) for op, p1, p2, q1, q2 in raw]
    out = []
    for op in slid(shifted, a, b):
        gap = op[0] == "equal" and op[2] - op[1] <= SMALL_GAP and BREAK not in [w for _, w in a[op[1]:op[2]]]
        if out and out[-1][0] != "equal" and (op[0] != "equal" or gap):
            p = out.pop()
            out.append(("replace", p[1], op[2], p[3], op[4]))
        else:
            out.append(op)
    return [op for op in out if op[0] != "equal"]


MOVE_MIN_WORDS = 4
MOVE_MIN_SIMILARITY = 0.8


def lost_markup(text, whole_block):
    return f'<del class="vd vd-block">{text}</del>' if whole_block else f'<del class="vd">{text}</del>'


def blocks(seq, lo, hi):
    """(start, end) of each run of words between block boundaries within seq[lo:hi]."""
    out, start = [], lo
    for k in range(lo, hi + 1):
        if k == hi or seq[k][1] == BREAK:
            if plain(seq[start:k]):
                out.append((start, k))
            start = k + 1
    return out


def moves(lost, added, a, b):
    """{lost block: added block} for each block of words that went from one place and came back almost the same
    (MOVE_MIN_SIMILARITY of its words) at another: at least MOVE_MIN_WORDS words, or a whole paragraph."""
    out, taken = {}, set()
    for i1, i2 in lost:
        words_ = plain(a[i1:i2])
        whole = (i1 == 0 or a[i1 - 1][1] == BREAK) and (i2 == len(a) or a[i2][1] == BREAK)
        if len(words_) < MOVE_MIN_WORDS and not whole:
            continue
        ratio, best = max(((difflib.SequenceMatcher(None, words_, plain(b[j1:j2]), autojunk=False).ratio(), (j1, j2))
                           for j1, j2 in added if (j1, j2) not in taken), default=(0, None))
        if ratio >= MOVE_MIN_SIMILARITY:
            out[(i1, i2)] = best
            taken.add(best)
    return out


def mark_text(old_body, new_body, media=lambda side, src: None, labels=None):
    """new_body with the words it added in <ins> and the words it lost in <del> where they stood; a paragraph moved
    elsewhere is marked as moved in its new place, with only a pointer left in the old one. media(side, src) gives
    the bytes of a picture of the old or new page, so a picture that came, went or was replaced is marked too."""
    labels = labels or LABELS["en"]

    def key(side):
        def media_key(src):
            data = media(side, src)
            return src + ("#" + hashlib.sha1(data).hexdigest() if data else "")
        return media_key
    a_tok, b_tok = read_tokens(old_body), read_tokens(new_body)
    a, b = words(a_tok, key("old")), words(b_tok, key("new"))

    def old_text(lo, hi):
        out = []
        for k in range(lo, hi):
            word = a[k][1]
            if word == BREAK:
                out.append(" ")
            elif word.startswith("\0"):
                tag = a_tok[a[k][0]]
                out.append(lost_media(tag, media("old", MEDIA.match(tag)[2])))
            else:
                out.append(a_tok[a[k][0]])
        return "".join(out).strip()

    def position(j):
        """Where something lost before the j-th word of the new page is shown: just before that word, or at the end
        of the section before it, so it never opens the next section."""
        at = b[j][0] if j < len(b) else len(b_tok)
        start = b[j - 1][0] + 1 if j else 0
        return next((k for k in range(start, at) if b_tok[k].lower().startswith("</section")), at)
    ops = changes(a, b)
    moved = moves([blk for _, i1, i2, _, _ in ops for blk in blocks(a, i1, i2)],
                  [blk for _, _, _, j1, j2 in ops for blk in blocks(b, j1, j2)], a, b)
    arrived = {to: frm for frm, to in moved.items()}
    kind, lost_at = {}, {}

    def lose(at, piece):
        lost_at.setdefault(at, []).append(piece)
    for _, i1, i2, j1, j2 in ops:
        for k in range(j1, j2):
            if b[k][1] != BREAK:
                kind[b[k][0]] = "add"
        for (q1, q2), (f1, f2) in ((blk, arrived[blk]) for blk in blocks(b, j1, j2) if blk in arrived):
            inner = difflib.SequenceMatcher(None, [w for _, w in a[f1:f2]], [w for _, w in b[q1:q2]], autojunk=False)
            for op, p1, p2, r1, r2 in inner.get_opcodes():
                for k in range(q1 + r1, q1 + r2):
                    if b[k][1] != BREAK:
                        kind[b[k][0]] = "move" if op == "equal" else "add"
                gone = old_text(f1 + p1, f1 + p2)
                if op in ("delete", "replace") and gone:
                    lose(position(q1 + r1), lost_markup(gone, False))
        start, whole = i1, False
        for f1, f2 in blocks(a, i1, i2):
            if (f1, f2) not in moved:
                continue
            gone = old_text(start, f1)
            if gone:
                lose(position(j1), lost_markup(gone, any(a[k][1] == BREAK for k in range(start, f1))))
            down = moved[(f1, f2)][0] > j1
            lose(position(j1), f'<span class="vd-moved-from">{labels["moved_down" if down else "moved_up"]}</span>')
            start = f2
        gone = old_text(start, i2)
        if gone:
            lose(position(j1), lost_markup(gone, any(a[k][1] == BREAK for k in range(start, i2))))
    out, run, run_kind = [], [], [None]

    def close_run():
        text = "".join(run)
        moved_class = " vd-moved" if run_kind[0] == "move" else ""
        out.append(f'<ins class="vd{moved_class}">{text}</ins>' if text.strip() else text)
        run.clear()

    for j, t in enumerate(b_tok):
        if j in lost_at:
            close_run()
            out += lost_at[j]
        if j not in kind:
            close_run()
            out.append(t)
        elif MEDIA.match(t):
            close_run()
            out.append(re.sub(r"^<(\w+)", r'<\1 data-vd-media="added"', t))
        else:
            if run and run_kind[0] != kind[j]:
                close_run()
            run_kind[0] = kind[j]
            run.append(t)
    close_run()
    out += lost_at.get(len(b_tok), [])
    return "".join(out)


def lost_media(tag, data):
    """An old picture or recording as it was, its file carried inside the page since it may no longer exist."""
    if not data:
        return f'<span class="vd-lost-media">{html.escape(MEDIA.match(tag)[2])}</span>'
    kind = mimetypes.guess_type(MEDIA.match(tag)[2])[0] or "application/octet-stream"
    inline = f'data:{kind};base64,{base64.b64encode(data).decode()}'
    return f'<span class="vd-lost-media">{tag.replace(MEDIA.match(tag)[2], inline, 1)}</span>'


SHAPE = re.compile(r"\b([A-Za-z_]\w*)\s*(\[\[.*?\]\]|\[\(.*?\)\]|\(\(.*?\)\)|\[.*?\]|\(.*?\)|\{.*?\})")
ARROW = re.compile(r"(-\.->|-->|==>|---|-\.-|--[ox])")
DIRECTIVE = re.compile(r"^\s*(flowchart|graph|subgraph|end\b|classDef|class |style |linkStyle|direction|%%)")
NODE_STYLES = {
    "vdAdd": "fill:#e6f4ea,stroke:#2b8a3e,stroke-width:3px,color:#1d1d1f",
    "vdDel": "fill:#fde8e8,stroke:#c92a2a,stroke-width:2px,stroke-dasharray:6 4,color:#c92a2a",
    "vdChg": "fill:#fff1e0,stroke:#b8590b,stroke-width:3px,color:#1d1d1f",
}
LINK_ADDED = "stroke:#2b8a3e,stroke-width:3px"
LINK_LOST = "stroke:#c92a2a,stroke-width:2px,stroke-dasharray:6 4"


def nodes(src):
    return {m[1]: m[2] for line in src.splitlines() if not DIRECTIVE.match(line) for m in SHAPE.finditer(line)}


def bare(line):
    """A flowchart line without its node labels, so an arrow is the same arrow when a node it joins is renamed."""
    return SHAPE.sub(lambda m: m[1], line).strip()


def mark_flowchart(old, new):
    """A flowchart source that draws both versions in one: the new one, with the lines the old one had and the new
    one lost added back, and every node and arrow that changed styled. None when the two draw the same."""
    if not re.match(r"\s*(flowchart|graph)\b", new) or not re.match(r"\s*(flowchart|graph)\b", old):
        return None
    before, after = nodes(old), nodes(new)
    new_lines = new.rstrip().splitlines()
    kept = {bare(line) for line in new_lines}
    had = {bare(line) for line in old.splitlines()}
    lost = [SHAPE.sub(lambda m: m[1] if m[1] in after else m[0], line) for line in old.splitlines()
            if line.strip() and bare(line) not in kept and not DIRECTIVE.match(line)]
    groups = {"vdAdd": [n for n in after if n not in before],
              "vdDel": [n for n in before if n not in after],
              "vdChg": [n for n in after if n in before and after[n] != before[n]]}
    links, index = {LINK_ADDED: [], LINK_LOST: []}, 0
    for line in new_lines + lost:
        if DIRECTIVE.match(line):
            continue
        count = len(ARROW.findall(line))
        style = LINK_LOST if line in lost else LINK_ADDED if bare(line) not in had else None
        if style:
            links[style] += range(index, index + count)
        index += count
    if not any(groups.values()) and not any(links.values()):
        return None
    styles = [f"  classDef {name} {css}" for name, css in NODE_STYLES.items()]
    styles += [f"  class {','.join(ids)} {name}" for name, ids in groups.items() if ids]
    styles += [f"  linkStyle {','.join(map(str, ids))} {css}" for css, ids in links.items() if ids]
    return "\n".join(new_lines + lost + styles)


MESSAGE = re.compile(r"^\s*([\w ]+?)\s*(<<-->>|<<->>|-->>|->>|-->|->|--x|-x|--\)|-\))\s*([+-]?)\s*([\w ]+?)\s*:(.*)$")
PARTICIPANT = re.compile(r"^\s*(participant|actor)\s+(\w+)")
ADDED_BG, LOST_BG, CHANGED_BG = "rgba(43,138,62,0.18)", "rgba(201,42,42,0.15)", "rgba(184,89,11,0.18)"


def participants(lines):
    found = []
    for line in lines:
        m = PARTICIPANT.match(line) or MESSAGE.match(line)
        names = [m[2]] if m and m.re is PARTICIPANT else [m[1].strip(), m[4].strip()] if m else []
        found += [n for n in names if n not in found]
    return found


def mark_sequence(old, new, labels):
    """A sequence diagram source that draws both versions in one: new participants in a green box, removed ones in
    a red box, a new message on a green band, a lost one back on a red band and a message whose label changed on
    an orange band with its old label. None when the two draw the same."""
    if not re.match(r"\s*sequenceDiagram\b", old) or not re.match(r"\s*sequenceDiagram\b", new):
        return None
    old_lines, new_lines = old.splitlines(), new.rstrip().splitlines()
    before, after = participants(old_lines), participants(new_lines)
    gone_people = [p for p in before if p not in after]
    new_people = [p for p in after if p not in before]
    declared = {PARTICIPANT.match(x)[2] for x in new_lines if PARTICIPANT.match(x)}
    old_decl = {PARTICIPANT.match(x)[2]: x for x in old_lines if PARTICIPANT.match(x)}
    implicit = [p for p in new_people if p not in declared]
    merged = [new_lines[0]]
    if implicit:
        merged += [f"  box {ADDED_BG} {labels['added']}"] + [f"  participant {p}" for p in implicit] + ["  end"]
    marked = bool(new_people or gone_people)

    def band(colour, line):
        return [f"  rect {colour}", line, "  end"]
    ops = difflib.SequenceMatcher(None, [x.strip() for x in old_lines[1:]], [x.strip() for x in new_lines[1:]],
                                  autojunk=False).get_opcodes()
    for op, i1, i2, j1, j2 in ops:
        if op == "equal":
            merged += new_lines[1 + j1:1 + j2]
            continue
        lost = [x for x in old_lines[1 + i1:1 + i2] if MESSAGE.match(x)]
        for line in new_lines[1 + j1:1 + j2]:
            m, who = MESSAGE.match(line), PARTICIPANT.match(line)
            twin = m and next((x for x in lost if MESSAGE.match(x)[1].strip() == m[1].strip()
                               and MESSAGE.match(x)[4].strip() == m[4].strip()), None)
            if twin:
                lost.remove(twin)
                merged += band(CHANGED_BG, f"{line} ({labels['was']}: {MESSAGE.match(twin)[5].strip()})")
            elif m:
                merged += band(ADDED_BG, line)
            elif who and who[2] in new_people:
                merged += [f"  box {ADDED_BG} {labels['added']}", line, "  end"]
            else:
                merged.append(line)
        for line in lost:
            m = MESSAGE.match(line)
            merged += band(LOST_BG, f"  {m[1].strip()}{m[2]}{m[4].strip()}: ✕ {m[5].strip()}")
        marked = True
    if gone_people:
        first = next((k for k, x in enumerate(merged) if MESSAGE.match(x)), len(merged))
        first -= merged[first - 1].strip().startswith("rect")
        merged[first:first] = ([f"  box {LOST_BG} {labels['removed']}"]
                               + [old_decl.get(p, f"  participant {p}") for p in gone_people] + ["  end"])
    return "\n".join(merged) if marked else None


def mark_diagrams(old_body, new_body, labels=None):
    """new_body with each changed diagram wrapped so that the toggle shows its changes instead: a flowchart or a
    sequence diagram as one marked drawing, whose source waits in a Mermaid script for vdoc.py to draw; any other
    kind as the old and the new drawing side by side. Diagrams are matched by caption, else by their order."""
    labels = labels or LABELS["en"]

    def sources(body):
        found = {}
        for n, figure in enumerate(FIGURE.findall(body)):
            src = MERMAID.search(figure)
            if src:
                found[src[1] or f"#{n}"] = (src[1], src[2].strip(), figure)
        return found
    before, seen = sources(old_body), iter(range(10 ** 6))

    def wrap(m):
        n = next(seen)
        src = MERMAID.search(m[0])
        key = src and (src[1] or f"#{n}")
        if not src or key not in before or before[key][1] == src[2].strip():
            return m[0]
        old_code, old_figure = before[key][1], before[key][2]
        marked = mark_flowchart(old_code, src[2].strip()) or mark_sequence(old_code, src[2].strip(), labels)
        pair = side_by_side(old_figure, m[0], labels)
        was = f'<script type="text/x-mermaid"{src[1]}>\n{marked}\n</script>' if marked else pair
        return (f'<div class="vd-diagram"><div class="vd-now">{m[0]}</div><div class="vd-was">{was}</div>'
                f'<template class="vd-pair-ready">{pair}</template></div>')
    return FIGURE.sub(wrap, new_body)


def side_by_side(old_figure, new_figure, labels):
    return (f'<div class="vd-pair"><div class="vd-before" data-vd="{labels["before"]}">{old_figure}</div>'
            f'<div class="vd-after" data-vd="{labels["after"]}">{new_figure}</div></div>')


STYLE = """<style id="vd-style">
del.vd, .vd-diagram .vd-was, .vd-moved-from { display: none; }
ins.vd { text-decoration: none; }
:root.vd-on ins.vd { background: var(--ok-soft); color: var(--ok); box-shadow: inset 0 -1px var(--ok); border-radius: 3px; }
:root.vd-on del.vd-block { display: block; margin: .4em 0; padding: .2em .4em; }
:root.vd-on del.vd { display: inline; background: var(--bad-soft); color: var(--bad); text-decoration: line-through; border-radius: 3px; margin-right: .25em; }
:root.vd-on ins.vd-moved { background: var(--note-soft); color: var(--note); box-shadow: inset 0 -1px var(--note); }
:root.vd-on .vd-moved-from { display: inline-block; font-size: .78rem; font-weight: 600; color: var(--note); background: var(--note-soft); border-radius: 99px; padding: 0 .6em; margin: 0 .3em; }
:root.vd-on [data-vd-media] { outline: 3px solid var(--ok); outline-offset: 4px; }
:root.vd-on del.vd .vd-lost-media img, :root.vd-on del.vd .vd-lost-media video { outline: 2px dashed var(--bad); outline-offset: 4px; opacity: .75; }
:root.vd-on .vd-diagram:has(.vd-was) .vd-now { display: none; }
.vd-pair { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 16px; }
.vd-pair > div { position: relative; padding-top: 1.4em; }
.vd-pair > div::before { content: attr(data-vd); position: absolute; top: 0; left: 0; font: 600 .75rem var(--sans); border-radius: 99px; padding: 0 .6em; }
.vd-before::before { background: var(--bad-soft); color: var(--bad); }
.vd-after::before { background: var(--ok-soft); color: var(--ok); }
@media (max-width: 760px) { .vd-pair { grid-template-columns: minmax(0, 1fr); } }
:root.vd-on .vd-diagram .vd-was { display: block; }
:root.vd-on .vd-diagram { outline: 2px solid var(--warn); outline-offset: 6px; border-radius: 8px; }
.vd-toggle { position: fixed; top: 14px; right: 18px; z-index: 40; display: inline-flex; gap: .5em; align-items: center;
  font: 600 .88rem var(--sans); border: 1px solid var(--line); background: var(--paper); color: var(--ink);
  border-radius: 99px; padding: .3em .4em .3em 1em; box-shadow: var(--shadow); }
.vd-toggle button { font: inherit; border: 0; background: none; color: inherit; cursor: pointer; padding: .2em .3em; }
.vd-toggle .n { background: var(--accent-soft); color: var(--accent); border-radius: 99px; padding: 0 .55em; font-size: .8rem; }
.vd-toggle .walk { display: none; border-left: 1px solid var(--line); padding-left: .3em; }
.vd-toggle .walk button { min-width: 2.4em; min-height: 2.2em; }
:root.vd-on .vd-at { outline: 3px solid var(--accent); outline-offset: 3px; border-radius: 3px; }
:root.vd-on .vd-toggle { border-color: var(--accent); color: var(--accent); }
:root.vd-on .vd-toggle .walk { display: inline-flex; }
@media print { .vd-toggle { display: none; } }
</style>"""

SCRIPT = """<script id="vd-script">
{
const root = document.documentElement;
const marks = [...document.querySelectorAll("main ins.vd:not(.vd-moved), main del.vd:not(:has(+ ins.vd)), main .vd-diagram, main .vd-moved-from, main [data-vd-media]")];
const bar = document.createElement("div");
bar.className = "vd-toggle";
bar.innerHTML = '<button type="button" class="on">LABEL <span class="n">COUNT</span></button><span class="walk"><button type="button" class="earlier" title="EARLIER" aria-label="EARLIER">↑</button><button type="button" class="next" title="NEXT" aria-label="NEXT">↓</button></span>';
document.body.append(bar);
let at = -1;
const opened = [];
const reveal = mark => {
  for (let d = mark.closest("details"); d; d = d.parentElement.closest("details")) if (!d.open) { d.open = true; opened.push(d); }
};
bar.querySelector(".on").onclick = () => {
  if (root.classList.toggle("vd-on")) marks.forEach(reveal);
  else {
    opened.splice(0).forEach(d => { d.open = false; });
    marks[at]?.classList.remove("vd-at");
    at = -1;
    bar.querySelector(".n").textContent = total;
  }
};
const seen = mark => mark.getClientRects().length > 0;
const total = bar.querySelector(".n").textContent;
const walk = step => {
  const last = marks[at];
  marks.forEach(reveal);
  for (let tried = 0; tried < marks.length; tried++) {
    at = at < 0 && step < 0 ? marks.length - 1 : (at + step + marks.length) % marks.length;
    if (seen(marks[at])) break;
  }
  last?.classList.remove("vd-at");
  marks[at].classList.add("vd-at");
  bar.querySelector(".n").textContent = `${at + 1} / ${marks.length}`;
  marks[at].scrollIntoView({ block: "center", behavior: "smooth" });
};
bar.querySelector(".next").onclick = () => walk(1);
bar.querySelector(".earlier").onclick = () => walk(-1);
}
</script>"""


def count(body):
    """The number of changes the reader can step through: a lost-and-added pair counts once."""
    return len(re.findall(r'<del class="vd[^>]*>(?:(?!</del>).)*</del>(?!<ins class="vd")|<ins class="vd"|vd-diagram"'
                          r'|vd-moved-from"|data-vd-media=', body, re.S))


def marked_page(old_page, new_page, label, media=lambda side, src: None):
    """new_page with what changed against old_page marked and the toggle that shows it, or None when the text and
    the diagrams a reader sees are the same."""
    old, new = CONTENT.search(old_page), CONTENT.search(new_page)
    if not old or not new:
        return None
    lang = (re.search(r'data-lang="(\w\w)', new_page) or re.search(r'<html[^>]*lang="(\w\w)', new_page) or [None, "en"])[1]
    words_ = LABELS.get(lang, LABELS["en"])
    body = mark_text(old[2], mark_diagrams(old[2], new[2], words_), media, words_)
    n = count(body)
    if not n:
        return None
    title = words_["against"].format(base=label) if label else words_["previous"]
    ui = SCRIPT.replace("LABEL", html.escape(title)).replace("COUNT", str(n)).replace("EARLIER", words_["earlier"]).replace("NEXT", words_["next"])
    page = new_page[:new.start(2)] + body + new_page[new.end(2):]
    return page.replace("</head>", STYLE + "\n</head>", 1).replace("</body>", ui + "\n</body>", 1)
