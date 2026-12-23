# Authoring a suwagent visual document

How a suwagent page is made, checked, published and handed over: the pages of the kinds spec, plan,
recap, proof, prototype, roadmap and analysis, and the boards of `visual-readme`. How a page reads is in `rules/`; what a kind holds
is in its skeleton, `kinds/<kind>.html`, whose comments name the blocks of `blocks/` that fit.

## Where the files go

One folder per kind. The pages of the same piece of work share one file name, so they find and
link to each other:

```
docs/visual/spec/2026-10-25-export-csv.html
docs/visual/plan/2026-10-25-export-csv.html
docs/visual/recap/2026-10-25-export-csv.html
docs/visual/proof/2026-10-25-export-csv.html
docs/visual/recap/claude-artifacts.md      ← links to the published artifacts of this folder
```

- `vdoc.py new KIND SLUG` picks the path. The slug is 2-5 kebab-case words. Reuse the slug of
  an existing spec for the same work, and `new` reuses its date too.
- If the project's CLAUDE.md / AGENTS.md names another location, pass it as `--root`.
- Which pages are committed and which are gitignored is in `hooks/context/method.md`. Don't commit any on your own initiative; they go in when the user commits.

## Publishing mode

The SKILL.md that sent you here states the mode, which the user sets in `/plugin` →
suwagent → Configure:

- **`artifact`** (the default): the local `.html` is the source, and it is also published as a
  claude.ai artifact. The user reviews it from a link on any device and can comment on it.
- **`local`**: the file stays on this machine and opens in the browser. Use this mode for
  client or confidential repositories.

The project's CLAUDE.md / AGENTS.md, or the user in this conversation, can override the mode
("tylko lokalnie", "don't publish"). In `artifact` mode, if this session has no Artifact
tool (another agent, an API-key session), fall back to `local` and say so in one line.

## Steps

The helper is `${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py` (Python 3, standard library only).

1. **Create the page from the template**, never by writing the whole HTML yourself:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" new spec export-csv --title "Eksport CSV raportów" --lang pl
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" links docs/visual/spec/2026-10-25-export-csv.html
   ```
   `--lang` is `pl` or `en`. It sets the page's built-in labels, so use the language the user
   writes in, and write the document in it too. `--title` is a short **name** of 2-5 words,
   because it also names the artifact: "Eksport CSV raportów", never "Spec: eksport CSV —
   streaming…". The kind shows in the page's badge. `links` prints the `<a>` tags for the
   header nav: sibling documents, pointing at their artifacts when they're published. A kind
   with a skeleton starts from it; a board starts empty.
2. **Write the body.** With the Edit tool, replace the skeleton's placeholders between
   `<!-- CONTENT START -->` and `<!-- CONTENT END -->`. Touch nothing else in the file: the CSS
   and JS above and below draw every block of `blocks/`, in both themes, so use only their
   classes, never colours of your own.
   **Screenshots**: start the app (the project's dev server, or the `run` skill), then shoot each
   screen into the page's `img/` folder and open the PNG to see it:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" shot http://localhost:5173/reports docs/visual/recap/img/2026-10-25-export-csv-1.png --size 1280x800
   ```
   It uses a headless Chrome, Chromium, Edge or Firefox that is installed (`--browser` picks
   one) and also takes a local `.html` path, which is how you look at your own
   page. A screen that needs a login, a click or a filled form first: take it with this
   session's browser tool (Claude in Chrome, the built-in browser, Playwright), in double
   density where it can (`deviceScaleFactor: 2`), and save the PNG to the same place. Never shoot screens with real customer data or secrets for a page
   that gets published; use test data, or keep the page `local`.
