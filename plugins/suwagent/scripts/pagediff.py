"""What changed in a suwagent page against the repository's base branch, marked in a copy of the page for publishing.

Only the text a reader reads is compared: a block that only changed its look (a list turned into two columns, a
sentence moved into a card) is not marked. A Mermaid diagram is compared by its source, so its own new nodes and
arrows are drawn green and the removed ones red. Standard library only, like vdoc.py."""

import difflib
import html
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
    "en": {"against": "Changes against {base}", "previous": "Changes against the previous version", "next": "Next change"},
    "pl": {"against": "Zmiany względem {base}", "previous": "Zmiany względem poprzedniej wersji", "next": "Następna zmiana"},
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
    """(text of the page in the base, its name for the reader as "main" or None for the previous version), or None
    when there is nothing to compare: not in git, no base branch, or a page the base never had."""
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
        return old, branch.removeprefix("origin/")
    last = git(cwd, "log", "-1", "--format=%H", fork, "--", f":(top){rel}")
    previous = last and git(cwd, "show", f"{last}~1:{rel}")
    return (previous, None) if previous else None


def read_tokens(body):
    """The body as tokens; a stretch nobody reads as text (a drawing, a script, a comment) is one tag-like token."""
    out, pos = [], 0
    for m in UNREAD.finditer(body):
        out += TOKEN.findall(body[pos:m.start()])
        out.append("<" + m.group(0)[1:])
        pos = m.end()
    return out + TOKEN.findall(body[pos:])


def words(tokens):
    """(index into tokens, comparable word) of each word, with one BREAK where a block starts or ends, so that two
    blocks never share a run of words but a change of the block's tags alone changes nothing."""
    out = []
    for i, t in enumerate(tokens):
        if t.startswith("<"):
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


def changes(a, b):
    """Opcodes of the word lists, with a change split by a few equal words joined into one."""
    out = []
    raw = difflib.SequenceMatcher(None, [w for _, w in a], [w for _, w in b], autojunk=False).get_opcodes()
    for op in slid(raw, a, b):
        gap = op[0] == "equal" and op[2] - op[1] <= SMALL_GAP and BREAK not in [w for _, w in a[op[1]:op[2]]]
        if out and out[-1][0] != "equal" and (op[0] != "equal" or gap):
            p = out.pop()
            out.append(("replace", p[1], op[2], p[3], op[4]))
        else:
            out.append(op)
    return [op for op in out if op[0] != "equal"]


def lost_markup(text, whole_block):
    return f'<del class="vd vd-block">{text}</del>' if whole_block else f'<del class="vd">{text}</del>'


def mark_text(old_body, new_body):
    """new_body with the words it added in <ins> and the words it lost in <del> where they stood."""
    a_tok, b_tok = read_tokens(old_body), read_tokens(new_body)
    a, b = words(a_tok), words(b_tok)
    added, lost_at = set(), {}
    for _, i1, i2, j1, j2 in changes(a, b):
        added.update(b[k][0] for k in range(j1, j2) if b[k][1] != BREAK)
        lost = "".join(a_tok[a[k][0]] if a[k][1] != BREAK else " " for k in range(i1, i2)).strip()
        if lost:
            at = b[j1][0] if j1 < len(b) else len(b_tok)
            whole = any(a[k][1] == BREAK for k in range(i1, i2))
            lost_at[at] = (lost_at.get(at, ("", False))[0] + lost, whole)
    out, run = [], []

    def close_run():
        out.append(f'<ins class="vd">{"".join(run)}</ins>' if "".join(run).strip() else "".join(run))
        run.clear()

    for j, t in enumerate(b_tok):
        if j in lost_at:
            close_run()
            out.append(lost_markup(*lost_at[j]))
        if j in added:
            run.append(t)
        else:
            close_run()
            out.append(t)
    close_run()
    if len(b_tok) in lost_at:
        out.append(lost_markup(*lost_at[len(b_tok)]))
    return "".join(out)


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


