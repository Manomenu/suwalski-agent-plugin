#!/usr/bin/env python3
"""Helper for suwagent visual documents (visual-spec, visual-plan, visual-recap, pr-proof, analysis) and boards.

    vdoc.py new KIND SLUG --title T [--lang pl]   create docs/visual/KIND/<date>-SLUG.html from the template
                                                  (KIND board: docs/visual/board/SLUG.html, a page of picture panels;
                                                  a kind with shared/kinds/KIND.html starts from that skeleton)
    vdoc.py check PATH                            report problems that would break the page, its layout in a
                                                  headless browser included (with every <details> and popover open)
                                                  (one shared browser, which quits after a minute unused);
                                                  a page that changed against the base branch also gets a copy
                                                  to publish, with the changes marked (pagediff.py)
    vdoc.py open PATH                             open the local page in the default browser
    vdoc.py links PATH                            the page's published artifact URL and its sibling documents
    vdoc.py register PATH URL                     record the published artifact in KIND/claude-artifacts.md
    vdoc.py refresh PATH                          give an older page the current template's CSS and JS, content kept
    vdoc.py ids SPEC [--feature F]                give each acceptance criterion of a spec its id AC-F-<n>, never reused
    vdoc.py criteria --config criteria.json [ID]  trace each criterion of a project's specs to the guardrails naming its id
    vdoc.py crop IN.png OUT.png "X Y W H"   keep one part of a picture, for notes that stay readable
    vdoc.py shot URL|PATH OUT.png [--size WxH]    screenshot a page with an installed headless browser
         [--only ID] [--theme T] [--scale N] [--crop]   one section of a suwagent page, themed, sharp, trimmed
    vdoc.py render PATH [OUTDIR] [--picture]      every <section id> of a page as <id>-light.png and <id>-dark.png
    vdoc.py diagrams PATH                         draw the page's Mermaid sources into it as SVG, light and dark
    vdoc.py annotate PAGE.html NOTES.json [--lang pl]   put notes with arrows, which the reader turns on and off, on a
                                                  clickable prototype; run again, it replaces them

Standard library only, so it runs wherever python3 does.
"""

import argparse
import datetime
import getpass
import hashlib
import html
import http.server
import json
import mimetypes
import os
import queue
import re
import shutil
import struct
import subprocess
import tempfile
import sys
import textwrap
import time
import threading
import urllib.parse
import urllib.request
import webbrowser
import zlib
from array import array
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pagediff  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "shared" / "template.html"
ANNOTATE = TEMPLATE.parent / "annotate.js"
SKELETONS = TEMPLATE.parent / "kinds"  # <kind>.html: the content a new page of that kind starts from
KINDS = ("spec", "plan", "recap", "proof", "prototype", "roadmap", "analysis")
LABELS = {"proof": "PR proof"}  # nav link text where capitalize() would read wrong
BOARD = "board"
REGISTRY = "claude-artifacts.md"
CONTENT_RE = re.compile(r"(<!-- CONTENT START -->)(.*?)(<!-- CONTENT END -->)", re.S)
RAW_RE = re.compile(r'<script type="text/x-(code|mermaid)"([^>]*)>(.*?)</script>', re.S)
ATTR_RE = re.compile(r'([\w-]+)=(?:"([^"]*)"|\'([^\']*)\')')
ROW_RE = re.compile(r"^\| (?P<title>.*?) \| \[(?P<file>[^\]]+)\]\([^)]*\) \| <?(?P<url>https://[^ >|]+)>? \| (?P<date>[^|]*?) \|$")
ARTIFACT_URL_RE = re.compile(r"^https://claude\.ai/(?:code/)?artifact/[\w-]+$")
IMG_RE = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"')
# A criterion's id, AC-<feature>-<n>: guardrails (tests, lint rules) name it, so code and spec stay traceable.
AC_RE = re.compile(r"\bAC-[a-z][a-z0-9]*(?:-[a-z][a-z0-9]*)*-\d+\b")
ACCEPTANCE_RE = re.compile(r'(<section\b[^>]*data-role="acceptance"[^>]*>)(.*?)(</section>)', re.S)
LI_RE = re.compile(r"(<li\b[^>]*>)(.*?)(</li>)", re.S)
CHROMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "microsoft-edge", "msedge",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
           "/Applications/Chromium.app/Contents/MacOS/Chromium",
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
           r"C:\Program Files\Google\Chrome\Application\chrome.exe",
           r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
FIREFOXES = ("firefox", "/Applications/Firefox.app/Contents/MacOS/firefox", r"C:\Program Files\Mozilla Firefox\firefox.exe")

# Sections each kind is expected to have, matched against <section data-role="...">.
EXPECTED = {
    "spec": ["goal", "acceptance"],
    "plan": ["goal", "approach", "choices"],
    "recap": ["goal", "done", "decided", "remaining"],
    "proof": ["situation", "task", "action", "result", "remaining"],
    "prototype": ["goal", "variants", "pick"],
    "roadmap": ["goal", "road"],
    "analysis": ["verdict", "goal"],
}
REQUIRED = {"proof": ("situation", "task", "action", "result", "remaining"),
            "recap": ("goal", "done", "decided", "remaining"), "plan": ("goal", "approach", "choices"),
            "prototype": ("goal", "variants", "pick"), "roadmap": ("goal", "road"),
            "analysis": ("verdict", "goal")}
# Every page but the proof and the analysis (its verdict comes first) opens with its goal and the facts (rules/goal-first.md). A proof page is one story in
# STAR order, light enough to read in a minute; a recap judges the goal, then answers what is done, what was decided
# without the owner and what is left for them, with how things connect between the middle two when they do.
ORDER = {"proof": REQUIRED["proof"], "recap": ("goal", "done", "links", "decided", "remaining"),
         "plan": ("goal", "approach", "choices", "open"),
         "prototype": REQUIRED["prototype"], "roadmap": ("goal", "road", "open"),
         "analysis": ("verdict", "goal", "assumptions", "algorithm", "compare", "analogy", "open")}
# An analysis takes one path: the idea derived through The Algorithm, or a known solution judged against the goals.
DERIVED, COPIED = ("assumptions", "algorithm", "compare"), ("analogy",)
# A roadmap is the goals only, in a fixed order: the reached ones, the one we are at, the next, and the rest unordered.
ROAD_STATES = ("done", "now", "next", "later")
ROAD_ITEM_RE = re.compile(r'<li\b[^>]*\bclass="(done|now|next|later)"')
FIXED_RE = re.compile(r'<ul\b[^>]*\bclass="[^"]*\b(?:leads|checks)\b')
# A prototype shows a few real looks of one screen side by side for the owner to pick from: fewer is no choice, more is
# no longer looked at.
VARIANTS = (3, 5)
VARIANT_RE = re.compile(r'<figure\b[^>]*\bclass="[^"]*\bvariant\b[^"]*"[^>]*>(.*?)</figure>', re.S)
# What a screenshot shows is explained on it (rules/show-it.md): a picture without notes says why it has none.
NOTED_KINDS = ("proof", "prototype", "recap", "plan", "analysis")
FIGURE_RE = re.compile(r"<figure\b([^>]*)>(.*?)</figure>", re.S)
PICTURE_RE = re.compile(r"<img\b[^>]*>")
NOTES, NOTE_WORDS = (1, 6), 12
# A phone shows a picture 368 px wide; a line of text there is readable from about 14 px, and sharp from about 600 pixels across.
PHONE_WIDTH, READABLE, SHARP = 368, 14, 600
PROOF_LIMITS = {"items": 3, "words": 60, "sentences": 2, "page_words": 250}
# Evidence is looked at, not read, so the light rule does not count it: tables, steps lists, figures (media pairs, shots).
EVIDENCE_RE = re.compile(r'<table\b.*?</table>|<ol\b[^>]*\bclass="[^"]*\bsteps\b[^"]*"[^>]*>.*?</ol>|<figure\b.*?</figure>', re.S)
HAS_EVIDENCE_RE = re.compile(r'<table\b|<figure\b|<img\b|<video\b|<ol\b[^>]*\bclass="[^"]*\bsteps\b|class="[^"]*\b(?:media-pair|shot)\b')
SENTENCE_END_RE = re.compile(r'(?<=[.!?…])\s+(?=[A-ZĄĆĘŁŃÓŚŹŻ„"(])')
SECTION_RE = re.compile(r"<section\b([^>]*)>(.*?)</section>", re.S)
FILE_NAME_RE = re.compile(r"(?<![\w@/])(?:[\w.-]+/)*[\w-]+\.(?:cs|csproj|sln|razor|tsx?|jsx?|mjs|cjs|vue|py|go|rs|java|kt|rb|php"
                          r"|sql|sh|ps1|json|ya?ml|toml|ini|env|md|html|css|scss|xml|lock)\b")
SOURCE_RE = re.compile(r'<(?:video|source)\b[^>]*\bsrc="([^"]+)"')
MEDIA_FOLDERS = ("img/", "media/")
VIDEO_SUFFIXES = (".webm", ".mp4", ".mov", ".mkv")
STILL_AFTER_S = 1.0


def attrs(raw):
    return {m[1]: html.unescape(m[2] if m[2] is not None else m[3]) for m in ATTR_RE.finditer(raw)}


def kind_of(path):
    """The document kind is the name of the folder it sits in: docs/visual/<kind>/<file>.html."""
    kind = path.resolve().parent.name
    if kind not in KINDS:
        sys.exit(f"{path} is not in a docs/visual/<{'|'.join(KINDS)}>/ folder")
    return kind