3. **Check it**, and fix every ERROR. A spec numbers its acceptance criteria first with
   `vdoc.py ids <spec>`; a page with Mermaid diagrams draws them first with `vdoc.py diagrams <page>`
   (`blocks/diagram.md`):
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" check docs/visual/spec/2026-10-25-export-csv.html
   ```
4. **Publish** (`artifact` mode). Do all three steps, every time the file changes:
   1. Run `vdoc.py links <file>`. It says whether this file already has an artifact.
   2. Publish the local file with the Artifact tool, using `file_path` = the local `.html`, or the copy
      `check` names on its `PUBLISH` line when it prints one: that copy marks what changed in the page against
      the repository's base branch (`git config suwagent.diffBase`, else the remote's default branch), and the
      reader turns the marks on with a button. Nothing else is written for it.
      - **Not published yet**: give an `icon` (`list` for a spec, `map` for a plan, `report`
        for a recap, `proof` for a PR proof, `layout` for a prototype,
        `scales` for an analysis) and a one-sentence `description`.
      - **Already published**: update **that** artifact by passing its URL as `url`, so the
        link stays the same. If the tool requires a read of the artifact first, read it, then
        publish the local file.
      - **The page has screenshots**: `check` lists them. Pass each one in `files`, keyed by
        the path the page uses: `{"img/2026-10-25-export-csv-1.png": "docs/visual/recap/img/2026-10-25-export-csv-1.png"}`.
   3. **Register it. This is mandatory**: without the entry, the artifact is lost to the
      project and the next update would create a duplicate:
      ```bash
      python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" register docs/visual/spec/2026-10-25-export-csv.html https://claude.ai/artifact/<id>
      ```
      This adds or refreshes the row in `docs/visual/spec/claude-artifacts.md`.

   In **`local`** mode, open the page instead:
   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" open docs/visual/spec/2026-10-25-export-csv.html
   ```
5. **Hand over in chat in at most 5 lines**: the artifact link (or the local path), one
   sentence on what the document proposes or reports, the number of open questions, and what
   you need from the user (approval, answers). Never repeat the document's content in chat;
   the page is the deliverable.

## The review loop

Feedback arrives as comments on the artifact (read them with the artifact comments tool; load it
through tool search if it's deferred), as pasted feedback (the page's **Copy feedback for the
agent** puts the answers, per-section comments and Approve / Request changes verdict on the
clipboard as a block starting `Feedback on <kind>:` / `Feedback do <kind>:`), or in plain chat.
Whichever way:

1. Answers to open questions become decisions: move each one out of the Open questions section into
   the body as settled prose or a `callout decision`.
2. Edit the **local file**, the source of truth, never only the artifact. Keep the document
   standalone: no "as discussed", "changed after feedback", "in the previous version".
3. Set the header `status`: `approved` when the user approved, `draft` while changes are pending.
4. Run `check`, publish again to the **same** artifact and `register` (or `open` in local mode).
   Reply with a short list of what changed.

## Boards: pages that become pictures

A **board** is a page of picture panels, made to be turned into PNGs for a place that can't
show HTML: a README, a pull request, slides, a chat. Each `<section id="…">` on it is one
picture. It uses the same styles as the documents, so the pictures look like the pages.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" new board readme --title "reportgen README"   # docs/visual/board/readme.html
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" check docs/visual/board/readme.html
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/vdoc.py" render docs/visual/board/readme.html --picture
```

- A board has no feedback bar and no date in its name: it is the
  source of the pictures, edited and rendered again whenever they need to change.
- Write one `<section id="hero">` per picture, built from the board blocks of `blocks/`
  (`hero.md`, `flow.md`, `cards.md`, `versus.md`, `pick.md`, `settings.md`, `strip.md`) and any other block. A section is about one screen at most.
- `render` writes `img/<board>/<id>-light.png` and `<id>-dark.png` next to the board, at 2x,
  trimmed to the card with a transparent margin. `--only ID…` renders some of them,
  `--picture` prints a `<picture>` snippet for each that switches with the reader's theme.
- **Look at every picture** after rendering (open the PNG): a cut-off bottom (`render`
  warns), a card alone in a row (`--cols`), text that wraps badly.
- Pictures are rendered with Firefox or Chrome.

`vdoc.py shot` takes the same options for any suwagent page: `--only <id or data-role>`
shoots one section of a page (`--only acceptance`, `--only done`), `--theme light|dark|both`, `--scale`, `--crop`.

## Older pages

A page carries its own copy of the template's CSS and JS, so it keeps working on its own and
doesn't change when the plugin does. To give an older page the current blocks and fixes,
run `vdoc.py refresh <page>`: it swaps the frame for the current template's and keeps the
`<html>` tag, the title and the content. Pages have one centred column and no table of
contents; a refreshed older page loses its side contents too.