def mark_diagrams(old_body, new_body):
    """new_body with each diagram whose flowchart changed wrapped so the toggle shows the marked drawing instead;
    the marked source waits in a Mermaid script for vdoc.py to draw. A diagram is matched by its caption."""
    before = {}
    for figure in FIGURE.findall(old_body):
        src = MERMAID.search(figure)
        if src:
            before[src[1]] = src[2].strip()

    def wrap(m):
        src = MERMAID.search(m[0])
        marked = src and src[1] in before and before[src[1]] != src[2].strip() and mark_flowchart(before[src[1]], src[2].strip())
        if not marked:
            return m[0]
        return (f'<div class="vd-diagram"><div class="vd-now">{m[0]}</div>'
                f'<div class="vd-was"><script type="text/x-mermaid"{src[1]}>\n{marked}\n</script></div></div>')
    return FIGURE.sub(wrap, new_body)


STYLE = """<style id="vd-style">
del.vd, .vd-diagram .vd-was { display: none; }
ins.vd { text-decoration: none; }
:root.vd-on ins.vd { background: var(--ok-soft); color: var(--ok); box-shadow: inset 0 -1px var(--ok); border-radius: 3px; }
:root.vd-on del.vd-block { display: block; margin: .4em 0; padding: .2em .4em; }
:root.vd-on del.vd { display: inline; background: var(--bad-soft); color: var(--bad); text-decoration: line-through; border-radius: 3px; margin-right: .25em; }
:root.vd-on .vd-diagram:has(.vd-was) .vd-now { display: none; }
:root.vd-on .vd-diagram .vd-was { display: block; }
:root.vd-on .vd-diagram { outline: 2px solid var(--warn); outline-offset: 6px; border-radius: 8px; }
.vd-toggle { position: fixed; top: 14px; right: 18px; z-index: 40; display: inline-flex; gap: .5em; align-items: center;
  font: 600 .88rem var(--sans); border: 1px solid var(--line); background: var(--paper); color: var(--ink);
  border-radius: 99px; padding: .3em .4em .3em 1em; box-shadow: var(--shadow); }
.vd-toggle button { font: inherit; border: 0; background: none; color: inherit; cursor: pointer; padding: .2em .3em; }
.vd-toggle .n { background: var(--accent-soft); color: var(--accent); border-radius: 99px; padding: 0 .55em; font-size: .8rem; }
.vd-toggle .next { display: none; border-left: 1px solid var(--line); padding-left: .6em; }
:root.vd-on .vd-toggle { border-color: var(--accent); color: var(--accent); }
:root.vd-on .vd-toggle .next { display: inline; }
@media print { .vd-toggle { display: none; } }
</style>"""

SCRIPT = """<script id="vd-script">
{
const root = document.documentElement;
const marks = [...document.querySelectorAll("main ins.vd, main del.vd:not(:has(+ ins.vd)), main .vd-diagram")];
const bar = document.createElement("div");
bar.className = "vd-toggle";
bar.innerHTML = '<button type="button" class="on">LABEL <span class="n">COUNT</span></button><button type="button" class="next" title="NEXT">↓</button>';
document.body.append(bar);
let at = -1;
bar.querySelector(".on").onclick = () => root.classList.toggle("vd-on");
bar.querySelector(".next").onclick = () => {
  at = (at + 1) % marks.length;
  marks[at].scrollIntoView({ block: "center", behavior: "smooth" });
};
}
</script>"""


def count(body):
    return len(re.findall(r'<del class="vd[^>]*>.*?</del>(?!<ins class="vd")|<ins class="vd"|vd-diagram"', body, re.S))


def marked_page(old_page, new_page, label):
    """new_page with what changed against old_page marked and the toggle that shows it, or None when the text and
    the diagrams a reader sees are the same."""
    old, new = CONTENT.search(old_page), CONTENT.search(new_page)
    if not old or not new:
        return None
    body = mark_text(old[2], mark_diagrams(old[2], new[2]))
    n = count(body)
    if not n:
        return None
    lang = (re.search(r'data-lang="(\w\w)', new_page) or re.search(r'<html[^>]*lang="(\w\w)', new_page) or [None, "en"])[1]
    words_ = LABELS.get(lang, LABELS["en"])
    title = words_["against"].format(base=label) if label else words_["previous"]
    ui = SCRIPT.replace("LABEL", html.escape(title)).replace("COUNT", str(n)).replace("NEXT", words_["next"])
    page = new_page[:new.start(2)] + body + new_page[new.end(2):]
    return page.replace("</head>", STYLE + "\n</head>", 1).replace("</body>", ui + "\n</body>", 1)