def read_registry(folder):
    """Rows of folder/claude-artifacts.md as {file: {title, url, date}}, in file order."""
    reg = folder / REGISTRY
    rows = {}
    if reg.exists():
        for line in reg.read_text(encoding="utf-8").splitlines():
            m = ROW_RE.match(line.strip())
            if m:
                rows[m["file"]] = {"title": m["title"], "url": m["url"], "date": m["date"].strip()}
    return rows


def write_registry(folder, rows):
    kind = folder.name
    lines = [
        f"# Claude artifacts: {kind}",
        "",
        f"Published claude.ai artifact of each {kind} document in this folder. The local `.html` file is the",
        "source; the artifact is its published copy. Maintained by `vdoc.py register`, so edit with care.",
        "",
        "| Document | File | Artifact | Updated |",
        "| :- | :- | :- | :- |",
    ]
    for file, r in sorted(rows.items()):
        title = r["title"].replace("|", "\\|")
        lines.append(f"| {title} | [{file}]({file}) | <{r['url']}> | {r['date']} |")
    (folder / REGISTRY).write_text("\n".join(lines) + "\n", encoding="utf-8")


def cmd_new(a):
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", a.slug):
        sys.exit("SLUG must be kebab-case, such as export-csv")
    root = Path(a.root)
    # A document of another kind for the same work keeps its date, so siblings share one file name.
    existing = [] if a.kind == BOARD else sorted(root.glob(f"*/????-??-??-{a.slug}.html"))
    date = existing[0].name[:10] if existing else (a.date or datetime.date.today().isoformat())
    # A board is a living source that is rendered again whenever it changes, so it has no date.
    dest = root / a.kind / (f"{a.slug}.html" if a.kind == BOARD else f"{date}-{a.slug}.html")
    if dest.exists() and not a.force:
        sys.exit(f"{dest} already exists; edit it, or pass --force to start over")
    text = TEMPLATE.read_text(encoding="utf-8")
    text = text.replace("<title>TITLE</title>", f"<title>{html.escape(a.title)}</title>", 1)
    source = html.escape(dest.as_posix())
    text = text.replace('<html lang="en" data-lang="en" data-kind="plan" data-source="">',
                        f'<html lang="{a.lang}" data-lang="{a.lang}" data-kind="{a.kind}" data-source="{source}">', 1)
    skeleton = SKELETONS / f"{a.kind}.html"
    if skeleton.is_file():
        body = skeleton.read_text(encoding="utf-8").strip().replace("YYYY-MM-DD", date)
        text = text.replace("<!-- CONTENT START -->\n\n", f"<!-- CONTENT START -->\n{body}\n", 1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    print(f"created {dest}")
    if a.kind == BOARD:
        print("next: put one <section id=\"…\"> per picture between <!-- CONTENT START --> and <!-- CONTENT END -->,"
              " then `vdoc.py render` it")
        return
    if skeleton.is_file():
        print(f"next: replace the placeholders of the {a.kind} skeleton between <!-- CONTENT START --> and <!-- CONTENT END -->;"
              " its comments name the blocks that fit each part")
    else:
        print("next: replace the empty line between <!-- CONTENT START --> and <!-- CONTENT END --> with the document body")
    if existing:
        print("siblings for the header nav: run `vdoc.py links` on the new file")


def cmd_refresh(a):
    """Swap the page's frame (CSS, JS) for the current template's, keeping its <html> tag, title and content."""
    path = Path(a.path)
    old = path.read_text(encoding="utf-8")
    content = CONTENT_RE.search(old)
    if not content:
        sys.exit(f"{path}: CONTENT START/END markers are missing, so the content can't be told from the frame")
    text = TEMPLATE.read_text(encoding="utf-8")
    for pattern in (r"<html\b[^>]*>", r"<title>.*?</title>"):
        text = re.sub(pattern, lambda m: re.search(pattern, old, re.S)[0], text, count=1, flags=re.S)
    text = CONTENT_RE.sub(lambda m: content[0], text, count=1)
    path.write_text(text, encoding="utf-8")
    print(f"refreshed {path} from {TEMPLATE.name}" + ("" if text != old else " (already current)"))


def criteria(text):
    """The <li> items of a spec's acceptance section, as (opening tag, inner HTML) pairs; None without the section."""
    m = ACCEPTANCE_RE.search(text)
    return None if not m else [(li[1], li[2]) for li in LI_RE.finditer(m[2])]


def plain(inner, limit=60):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", inner)).strip()[:limit]


def used_ids(folder, feature):
    """Every number of AC-<feature>-<n> in the specs of the folder, and in their git history: a dropped criterion keeps its id."""
    pattern = re.compile(rf"\bAC-{re.escape(feature)}-(\d+)\b")
    found = set()
    for spec in folder.glob("*.html"):
        found |= {int(n) for n in pattern.findall(spec.read_text(encoding="utf-8"))}
    try:
        log = subprocess.run(["git", "log", "--all", "-p", "--", "."], cwd=folder, capture_output=True,
                             text=True, encoding="utf-8", errors="replace", check=False).stdout
        found |= {int(n) for n in pattern.findall(log)}
    except OSError:
        pass
    return found


def cmd_ids(a):
    path = Path(a.path)
    text = path.read_text(encoding="utf-8")
    feature = a.feature or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z][a-z0-9]*)*", feature):
        sys.exit(f'"{feature}" cannot be the feature of an id: pass --feature with kebab-case words starting with a letter')
    if criteria(text) is None:
        sys.exit('no <section data-role="acceptance">: write the criteria as <li> items of it first')
    taken = used_ids(path.parent, feature)
    assigned = []

    def number(li):
        if AC_RE.search(li[2]):
            return li[0]
        n = max(taken, default=0) + 1
        taken.add(n)
        assigned.append(f"AC-{feature}-{n}  {plain(li[2])}")
        return f"{li[1]}<code>AC-{feature}-{n}</code> {li[2].lstrip()}{li[3]}"

    section = ACCEPTANCE_RE.search(text)
    text = text[:section.start(2)] + LI_RE.sub(number, section[2]) + text[section.end(2):]
    path.write_text(text, encoding="utf-8")
    print("\n".join(assigned) if assigned else "every criterion already has its id")


def spec_problems(path, text):
    """Errors in a spec's criteria: each has exactly one id, and no other spec of the folder defines it."""
    items = criteria(text)
    if items is None:
        return []
    errors, mine = [], []
    for _, inner in items:
        ids = list(dict.fromkeys(AC_RE.findall(inner)))
        if not ids:
            errors.append(f'criterion without an id: "{plain(inner)}"; run `vdoc.py ids {path.as_posix()}`')
        elif len(ids) > 1:
            errors.append(f'one criterion has several ids ({" ".join(ids)}): "{plain(inner)}"; split it, one criterion per id')
        else:
            mine.append(ids[0])
    for dup in sorted({i for i in mine if mine.count(i) > 1}):
        errors.append(f"{dup} is defined twice in this spec; an id names one criterion: run `vdoc.py ids` after removing one")
    for other in sorted(path.parent.glob("*.html")):
        if other.resolve() == path.resolve():
            continue
        theirs = {AC_RE.search(inner)[0] for _, inner in (criteria(other.read_text(encoding="utf-8")) or []) if AC_RE.search(inner)}
        for dup in sorted(set(mine) & theirs):
            errors.append(f"{dup} is also defined in {other.name}; give this criterion a new id: remove it and run `vdoc.py ids`")
    return errors


def glob_re(pattern):
    """A path glob as a regex: ** spans folders, * and ? stay inside one (PurePath.full_match needs Python 3.13)."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        else:
            out += {"*": "[^/]*", "?": "[^/]"}.get(pattern[i], re.escape(pattern[i]))
            i += 1
    return re.compile(out + r"\Z")


def cmd_criteria(a):
    """Every criterion of the specs is named by a guardrail of a kind the project's config lists, and nothing else names an id."""
    root = Path(a.root).resolve()
    config = json.loads((root / a.config).read_text(encoding="utf-8"))
    specs = config["specs"].rstrip("/") + "/"
    prose = [glob_re(g) for g in config.get("prose", [])]
    kinds = [(k["kind"], [glob_re(g) for g in k["paths"]]) for k in config["kinds"]]
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=root,
                            capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    paths = sorted(p for p in listed if p and (root / p).is_file())

    def read(path):
        data = (root / path).read_bytes()
        return None if b"\0" in data else data.decode("utf-8", errors="replace")

    problems, definitions, seen = [], {}, set()
    spec_paths = [p for p in paths if p.startswith(specs) and p.endswith(".html")]
    for path in spec_paths:
        items = criteria(read(path) or "")
        if items is None:
            problems.append(f'{path}: no acceptance section — add <section data-role="acceptance"> with one <li> per criterion,'
                            " each starting with its id AC-<feature>-<n>.")
            continue
        if not items:
            problems.append(f"{path}: the acceptance section has no criteria — add one <li> per criterion, each starting with its id.")
        for _, inner in items:
            ids = list(dict.fromkeys(AC_RE.findall(inner)))
            if not ids:
                problems.append(f'{path}: a criterion without an id: "{plain(inner)}" — start it with the next free'
                                " AC-<feature>-<n> (vdoc.py ids).")
            elif len(ids) > 1:
                problems.append(f'{path}: one criterion has several ids ({" ".join(ids)}): "{plain(inner)}" — split it,'
                                " one criterion per id.")
                seen |= set(ids)
            else:
                definitions.setdefault(ids[0], []).append(path)
    for cid, where in sorted(definitions.items()):
        if len(where) > 1:
            problems.append(f"{cid} is defined twice ({','.join(sorted(set(where)))}) — an id names one criterion for good:"
                            " give the newer one the next free number.")
    for path in spec_paths:
        for number, line in enumerate((read(path) or "").splitlines(), 1):
            for cid in dict.fromkeys(AC_RE.findall(line)):
                if cid not in definitions and cid not in seen:
                    problems.append(f"{path}:{number}: mentions {cid}, which no acceptance section defines — define it there"
                                    " or remove the mention.")

    trace = []
    for path in paths:
        if path.startswith(specs) or any(g.match(path) for g in prose):
            continue
        text = read(path)
        if text is None or not AC_RE.search(text):
            continue
        kind = next((name for name, globs in kinds if any(g.match(path) for g in globs)), None)
        for number, line in enumerate(text.splitlines(), 1):
            for cid in dict.fromkeys(AC_RE.findall(line)):
                if kind is None:
                    problems.append(f"{cid} at {path}:{number}: not a guardrail — nothing the gate runs reads this file. Move"
                                    f" the id to the test, lint rule or config that proves the criterion (kinds: {a.config}).")
                elif cid not in definitions:
                    problems.append(f"{cid} at {path}:{number}: no spec defines this criterion — restore it in the spec, or"
                                    " delete or rename the guardrail's id.")
                else:
                    trace.append((cid, kind, path, number))
    guarded = {t[0] for t in trace}
    for cid in sorted(definitions):
        if cid not in guarded:
            problems.append(f"{cid}: no guardrail — name the id in a test, lint rule or config that fails when the criterion"
                            " breaks. If no automated check can prove it, ask the owner whether it becomes plain description"
                            " in the spec or leaves the spec.")
    if a.id:
        trace = [t for t in trace if t[0] == a.id]
        problems = [p for p in problems if p.startswith((f"{a.id} ", f"{a.id}:"))]
    for cid, kind, path, number in sorted(trace):
        print(f"{cid:<16} {kind:<28} {path}:{number}")
    for problem in problems:
        print(problem, file=sys.stderr)
    sys.exit(1 if problems else 0)


def words(html_text):
    """The visible words of an HTML fragment."""
    text = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", html_text, flags=re.S)
    return len(re.sub(r"<[^>]+>", " ", html.unescape(text)).split())


def order_problems(kind, roles):
    """An error when the required parts of a kind are all there but not in its order (an optional part in its place)."""
    order, required = ORDER[kind], REQUIRED[kind]
    known = [r for r in roles if r in order]
    if all(r in roles for r in required) and known != [r for r in order if r in known]:
        wanted = ", ".join(r if r in required else f"{r} (optional)" for r in order)
        return [f"a {kind} page's sections come in this order: {wanted} (found: {', '.join(known)})"]
    return []


def proof_problems(body):
    """(errors, warnings) of a proof page: no verdict section, no <details>, and short enough to read in a minute."""
    found = [(attrs(m[1]).get("data-role"), m[2]) for m in SECTION_RE.finditer(body)]
    roles = [r for r, _ in found]
    errors, warns = [], []
    if "verdict" in roles:
        errors.append('a proof page has no <section data-role="verdict">: the state marks go in the header, under the title,'
                      " and the story starts with the situation")
    if re.search(r"<details\b", body):
        errors.append("a proof page has no <details>: every section is visible, and the reader asks for more in the conversation")
    lim = PROOF_LIMITS
    for role, inner in found:
        prose = EVIDENCE_RE.sub(" ", inner)
        if role == "result" and not HAS_EVIDENCE_RE.search(inner):
            warns.append('<section data-role="result"> has no evidence: show a media-pair (screenshots or video, before and after),'
                         " a figure, a steps list or a table")
        items = len(re.findall(r"<li\b", prose))
        if items > lim["items"] and role != "task":
            warns.append(f'<section data-role="{role}"> has {items} list items outside its evidence (max {lim["items"]}): keep the ones that matter')
        for para in re.findall(r"<p\b[^>]*>(.*?)</p>", prose, re.S):
            n = len([s for s in SENTENCE_END_RE.split(re.sub(r"<[^>]+>", "", html.unescape(para)).strip()) if s.strip()])
            if n > lim["sentences"]:
                warns.append(f'<section data-role="{role}"> has a paragraph of {n} sentences (max {lim["sentences"]}): cut it to 1-2 short sentences')
        if role != "result" and words(prose) > lim["words"]:
            warns.append(f'<section data-role="{role}"> has {words(prose)} words of prose (max {lim["words"]}): cut it to 1-3 short sentences')
    errors += file_name_problems(body)
    outside = EVIDENCE_RE.sub(" ", re.sub(r"<header\b.*?</header>", " ", body, flags=re.S))
    total = words(outside)
    if total > lim["page_words"]:
        warns.append(f"the page has {total} words of prose outside its evidence (max {lim['page_words']}): a proof is read in a minute; the reader asks for the rest")
    return errors, warns


def file_name_problems(body):
    """Errors for file names on a proof page: its reader judges behaviour, not where it lives in the repository.
    Commands and code stay allowed: the owner asks for changes to them too."""
    text = EVIDENCE_RE.sub(" ", body) + " " + " ".join(part for found in re.findall(r"<figcaption\b[^>]*>(.*?)</figcaption>|<li\b[^>]*\bdata-at=[^>]*>(.*?)</li>", body, re.S) for part in found)
    plain_text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg)\b.*?</\1>", " ", text, flags=re.S)))
    names = list(dict.fromkeys(m[0] for m in FILE_NAME_RE.finditer(plain_text)))
    if not names:
        return []
    return [f"a proof page names files ({', '.join(names[:6])}): say what changed for the user instead"]


def last_change_s(video):
    """When the last frame of a recording that differs from the one before it is shown, in seconds; None when ffmpeg
    is missing or cannot read the file."""
    if not shutil.which("ffmpeg"):
        return None
    run = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-map", "0:v:0", "-vf", "mpdecimate,showinfo",
                          "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", run.stderr)]
    return max(times) if times else None


def still_problems(page_dir, sources):
    """(errors, warnings) for recordings in which nothing moves once the page is shown: a still state is a screenshot."""
    videos = [src for src in sources if src.lower().endswith(VIDEO_SUFFIXES) and (page_dir / src).is_file()]
    if videos and not shutil.which("ffmpeg"):
        return [], ["ffmpeg is not installed, so it is not checked that each recording moves: install it, or look at each one"]
    errors = []
    for src in videos:
        last = last_change_s(page_dir / src)
        if last is not None and last <= STILL_AFTER_S:
            errors.append(f"recording {src}: the whole recording shows one still screen (nothing changes once it has"
                          " loaded): show it as a screenshot, or record the walk that changes it")
    return errors, []


def goal_problems(body, kind):
    """An error when the goal part names no facts: the goal alone leaves the reader nothing to check the rest
    against (rules/goal-first.md). A proof's goal part is its task; there it only warns, so the proof pages written
    before its task named facts still pass."""
    role = "task" if kind == "proof" else "goal"
    goal = next((m[2] for m in SECTION_RE.finditer(body) if attrs(m[1]).get("data-role") == role), None)
    if goal is None or FIXED_RE.search(goal):
        return []
    return [f'<section data-role="{role}"> names no facts: after the goal sentence list what cannot change as'
            ' blocks/goal.md shows (a recap: the rules and decisions held or broken, as blocks/checks.md)']


FACT_KINDS = ("Fact:", "Your decision:", "Assumption:", "Agent's proposal:",
              "Fakt:", "Twoja decyzja:", "Założenie:", "Propozycja agenta:")
ANALYSIS_KINDS = FACT_KINDS + ("Requirement:", "Constraint:", "Wymaganie:", "Ograniczenie:")
LEADS_RE = re.compile(r'<ul\b[^>]*\bclass="[^"]*\bleads\b[^"]*"[^>]*>(.*?)</ul>', re.S)
NOTE_RE = re.compile(r'<span class="note">(.*?)</span>', re.S)


def fact_kind_problems(body, kind):
    """A warning per fact of the goal part whose grey note does not open with its kind (rules/goal-first.md), so the
    reader tells a checked fact from an assumption or an agent's proposal at a glance."""
    role = "task" if kind == "proof" else "goal"
    goal = next((m[2] for m in SECTION_RE.finditer(body) if attrs(m[1]).get("data-role") == role), "")
    notes = [html.unescape(re.sub(r"<[^>]+>", "", n)).strip() for ul in LEADS_RE.findall(goal) for n in NOTE_RE.findall(ul)]
    kinds = ANALYSIS_KINDS if kind == "analysis" else FACT_KINDS
    return [f'<section data-role="{role}">: the fact note "{n[:40]}" opens with no kind: start it with one of'
            f' {", ".join(kinds)}' for n in notes if not n.startswith(kinds)]


GOAL_RE = re.compile(r'<h3\b[^>]*\bclass="goal"[^>]*>(.*?)</h3>\s*(<p\b[^>]*\bclass="by"[^>]*>\s*<b>[^<]+</b>\s*[^<\s])?', re.S)


def analysis_problems(body):
    """Errors of an analysis: both paths or none, a goal nobody set, and an Algorithm whose five steps are not all there in order."""
    shown = re.sub(r"<!--.*?-->", "", body, flags=re.S)  # the skeleton keeps the other path in a comment
    parts = {attrs(m[1]).get("data-role"): m[2] for m in SECTION_RE.finditer(shown)}
    derived, copied = [r for r in DERIVED if r in parts], [r for r in COPIED if r in parts]
    errors = []
    if derived and copied:
        errors.append(f"an analysis takes one path: it has both {', '.join(derived)} and {', '.join(copied)}; keep the one its verdict names")
    elif not copied:
        errors += [f'an analysis from first principles needs <section data-role="{r}">; one that copies a known solution has'
                   ' <section data-role="analogy"> instead' for r in ("algorithm", "compare") if r not in parts]
    goals = GOAL_RE.findall(parts.get("goal", ""))
    if not goals:
        errors.append('<section data-role="goal"> names no goal: one <h3 class="goal"> each, as blocks/goals.md shows')
    errors += [f'the goal "{plain(goal)}" has no author: follow it with <p class="by"><b>Set by:</b> who and why</p>, as'
               ' blocks/goals.md shows' for goal, by in goals if not by]
    steps = re.findall(r"<h3\b[^>]*>\s*(\d)\.", parts.get("algorithm", ""))
    if "algorithm" in parts and steps != list("12345"):
        errors.append("The Algorithm has five steps, in order, each an <h3> that opens with its number: 1. question, 2. delete, 3. simplify,"
                      f" 4. speed up, 5. automate (found: {', '.join(steps) or 'none'}); a step with nothing to do says so")
    return errors


def roadmap_problems(body):
    """Errors of a roadmap: its goals in the order reached, now, next, later, with exactly one goal we are at."""
    road = next((m[2] for m in SECTION_RE.finditer(body) if attrs(m[1]).get("data-role") == "road"), "")
    goals = re.search(r'<ol\b[^>]*\bclass="road"[^>]*>(.*)</ol>', road, re.S)
    states = ROAD_ITEM_RE.findall(goals[1]) if goals else []
    errors = []
    if not states:
        return ['<section data-role="road"> has no <ol class="road"> of goals: one <li> per goal, as blocks/road.md shows']
    if states.count("now") != 1:
        errors.append(f'the road has {states.count("now")} goals marked "now" (wanted 1): mark the one goal we are working towards')
    if states != sorted(states, key=ROAD_STATES.index):
        errors.append(f"the road's goals come in this order: done, now, next, later (found: {', '.join(states)})")
    return errors


def png_size(path):
    """The width and height of a PNG file, or None for anything else."""
    head = path.read_bytes()[:24] if path.is_file() else b""
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) == 24 else None


def note_problems(body, page_dir):
    """Errors for screenshots that do not explain themselves: each is a blocks/noted.md figure, or says in data-plain
    why it has no notes; each note is short and its frame lies inside the picture."""
    errors, noted = [], []
    for m in FIGURE_RE.finditer(body):
        if "noted" in attrs(m[1]).get("class", "").split():
            noted.append(m[2])
    for tag in PICTURE_RE.findall(FIGURE_RE.sub(lambda m: " " if m[2] in noted else m[0], body)):
        a = attrs(tag)
        if not a.get("data-plain", "").strip():
            errors.append(f'screenshot {a.get("src", "")[:80]} has no notes on it: make its figure class="noted" with the notes, as'
                          ' blocks/noted.md shows, or say why it needs none: <img data-plain="the reason">')
    for inner in noted:
        images, items = PICTURE_RE.findall(inner), re.findall(r"<li\b([^>]*)>(.*?)</li>", inner, re.S)
        src = attrs(images[0]).get("src", "") if images else ""
        if len(images) != 1:
            errors.append(f'a <figure class="noted"> has {len(images)} pictures (wanted 1): one figure per screenshot')
            continue
        if not NOTES[0] <= len(items) <= NOTES[1]:
            errors.append(f"screenshot {src} has {len(items)} notes (wanted {NOTES[0]}-{NOTES[1]}): keep what matters, or show a smaller part of the screen")
        size, frames = png_size(page_dir / src), []
        if size and size[0] < SHARP:
            errors.append(f"screenshot {src} is {size[0]} px wide, too few to be sharp (at least {SHARP}): shoot it again in double density"
                          " (vdoc.py shot does; elsewhere deviceScaleFactor: 2), never stretch it")
        for raw, text in items:
            said, at = plain(text), attrs(raw).get("data-at", "").split()
            count = words(re.sub(r"^\s*<b>.*?</b>", "", text, flags=re.S))
            if count > NOTE_WORDS:
                errors.append(f'screenshot {src}: the note "{said}" has {count} words (max {NOTE_WORDS}, the bold lead not counted): shorten it')
            if len(at) != 4 or not all(re.fullmatch(r"\d+(?:\.\d+)?", n) for n in at):
                errors.append(f'screenshot {src}: the note "{said}" needs data-at="x y width height", in the picture\'s own pixels')
                continue
            x, y, w, h = map(float, at)
            if size and h * PHONE_WIDTH / max(size[0], PHONE_WIDTH) < READABLE:
                errors.append(f'screenshot {src}: what the note "{said}" is about is only {h * PHONE_WIDTH / max(size[0], PHONE_WIDTH):.0f} px high on a phone (at least'
                              f' {READABLE}): keep only the part of the screen the notes are about (vdoc.py crop), or frame the larger part it belongs to')
            for name, a, b, c, d in frames:
                nested = (x <= a and y <= b and x + w >= a + c and y + h >= b + d) or (a <= x and b <= y and a + c >= x + w and b + d >= y + h)
                if not nested and x < a + c and a < x + w and y < b + d and b < y + h:
                    errors.append(f'screenshot {src}: the frames of the notes "{name}" and "{said}" cover each other: measure them again, or join the two notes')
            frames.append((said, x, y, w, h))
            if size and (x + w > size[0] or y + h > size[1]):
                errors.append(f'screenshot {src}: the frame of the note "{said}" leaves the picture, which is {size[0]}x{size[1]}')
    return errors


def prototype_problems(body):
    """Errors of a prototype page: 3-5 variants, each a real screen (a picture or a recording, never a sketch), and one
    question to pick from them with one option per variant."""
    sections = {attrs(m[1]).get("data-role"): m[2] for m in SECTION_RE.finditer(body)}
    variants = VARIANT_RE.findall(sections.get("variants", ""))
    errors = []
    low, high = VARIANTS
    if not low <= len(variants) <= high:
        errors.append(f'<section data-role="variants"> has {len(variants)} <figure class="variant"> (wanted {low}-{high}):'
                      " show a few really different looks, each one a figure")
    for i, inner in enumerate(variants, 1):
        if re.search(r'class="[^"]*\bwire\b', inner):
            errors.append(f"variant {i} is a sketch (wireframe): a variant is a real rendered screen, so build it in the app and"
                          " show its screenshot or recording")
        elif not re.search(r"<img\b|<video\b", inner):
            errors.append(f"variant {i} has no screenshot or recording: show the variant as the app renders it")
    radios = len(re.findall(r'<input\b[^>]*type="radio"', sections.get("pick", "")))
    if radios != len(variants):
        errors.append(f'<section data-role="pick"> offers {radios} options for {len(variants)} variants: one radio per variant,'
                      " in a form of blocks/questions.md")
    return errors

LAYOUT_JS = """
(async () => {
  await new Promise(r => document.readyState === "complete" ? r() : addEventListener("load", r));
  await document.fonts.ready;
  for (const d of document.querySelectorAll("details")) d.open = true;
  for (const p of document.querySelectorAll("[popover]")) { p.popover = "manual"; try { p.showPopover(); } catch (e) {} }
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const flows = el => el.nodeType === 3 || !["absolute", "fixed"].includes(getComputedStyle(el).position);
  const boxOf = n => { let b = n.parentElement;
    while (b && b !== document.documentElement && ["inline", "contents"].includes(getComputedStyle(b).display)) b = b.parentElement;
    return b; };
  const name = n => { const el = n.nodeType === 3 ? n.parentElement : n;
    const cls = typeof el.className === "string" && el.className.trim() ? "." + el.className.trim().split(/\\s+/).join(".") : "";
    const text = (n.textContent || "").replace(/\\s+/g, " ").trim().slice(0, 40);
    return el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + cls + (text ? ` "${text}"` : ""); };
  const found = [], reported = new Set();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    if (n.nodeType === 3 ? !n.textContent.trim() : ["SCRIPT", "STYLE", "TEMPLATE", "NOSCRIPT"].includes(n.tagName)) continue;
    const el = n.nodeType === 3 ? n.parentElement : n;
    if (el.closest("svg") && n !== el.closest("svg")) continue;
    const st = getComputedStyle(el);
    if (st.display === "none" || st.visibility === "hidden" || !flows(n)) continue;
    let r;
    if (n.nodeType === 3) { const range = document.createRange(); range.selectNodeContents(n); r = range.getBoundingClientRect(); }
    else r = n.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    const widened = n.nodeType === 1 && n.matches("section > .noted, section > .media-pair:has(.noted)");
    const box = widened ? document.body : boxOf(n);
    if (!box) continue;
    const bs = getComputedStyle(box);
    const scrolls = ["auto", "scroll"].includes(bs.overflowX) && !box.matches("[popover], dialog");
    if (scrolls || bs.textOverflow === "ellipsis") continue;
    let up = n.parentElement, inside = false;
    for (; up && up !== box; up = up.parentElement) if (reported.has(up)) inside = true;
    if (inside || reported.has(box)) continue;
    const b = box.getBoundingClientRect(), left = b.left + box.clientLeft, right = left + box.clientWidth;
    const px = Math.round(Math.max(r.right - right, left - r.left));
    if (px > 1) { reported.add(el); found.push({ what: name(n), box: name(box), px, cut: bs.overflowX !== "visible" }); }
  }
  await fetch("done", { method: "POST", body: JSON.stringify(found) });
})().catch(e => fetch("done", { method: "POST", body: JSON.stringify({ fatal: String(e) }) }));
"""
LAYOUT_RUNNER = """<!doctype html><meta charset="utf-8"><body style="margin:0"><script>
(async () => { for (;;) {
  const r = await fetch("/next").catch(() => null);
  if (!r) return;
  if (r.status !== 200) continue;
  const frame = document.createElement("iframe");
  frame.style.cssText = "position:fixed;top:0;left:0;border:0;width:1280px;height:900px";
  frame.src = "/j/" + (await r.json()).id + "/";
  document.body.append(frame);
  setTimeout(() => frame.remove(), 30000);
} })();
</script>"""
LAYOUT_TIMEOUT = 20
LAYOUT_IDLE = 60
LAYOUT_SHOWN = 5


def layout_state():
    """Where the shared layout browser says which port it listens on: one per user and version of
    the check, in the system's temp folder, so a changed check never gets the answer of the old one."""
    return Path(tempfile.gettempdir()) / f"vdoc-layout-{getpass.getuser()}-{zlib.crc32(LAYOUT_JS.encode())}.json"


def cmd_layout_browser(a):
    """One headless browser that renders the pages `check` sends it, one after another, each in a 1280x900 frame,
    and quits after LAYOUT_IDLE seconds without a page, so a run of checks starts a browser once, not per page."""
    kind, exe = find_browser(None, "checking the layout")
    jobs, waiting, lock = queue.Queue(), {}, threading.Lock()
    seen = [time.monotonic()]

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, code, kind_=None, body=b""):
            self.send_response(code)
            if kind_:
                self.send_header("Content-Type", kind_)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urllib.parse.unquote(self.path.split("?")[0])
            if url == "/":
                return self.reply(200, "text/html; charset=utf-8", LAYOUT_RUNNER.encode())
            if url == "/next":
                try:
                    job = jobs.get(timeout=20)
                except queue.Empty:
                    return self.reply(204)
                return self.reply(200, "application/json", json.dumps({"id": job}).encode())
            parts = url.split("/", 3)
            with lock:
                job = waiting.get(parts[2]) if len(parts) == 4 and parts[1] == "j" else None
            if not job:
                return self.reply(404)
            if parts[3] == "":
                return self.reply(200, "text/html; charset=utf-8", job["page"].encode())
            file = (job["folder"] / parts[3]).resolve()
            if file.is_relative_to(job["folder"]) and file.is_file():
                return self.reply(200, mimetypes.guess_type(file.name)[0] or "application/octet-stream", file.read_bytes())
            self.reply(404)

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"null")
            parts = self.path.split("/")
            if self.path == "/check":
                seen[0] = time.monotonic()
                path = Path(body["path"])
                text, probe = path.read_text(encoding="utf-8"), f"<script>{LAYOUT_JS}</script>"
                job_id = hashlib.sha256(f"{path}{time.time_ns()}".encode()).hexdigest()[:12]
                job = {"folder": path.parent, "done": threading.Event(),
                       "page": text.replace("</body>", probe + "</body>", 1) if "</body>" in text else text + probe}
                with lock:
                    waiting[job_id] = job
                jobs.put(job_id)
                finished = job["done"].wait(LAYOUT_TIMEOUT)
                with lock:
                    waiting.pop(job_id, None)
                seen[0] = time.monotonic()
                answer = job.get("result") if finished else {"timeout": Path(exe).name}
                return self.reply(200, "application/json", json.dumps({"answer": answer}).encode())
            if len(parts) == 4 and parts[1] == "j" and parts[3] == "done":
                with lock:
                    job = waiting.get(parts[2])
                if job:
                    job["result"] = body
                    job["done"].set()
                return self.reply(204)
            self.reply(404)

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "profile").mkdir()
        url = f"http://127.0.0.1:{port}/"
        cmd = ([exe, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile",
                "--window-size=1280,900", url] if kind == "chrome"
               else [exe, "--headless", "--profile", f"{tmp}/profile", "--window-size=1280,900", url])
        proc = subprocess.Popen(cmd, cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        state = layout_state()
        part = state.with_suffix(f".{port}")
        part.write_text(json.dumps({"port": port, "pid": os.getpid()}))
        part.replace(state)
        try:
            while proc.poll() is None and (waiting or time.monotonic() - seen[0] < LAYOUT_IDLE):
                time.sleep(0.5)
        finally:
            if json.loads(state.read_text() if state.is_file() else "{}").get("port") == port:
                state.unlink(missing_ok=True)
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
            server.shutdown()


def layout_answer(path):
    """What the shared layout browser found on the page, starting it when none is running; None when it did not
    answer in time."""
    body = json.dumps({"path": str(path.resolve())}).encode()

    def ask():
        try:
            port = json.loads(layout_state().read_text())["port"]
            request = urllib.request.Request(f"http://127.0.0.1:{port}/check", body, {"Content-Type": "application/json"})
            with urllib.request.urlopen(request, timeout=LAYOUT_TIMEOUT + 5) as r:
                return json.loads(r.read())["answer"]
        except (OSError, ValueError, KeyError):
            return None
    answer = ask()
    if answer is None:
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "layout-browser"], cwd=tempfile.gettempdir(),
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        until = time.monotonic() + LAYOUT_TIMEOUT
        while answer is None and time.monotonic() < until:
            time.sleep(0.1)
            answer = ask()
    return answer


def layout_problems(path):
    """(errors, warnings) for what sticks out of its box or is cut off when the page is rendered at 1280 px wide.

    Every element and every piece of text is measured against the box it sits in, with each <details> and popover
    open. A box that scrolls sideways is fine (the reader scrolls a wide table), but nobody scrolls a popover or a
    dialog sideways; an absolutely placed element (a popover, a badge) is measured only against its own content,
    never against where it hangs. A screenshot with notes is wider than the text on purpose, so it is measured
    against the window. No browser is a warning, not an error: the machine lacks it, the page is not wrong,
    and a page check must not hold a turn open that nothing can fix."""
    if not installed_browser():
        return [], ["layout not checked: no headless browser (Chrome, Chromium, Edge or Firefox) is installed; install one"
                    " so `check` can see an element that sticks out of its box"]
    found = layout_answer(path)
    if found is None:
        return [], [f"layout not checked: the browser did not start in {LAYOUT_TIMEOUT} s"]
    if isinstance(found, dict):
        return [], [f"layout not checked: {found.get('fatal') or found['timeout'] + ' did not render the page in time'}"]
    errors = [f"{f['what']} {'is cut off by' if f['cut'] else 'sticks out of'} {f['box']} by {f['px']} px"
              " at 1280 px wide: let it wrap (no white-space: nowrap, no fixed width) or widen its box"
              for f in found[:LAYOUT_SHOWN]]
    if len(found) > LAYOUT_SHOWN:
        errors.append(f"and {len(found) - LAYOUT_SHOWN} more element(s) outside their box")
    return errors, []


def cmd_check(a):
    path = Path(a.path)
    text = path.read_text(encoding="utf-8")
    errors, warns = [], []
    if "<title>TITLE</title>" in text:
        errors.append("the <title> is still TITLE")
    title = (re.search(r"<title>(.*?)</title>", text, re.S) or [None, ""])[1].strip()
    if ":" in title or " - " in title or len(title.split()) > 6:
        warns.append(f'title "{title}" reads like a caption; make it a short name of 2-5 words')
    m = CONTENT_RE.search(text)
    if not m:
        errors.append("CONTENT START/END markers are missing: was the template's frame edited?")
        body = text
    else:
        body = m[2]
        if not body.strip():
            errors.append("the content area is empty")
    if '<script type="module">' not in text or "feedbackText" not in text:
        errors.append("the template's script block is missing or damaged; recreate the page with `vdoc.py new`")
    kind = (re.search(r'data-kind="([\w-]+)"', text) or [None, None])[1]
    errors += diagram_problems(body, path)
    for raw in RAW_RE.finditer(body):
        at = attrs(raw[2])
        label = f"x-{raw[1]} {at.get('data-file') or ''}".strip()
        if "data-notes" in at:
            try:
                notes = json.loads(at["data-notes"])
                if not isinstance(notes, list):
                    raise ValueError("not a list")
                for n in notes:
                    if not isinstance(n, dict) or not ({"line", "lines"} & n.keys()):
                        errors.append(f"{label}: each note needs line or lines: {n}")
            except ValueError as e:
                errors.append(f"{label}: data-notes is not valid JSON ({e}); use single quotes around the attribute")
        if not raw[3].strip():
            errors.append(f"{label}: empty block")
    sections = re.findall(r"<section\b([^>]*)>", body)
    if not sections:
        errors.append("no <section> elements: every part of the document is a <section> with an <h2>")
    ordered = [attrs(s).get("data-role") for s in sections]
    roles = set(ordered)
    if kind == BOARD:
        for s in sections:
            if not attrs(s).get("id"):
                errors.append("a board <section> has no id: `render` names each picture after it")
    # A deviations-only recap keeps its own sections.
    legacy = kind == "recap" and "deviations" in roles
    for role in [] if legacy else EXPECTED.get(kind, []):
        if role in REQUIRED.get(kind, ()):
            if role not in roles:
                errors.append(f'a {kind} page needs <section data-role="{role}">')
        elif role not in roles:
            warns.append(f'no <section data-role="{role}">; fine only when the {kind} truly has nothing for it')
    if kind in ORDER and not legacy:
        errors += order_problems(kind, ordered)
    (warns if kind == "proof" else errors).extend(goal_problems(body, kind))
    warns += fact_kind_problems(body, kind)
    if kind == "prototype":
        errors += prototype_problems(body)
    if kind in NOTED_KINDS:
        errors += note_problems(body, path.parent)
    if kind == "roadmap":
        errors += roadmap_problems(body)
    if kind == "analysis":
        errors += analysis_problems(body)
    if kind == "proof":
        proof_errors, proof_warns = proof_problems(body)
        errors += proof_errors
        warns += proof_warns
    if body.count("<section") != body.count("</section>"):
        errors.append("unbalanced <section> tags")
    for q in re.findall(r"<fieldset\b.*?</fieldset>", body, re.S):
        if "<legend" not in q:
            errors.append("a question <fieldset> has no <legend>")
    images = []
    for src in IMG_RE.findall(body):
        if src.startswith(("data:", "http://", "https://")):
            continue
        if not (path.parent / src).is_file():
            errors.append(f"image {src} does not exist next to the page")
        else:
            images.append(src)
    for src in SOURCE_RE.findall(body):
        if src.startswith(("data:", "http://", "https://")):
            continue
        if not src.startswith(MEDIA_FOLDERS):
            errors.append(f"media {src} must sit under img/ or media/ next to the page")
        elif not (path.parent / src).is_file():
            errors.append(f"media {src} does not exist next to the page")
        elif src not in images:
            images.append(src)
    still_errors, still_warns = still_problems(path.parent, SOURCE_RE.findall(body))
    errors += still_errors
    warns += still_warns
    if kind == "spec":
        errors += spec_problems(path, body)
    layout_errors, layout_warns = layout_problems(path)
    errors += layout_errors
    warns += layout_warns
    # a drawn diagram's SVG carries its own <style>, scoped to its id
    if re.search(r"<(?:html|head|body|style)[\s>]", re.sub(r"<svg\b.*?</svg>", "", body, flags=re.S), re.I):
        errors.append("the content area contains <html>, <head>, <body> or <style>; use the template's classes")
    for e in errors:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    if images:
        files = {src: str(path.parent / src) for src in images}
        print("IMAGES publish them with the page, as the Artifact tool's files:", json.dumps(files, ensure_ascii=False))
    if not errors:
        changed = write_marked_copy(path, text)
        if changed:
            print(f"PUBLISH this copy as the page instead of {path.name}: {changed}"
                  " (it marks what changed against the base branch; the reader turns the marks on)")
    print("OK" if not errors else f"{len(errors)} error(s)")
    sys.exit(1 if errors else 0)


def write_marked_copy(path, text):
    """The path of a copy of the page with its changes against the base branch marked, written inside the
    repository's git directory so it is never committed; None when nothing a reader sees changed."""
    base = pagediff.base_version(path)
    marked = base and pagediff.marked_page(base[0], text, base[1], pagediff.media_of(path, base[2]))
    gitdir = marked and pagediff.git(path.resolve().parent, "rev-parse", "--absolute-git-dir")
    if not gitdir:
        return None
    m = CONTENT_RE.search(marked)
    body = draw_marked_diagrams(m[2])
    out = Path(gitdir) / "vdoc" / path.name
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(marked[:m.start(2)] + body + marked[m.end(2):], encoding="utf-8")
    tmp.replace(out)
    return out


def draw_marked_diagrams(body):
    """body with the marked diagram sources drawn; a diagram that cannot be drawn (no browser, no network, a source
    Mermaid refuses) shows its old and new drawings side by side instead."""
    jobs = {diagram_key(diagram_source(d)[0]): diagram_source(d)[0] for d in DIAGRAM_RE.finditer(body) if d["script"] is not None}
    try:
        drawn = draw_diagrams([{"key": k, "code": c} for k, c in jobs.items()], None, 90) if jobs else {}
    except SystemExit:
        drawn = {}

    def settle(m):
        was, pair = m[1], m[2]
        script = DIAGRAM_RE.search(was)
        if script and script["script"] is not None:
            code, caption = diagram_source(script)
            got = drawn.get(diagram_key(code), {"error": "not drawn"})
            was = pair if "error" in got else drawn_figure(code, caption, got)
        return f'<div class="vd-was">{was}</div>'
    return re.sub(r'<div class="vd-was">(.*?)</div><template class="vd-pair-ready">(.*?)</template>', settle, body, flags=re.S)


def cmd_open(a):
    path = Path(a.path).resolve()
    url = path.as_uri()
    opener = {"darwin": ["open"], "win32": ["cmd", "/c", "start", ""]}.get(sys.platform, ["xdg-open"])
    try:
        subprocess.Popen([*opener, str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        webbrowser.open(url)
    print(url)


def installed_browser(choice=None):
    """An installed headless-capable browser as (kind, executable), kind chrome or firefox; None when there is none."""
    names = {"chrome": [("chrome", n) for n in CHROMES], "firefox": [("firefox", n) for n in FIREFOXES]}
    for kind, name in names.get(choice) or names["chrome"] + names["firefox"]:
        exe = shutil.which(name) or (name if Path(name).is_file() else None)
        if exe:
            return kind, exe
    return None


def find_browser(choice, purpose="a screenshot"):
    return installed_browser(choice) or sys.exit(f"{purpose} needs Chrome, Chromium, Edge or Firefox and none was found: install one"
             " (such as Firefox from your system's package manager, or Google Chrome) and run the command again")


def png_read(path):
    """An 8-bit, non-interlaced RGB or RGBA PNG (what browsers write) as (width, height, RGBA rows)."""
    data = Path(path).read_bytes()
    w, h, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", data[16:29])
    if depth != 8 or color not in (2, 6) or interlace:
        sys.exit(f"{path}: only 8-bit RGB/RGBA PNGs can be cropped")
    idat, pos = bytearray(), 8
    while pos < len(data):
        size, typ = struct.unpack(">I4s", data[pos:pos + 8])
        if typ == b"IDAT":
            idat += data[pos + 8:pos + 8 + size]
        pos += size + 12
    raw, bpp = zlib.decompress(bytes(idat)), 4 if color == 6 else 3
    stride, prev, rows = w * bpp, bytearray(w * bpp), []
    for y in range(h):
        f, cur = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if f == 1:
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 255
        elif f == 2:
            cur = bytearray((c + p) & 255 for c, p in zip(cur, prev))
        elif f == 3:
            for i in range(stride):
                cur[i] = (cur[i] + ((cur[i - bpp] if i >= bpp else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(stride):
                a, b, c = (cur[i - bpp], prev[i], prev[i - bpp]) if i >= bpp else (0, prev[i], 0)
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(cur)
        prev = cur
    if bpp == 3:
        rows = [bytearray(b"".join(bytes(r[i:i + 3]) + b"\xff" for i in range(0, stride, 3))) for r in rows]
    return w, h, rows


def png_write(path, w, rows):
    def chunk(typ, body):
        return struct.pack(">I", len(body)) + typ + body + struct.pack(">I", zlib.crc32(typ + body))
    prev, raw = bytes(w * 4), bytearray()
    for r in rows:  # filter Up: flat UI areas compress well
        raw += b"\x02" + bytes((c - p) & 255 for c, p in zip(r, prev))
        prev = r
    head = struct.pack(">IIBBBBB", w, len(rows), 8, 6, 0, 0, 0)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                           + chunk(b"IEND", b""))


def png_crop(path, pad):
    """Trim the page background (the top-left pixel's color) around the content, keep `pad` px of it,
    and make it transparent, so the picture sits on any background. False when the content reached the
    bottom edge, meaning the window was too short for it."""
    w, h, rows = png_read(path)
    r0, g0, b0 = rows[0][:3]
    # Within 3 levels of the corner color counts as background: browsers shade the window edges a little.
    near = {array("I", bytes((r, g, b, 255)))[0] for r in range(r0 - 3, r0 + 4) for g in range(g0 - 3, g0 + 4)
            for b in range(b0 - 3, b0 + 4) if max(r, g, b) < 256 and min(r, g, b) >= 0}
    px = [array("I", bytes(r)) for r in rows]
    used = [y for y, r in enumerate(px) if not near.issuperset(r)]
    if not used:
        return True
    left = min(next(x for x, v in enumerate(px[y]) if v not in near) for y in used)
    right = max(w - next(x for x, v in enumerate(reversed(px[y])) if v not in near) for y in used)
    top, bottom = max(used[0] - pad, 0), min(used[-1] + 1 + pad, h)
    left, right = max(left - pad, 0), min(right + pad, w)
    out = []
    for r in px[top:bottom]:
        r = array("I", (0 if v in near else v for v in r[left:right]))
        out.append(r.tobytes())
    png_write(path, right - left, out)
    return used[-1] < h - 1


def cmd_crop(a):
    w, h, rows = png_read(Path(a.source))
    x, y, width, height = (int(n) for n in a.part.split())
    if width < 1 or height < 1 or x < 0 or y < 0 or x + width > w or y + height > h:
        sys.exit(f"the part {a.part} leaves the picture, which is {w}x{h}")
    png_write(Path(a.out), width, [bytes(row[4 * x:4 * (x + width)]) for row in rows[y:y + height]])
    print(f"{a.out} ({width}x{height})")


def page_url(target, only=None, theme=None, scale=1):
    """The target as a URL. suwagent pages read these hash parameters (see template.html)."""
    url = target if "://" in target else Path(target).resolve().as_uri()
    params = [f"{k}={v}" for k, v in (("only", only), ("theme", theme), ("zoom", scale if scale != 1 else None)) if v]
    return url + ("#" + "&".join(params) if params else "")


def shoot(url, out, w, h, browser=None, wait=3, scale=1):
    out = Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    kind, exe = find_browser(browser)
    with tempfile.TemporaryDirectory() as tmp:
        if kind == "chrome":
            # --screenshot writes screenshot.png into the working directory (Chrome Headless CLI reference).
            cmd = [exe, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile",
                   f"--window-size={w},{h}", f"--force-device-scale-factor={scale}", f"--virtual-time-budget={wait * 1000}", "--screenshot", url]
            made = Path(tmp) / "screenshot.png"
        else:
            # A fresh profile, so it runs next to the user's open Firefox.
            cmd = [exe, "--headless", "--profile", f"{tmp}/profile", f"--window-size={w * scale},{h * scale}", "--screenshot", str(out), url]
            (Path(tmp) / "profile").mkdir()
            made = out
        try:
            subprocess.run(cmd, cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        except subprocess.TimeoutExpired:
            sys.exit(f"{Path(exe).name} did not finish in 120 s")
        if not made.is_file():
            sys.exit(f"{Path(exe).name} made no screenshot of {url}")
        if made != out:
            shutil.move(made, out)
    return Path(exe).name


def shot_one(a, target, out, only=None, theme=None):
    w, h = (int(x) for x in a.size.lower().split("x"))
    zoomed = find_browser(a.browser)[0] != "chrome"
    name = shoot(page_url(target, only, theme, a.scale if zoomed else 1), out, w, h, a.browser, a.wait, a.scale)
    fits = png_crop(out, 8 * a.scale) if a.crop else True
    print(f"{out} ({w}x{h} at {a.scale}x, {name})")
    if not fits:
        print(f"WARN  {out}: the content runs past the bottom of the window; pass a taller --size")


def cmd_shot(a):
    if (a.only or a.theme) and "://" in a.target and not a.target.startswith("file:"):
        print("note: --only and --theme work only on suwagent pages (vdoc.py new); other sites ignore them")
    for theme in ("light", "dark") if a.theme == "both" else (a.theme,):
        out = a.out if a.theme != "both" else f"{a.out.removesuffix('.png')}-{theme}.png"
        shot_one(a, a.target, out, a.only, theme)


def cmd_render(a):
    path = Path(a.path)
    body = (CONTENT_RE.search(path.read_text(encoding="utf-8")) or [None, None, ""])[2]
    ids = [attrs(s).get("id") for s in re.findall(r"<section\b([^>]*)>", body)]
    ids = [i for i in ids if i and (not a.only or i in a.only)]
    if not ids:
        sys.exit(f"{path} has no <section id=…> to render")
    outdir = Path(a.outdir or path.parent / "img" / path.stem)
    for i in ids:
        for theme in ("light", "dark"):
            shot_one(a, str(path), str(outdir / f"{i}-{theme}.png"), i, theme)
    if a.picture:
        print("\n<!-- <picture> for each panel; write the full text of the panel into alt -->")
        for i in ids:
            light, dark = (outdir / f"{i}-{t}.png" for t in ("light", "dark"))
            print(f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="{dark.as_posix()}">\n'
                  f'  <img alt="" src="{light.as_posix()}" width="100%">\n</picture>\n')


# ---------- Mermaid diagrams, drawn into the page when it is written ----------
# The reader's page loads no diagram library: `diagrams` renders every Mermaid source of a page to SVG in a
# headless browser, once for each theme, and writes both into the page next to the source. The pinned build is
# checked by its Subresource Integrity hash; render API: mermaid.parse / mermaid.render (mermaid.js.org, Usage).
MERMAID = {"version": "12.4.1", "url": "https://cdn.jsdelivr.net/npm/mermaid@12.4.1/dist/mermaid.min.js",
           "sri": "sha384-z0cuOi4jvuyyFKlaE/uufTDT1IuX+FasUgwIYWcQpTQbzihEruzZs4waB7YMxREO"}
BAKE = "1"  # bump when the drawing options change, so `diagrams` draws every page again
DIAGRAM_RE = re.compile(
    r'(?P<baked><figure class="diagram" data-mermaid="(?P<key>[0-9a-f]+)">.*?</figure>)'
    r'|<script type="text/x-mermaid"(?P<sattrs>[^>]*)>(?P<script>.*?)</script>'
    r'|<pre class="mermaid"(?P<pattrs>[^>]*)>(?P<pre>.*?)</pre>', re.S)
BAKED_SRC_RE = re.compile(r'<script type="text/x-mermaid"([^>]*)>(.*?)</script>', re.S)
# Each diagram type has its own useMaxWidth; off, an SVG keeps its natural size and the page scrolls it sideways.
MERMAID_TYPES = ("flowchart", "sequence", "state", "class", "er", "gantt", "journey", "pie", "mindmap", "timeline",
                 "gitGraph", "requirement", "quadrantChart", "xyChart", "sankey", "block", "architecture", "c4",
                 "packet", "radar", "kanban", "treemap")
BAKE_PAGE = """<!doctype html><html><head><meta charset="utf-8">
<style>body { font: 15px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", sans-serif; }</style>
<script>
function send(result) { return fetch("/done", { method: "POST", body: JSON.stringify(result) }); }
function failed() { send({ fatal: "Mermaid VERSION did not load from URL: drawing diagrams needs network access to cdn.jsdelivr.net" }); }
</script>
<script src="URL" integrity="SRI" crossorigin="anonymous" onerror="failed()"></script>
</head><body><script>
async function draw() {
  const jobs = await (await fetch("/jobs")).json(), sans = getComputedStyle(document.body).fontFamily, out = [];
  const config = (theme, seed) => {
    const c = { startOnLoad: false, securityLevel: "strict", deterministicIds: true, deterministicIDSeed: seed,
                theme, fontFamily: sans, fontSize: 15, htmlLabels: false,
                themeVariables: { fontFamily: sans, fontSize: "15px" } };
    for (const t of TYPES) c[t] = { useMaxWidth: false };
    c.flowchart.curve = "basis";
    return c;
  };
  for (const job of jobs) {
    const r = { key: job.key };
    try {
      mermaid.initialize(config("neutral", job.key));
      await mermaid.parse(job.code);
      for (const [name, theme] of [["light", "neutral"], ["dark", "dark"]]) {
        mermaid.initialize(config(theme, job.key + name));
        const box = document.createElement("div");
        box.innerHTML = (await mermaid.render(`dg-${job.key}-${name}`, job.code)).svg;
        const svg = box.querySelector("svg"), vb = (svg.getAttribute("viewBox") || "").split(/[\\s,]+/).map(Number);
        if (vb.length === 4) { svg.setAttribute("width", Math.ceil(vb[2])); svg.setAttribute("height", Math.ceil(vb[3])); }
        svg.style.removeProperty("max-width");
        if (!svg.getAttribute("style")) svg.removeAttribute("style");
        r[name] = svg.outerHTML;
      }
    } catch (e) { r.error = String((e && (e.message || e.str)) || e); }
    out.push(r);
  }
  await send(out);
}
if (window.mermaid) draw().catch(e => send({ fatal: "drawing failed: " + e }));
</script></body></html>"""


def diagram_key(code):
    """What a drawn diagram was drawn from: its source, the Mermaid version and the drawing options."""
    return hashlib.sha256(f"{MERMAID['version']}/{BAKE}\n{code}".encode()).hexdigest()[:12]


def diagram_source(m):
    """(code, caption) of a DIAGRAM_RE match: an author's <script>/<pre> or the source kept in a drawn figure."""
    if m["baked"]:
        src = BAKED_SRC_RE.search(m["baked"])
        raw, at = (src[2], attrs(src[1])) if src else ("", {})
    elif m["script"] is not None:
        raw, at = m["script"], attrs(m["sattrs"])
    else:
        raw, at = html.unescape(m["pre"]), attrs(m["pattrs"])
    return textwrap.dedent(raw).strip("\n"), at.get("data-caption", "")


def diagram_problems(body, path):
    """Errors for diagrams the reader's page would show only as source: not drawn, or changed since."""
    errors = []
    for m in DIAGRAM_RE.finditer(body):
        code, _ = diagram_source(m)
        first = (code.splitlines() or [""])[0][:40]
        if not m["baked"]:
            errors.append(f'Mermaid diagram "{first}" is not drawn yet: run `vdoc.py diagrams {path}`'
                          " (the reader's page draws no diagram itself)")
        elif m["key"] != diagram_key(code):
            errors.append(f'Mermaid diagram "{first}" changed after it was drawn: run `vdoc.py diagrams {path}`')
    return errors


def browser_answer(route, purpose, browser=None, timeout=90, size=(1280, 900)):
    """What a page served on 127.0.0.1 by `route` (a path to (content type, bytes) or None) posts to /done, loaded
    in a headless browser, as (answer, browser name); the answer is None when nothing came in `timeout` seconds."""
    done, box = threading.Event(), {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            found = route(self.path.split("?")[0])
            self.send_response(200 if found else 404)
            self.send_header("Content-Type", found[0] if found else "text/plain")
            self.end_headers()
            self.wfile.write(found[1] if found else b"")

        def do_POST(self):
            box["result"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.send_response(204)
            self.end_headers()
            done.set()

    kind, exe = find_browser(browser, purpose)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "profile").mkdir()
        w, h = size
        cmd = ([exe, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/profile",
                f"--window-size={w},{h}", url] if kind == "chrome"
               else [exe, "--headless", "--profile", f"{tmp}/profile", f"--window-size={w},{h}", url])
        proc = subprocess.Popen(cmd, cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            finished = done.wait(timeout)
        finally:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
            server.shutdown()
    return (box["result"] if finished else None), Path(exe).name


def draw_diagrams(jobs, browser=None, timeout=90):
    """{key: {"light": svg, "dark": svg} or {"error": message}} for jobs [{key, code}], drawn in a headless browser
    that loads a local page; the page posts the SVGs back. No file of the user's is served."""
    page = (BAKE_PAGE.replace("VERSION", MERMAID["version"]).replace("URL", MERMAID["url"])
            .replace("SRI", MERMAID["sri"]).replace("TYPES", json.dumps(MERMAID_TYPES)))
    routes = {"/": ("text/html; charset=utf-8", page.encode()), "/jobs": ("application/json", json.dumps(jobs).encode())}
    result, name = browser_answer(routes.get, "drawing diagrams", browser, timeout)
    if result is None:
        sys.exit(f"{name} drew nothing in {timeout} s; check that it starts headless and can reach cdn.jsdelivr.net")
    if isinstance(result, dict):
        sys.exit(result["fatal"])
    return {r["key"]: r for r in result}


def drawn_figure(code, caption, svgs):
    cap = html.escape(caption)
    return (f'<figure class="diagram" data-mermaid="{diagram_key(code)}">\n'
            f'<div class="dg dg-light">{svgs["light"]}</div>\n<div class="dg dg-dark">{svgs["dark"]}</div>\n'
            + (f"<figcaption>{cap}</figcaption>\n" if caption else "")
            + f'<script type="text/x-mermaid"{f" data-caption={chr(34)}{cap}{chr(34)}" if caption else ""}>\n{code}\n</script>\n</figure>')


def cmd_diagrams(a):
    path = Path(a.path)
    text = path.read_text(encoding="utf-8")
    m = CONTENT_RE.search(text)
    if not m:
        sys.exit(f"{path}: CONTENT START/END markers are missing")
    found = list(DIAGRAM_RE.finditer(m[2]))
    jobs = {}
    for d in found:
        code, _ = diagram_source(d)
        if "</script" in code.lower():
            sys.exit(f"{path}: a Mermaid source may not contain </script>")
        if not d["baked"] or d["key"] != diagram_key(code):
            jobs[diagram_key(code)] = code
    if not jobs:
        print(f"{path}: {len(found)} diagram(s), all drawn")
        return
    drawn = draw_diagrams([{"key": k, "code": c} for k, c in jobs.items()], a.browser, a.timeout)
    failed = [(c, drawn[k]["error"]) for k, c in jobs.items() if "error" in drawn[k]]
    for code, error in failed:
        print(f'ERROR Mermaid diagram "{code.splitlines()[0][:40]}": {error}')
    if failed:
        sys.exit(f"{path}: nothing written; fix the diagram source and run `vdoc.py diagrams {path}` again")

    def swap(d):
        code, caption = diagram_source(d)
        if d["baked"] and d["key"] == diagram_key(code):
            return d[0]
        return drawn_figure(code, caption, drawn[diagram_key(code)])
    body = DIAGRAM_RE.sub(swap, m[2])
    path.write_text(text[:m.start(2)] + body + text[m.end(2):], encoding="utf-8")
    print(f"{path}: drew {len(jobs)} diagram(s) with Mermaid {MERMAID['version']}, light and dark")


NOTES_RE = re.compile(r'<script type="application/json" id="suw-notes">.*?</script>\n<script>.*?</script>\n', re.S)


def cmd_annotate(a):
    """The notes point at elements by CSS selector, so they follow the app through clicks, scrolling and a phone's width."""
    path = Path(a.path)
    try:
        notes = json.loads(Path(a.notes).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"{a.notes} is not a readable JSON file: {e}")
    if not isinstance(notes, list) or not notes:
        sys.exit(f'{a.notes}: wanted a list of notes, [{{"at": "[data-note=budget]", "text": "New: the daily budget"}}]')
    for n in notes:
        if not isinstance(n, dict) or set(n) != {"at", "text"} or not all(isinstance(v, str) and v.strip() for v in n.values()):
            sys.exit(f'{a.notes}: a note is {{"at": a CSS selector, "text": one sentence}}, not {json.dumps(n, ensure_ascii=False)}')
    text = NOTES_RE.sub("", path.read_text(encoding="utf-8"))
    end = text.rfind("</body>")
    if end < 0:
        sys.exit(f"{path} has no </body>: annotate the built page, with its scripts and styles inlined")
    data = json.dumps({"lang": a.lang, "notes": notes}, ensure_ascii=False).replace("<", "\\u003c")
    layer = (f'<script type="application/json" id="suw-notes">{data}</script>\n'
             f'<script>\n{ANNOTATE.read_text(encoding="utf-8")}</script>\n')
    path.write_text(text[:end] + layer + text[end:], encoding="utf-8")
    print(f"{path}: {len(notes)} note(s); click through every screen and look at each one, at 1280 and at 390 px")


def cmd_links(a):
    path = Path(a.path)
    kind = kind_of(path)
    own = read_registry(path.parent).get(path.name)
    print(f"this {kind}: " + (f"published at {own['url']} (update that artifact)" if own else "not published yet"))
    for other in KINDS:
        if other == kind:
            continue
        sib = path.parent.parent / other / path.name
        if not sib.exists():
            continue
        reg = read_registry(sib.parent).get(sib.name)
        target = reg["url"] if reg else f"../{other}/{sib.name}"
        print(f'nav {other}: <a href="{target}">{LABELS.get(other, other.capitalize())}</a>' + ("" if reg else "  (local only)"))


def cmd_register(a):
    path = Path(a.path)
    kind_of(path)
    if not path.exists():
        sys.exit(f"{path} does not exist")
    url = a.url.strip().rstrip("/")
    if not ARTIFACT_URL_RE.match(url):
        sys.exit(f"{url} is not a claude.ai artifact URL (https://claude.ai/artifact/<id>)")
    text = path.read_text(encoding="utf-8")
    title = html.unescape((re.search(r"<title>(.*?)</title>", text, re.S) or [None, path.stem])[1].strip())
    rows = read_registry(path.parent)
    old = rows.get(path.name)
    rows[path.name] = {"title": title, "url": url, "date": datetime.date.today().isoformat()}
    write_registry(path.parent, rows)
    note = "" if not old or old["url"] == url else f" (replaced {old['url']})"
    print(f"registered {path.name} → {url} in {path.parent / REGISTRY}{note}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("kind", choices=(*KINDS, BOARD))
    n.add_argument("slug", help="2-5 kebab-case words naming the work, such as export-csv")
    n.add_argument("--title", required=True, help="a short name of 2-5 words; it also names the artifact")
    n.add_argument("--lang", default="en", help="page language for the built-in labels: en or pl")
    n.add_argument("--root", default="docs/visual")
    n.add_argument("--date", help="YYYY-MM-DD; defaults to today, or to the date of a sibling document")
    n.add_argument("--force", action="store_true")
    n.set_defaults(fn=cmd_new)
    for name, fn in (("check", cmd_check), ("open", cmd_open), ("links", cmd_links), ("refresh", cmd_refresh)):
        s = sub.add_parser(name)
        s.add_argument("path")
        s.set_defaults(fn=fn)
    i = sub.add_parser("ids")
    i.add_argument("path")
    i.add_argument("--feature", help="the feature part of AC-<feature>-<n>; defaults to the spec's slug")
    i.set_defaults(fn=cmd_ids)
    c = sub.add_parser("criteria")
    c.add_argument("id", nargs="?", help="show only this criterion, AC-<feature>-<n>")
    c.add_argument("--config", default="criteria.json", help="the project's kinds of guardrail, relative to --root")
    c.add_argument("--root", default=".", help="the repository to check")
    c.set_defaults(fn=cmd_criteria)
    r = sub.add_parser("register")
    r.add_argument("path")
    r.add_argument("url")
    r.set_defaults(fn=cmd_register)
    sh = sub.add_parser("shot")
    sh.add_argument("target", help="a URL (http://localhost:5173/reports) or a local .html file")
    sh.add_argument("out", help="the PNG to write, such as docs/visual/recap/img/2026-10-25-export-csv-1.png")
    sh.add_argument("--size", default="1280x800", help="viewport WxH in CSS px; 1280x800 for desktop, 390x844 for a phone")
    sh.add_argument("--only", help="suwagent pages: show only the element with this id, or the section with this data-role (approach, done…)")
    sh.add_argument("--theme", choices=("light", "dark", "both"), help="suwagent pages: force a theme; both writes OUT-light.png and OUT-dark.png")
    sh.add_argument("--crop", action="store_true", help="trim the page background around the content and make it transparent")
    rd = sub.add_parser("render")
    rd.add_argument("path", help="a board (vdoc.py new board) or any suwagent page whose sections have ids")
    rd.add_argument("outdir", nargs="?", help="default: img/<page name>/ next to the page")
    rd.add_argument("--only", nargs="+", help="render only these section ids")
    rd.add_argument("--size", default="1008x2400", help="viewport WxH in CSS px; the height only has to fit the tallest section")
    rd.add_argument("--picture", action="store_true", help="print a light/dark <picture> snippet for each section, for a README")
    rd.set_defaults(fn=cmd_render, crop=True)
    for s in (sh, rd):
        s.add_argument("--scale", type=int, default=2, help="pixel density; 2 for sharp pictures")
        s.add_argument("--browser", choices=("chrome", "firefox"), help="default: the first one found, Chrome-family first")
        s.add_argument("--wait", type=int, default=3, help="seconds of page time for scripts to render (Chrome)")
    sh.set_defaults(fn=cmd_shot)
    cr = sub.add_parser("crop")
    cr.add_argument("source", help="a PNG")
    cr.add_argument("out", help="the PNG to write; may be the same file")
    cr.add_argument("part", help='"x y width height" of the part to keep, in the picture\'s own pixels')
    cr.set_defaults(fn=cmd_crop)
    dg = sub.add_parser("diagrams")
    dg.add_argument("path")
    dg.add_argument("--browser", choices=("chrome", "firefox"), help="default: the first one found, Chrome-family first")
    dg.add_argument("--timeout", type=int, default=90, help="seconds to wait for the browser to draw")
    dg.set_defaults(fn=cmd_diagrams)
    an = sub.add_parser("annotate")
    an.add_argument("path", help="the built page of the prototype, one HTML file")
    an.add_argument("notes", help='a JSON list of {"at": CSS selector, "text": one sentence}, numbered in this order')
    an.add_argument("--lang", choices=("en", "pl"), default="en", help="language of the button that turns the notes on and off")
    an.set_defaults(fn=cmd_annotate)
    sub.add_parser("layout-browser").set_defaults(fn=cmd_layout_browser)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
