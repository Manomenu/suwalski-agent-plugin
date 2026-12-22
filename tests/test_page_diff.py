"""A page that changed against the repository's base branch gets, from vdoc.py check, a copy to publish with what the
reader reads marked: words added in <ins>, words lost in <del>, and a button that turns the marks on. A change of the
page's layout alone marks nothing, and a Mermaid flowchart is compared by its source. The base is the branch named by
`git config suwagent.diffBase`, else the remote's default branch, else main or master; on the base branch itself the
page is compared with its previous version."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import importlib.util
import re
import subprocess
import unittest
from pathlib import Path

from test_kinds import VDOC, new_page, vdoc

vdoc_spec = importlib.util.spec_from_file_location("vdoc", VDOC)
vdoc_module = importlib.util.module_from_spec(vdoc_spec)
vdoc_spec.loader.exec_module(vdoc_module)

spec = importlib.util.spec_from_file_location("pagediff", VDOC.parent / "pagediff.py")
pagediff = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pagediff)

LIST = "<ul class=\"leads\"><li><b>Reports are sent.</b> Every Monday at 8.</li><li><b>Old rows go.</b> After 90 days.</li></ul>"
COLUMNS = ("<div class=\"cols\"><ul class=\"leads\"><li><b>Reports are sent.</b> Every Monday at 8.</li></ul>"
           "<ul class=\"leads\"><li><b>Old rows go.</b> After 90 days.</li></ul></div>")


def git(root, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=root, check=True, capture_output=True)


def with_body(page, body):
    text = page.read_text(encoding="utf-8")
    body = ('<header class="doc-head"><span class="doc-kind">Plan</span><h1>Eksport CSV</h1></header>'
            f'<section data-role="goal"><h2>Goal</h2><p>Reports reach the team.</p>{body}</section>'
            '<section data-role="approach"><h2>Approach</h2><p>A job sends them.</p></section>'
            '<section data-role="choices"><h2>Choices</h2><p>Email over chat.</p></section>')
    page.write_text(re.sub(r"(<!-- CONTENT START -->).*?(<!-- CONTENT END -->)", lambda m: m[1] + body + m[2], text,
                           flags=re.S), encoding="utf-8")


def repo_on(branch, body):
    root, page, _ = new_page("plan")
    git(root, "checkout", "-q", "-b", branch)
    with_body(page, body)
    git(root, "add", ".")
    git(root, "commit", "-qm", "page")
    return root, page


def published(root, page):
    """The copy check names to publish, as text, or None when it names none."""
    out = vdoc("check", str(page), cwd=root)
    assert out.returncode == 0, out.stdout + out.stderr
    line = re.search(r"^PUBLISH .*?: (\S+)", out.stdout, re.M)
    return Path(line[1]).read_text(encoding="utf-8") if line else None


FOLDED = ('<details><summary>Notes</summary><p>Rows are kept for 90 days.</p></details>'
          '<details><summary>Untouched</summary><p>Nothing here changes.</p></details>')

CLICK_TWICE = """<script>
const folds = () => [...document.querySelectorAll("main details")].map(d => d.open);
const toggle = document.querySelector(".vd-toggle .on");
toggle.click(); const on = folds();
toggle.click(); const off = folds();
fetch("/done", { method: "POST", body: JSON.stringify({ on, off }) });
</script>"""

WALK = """<script>
const bar = document.querySelector(".vd-toggle"), at = () => [document.querySelector(".vd-at")?.textContent ?? null, bar.querySelector(".n").textContent];
const click = name => { bar.querySelector(name).click(); return at(); };
bar.querySelector(".on").click();
const steps = [click(".earlier"), click(".next"), click(".next")];
document.querySelector("main details").open = false;
steps.push(click(".next"), click(".earlier"));
const open = document.querySelector("main details").open;
bar.querySelector(".on").click();
fetch("/done", { method: "POST", body: JSON.stringify({ steps, open, off: at() }) });
</script>"""


def folds_after_toggling(page_text, script=CLICK_TWICE):
    """Which <details> are open with the toggle on, and again after it is turned off, in a headless browser."""
    page = page_text.replace("</body>", script + "</body>", 1).encode("utf-8")
    answer, _ = vdoc_module.browser_answer(lambda path: ("text/html", page) if path == "/" else None, "the toggle test")
    return answer


class ChangedText(unittest.TestCase):
    def test_a_changed_word_is_marked_where_it_stands_against_main(self):
        root, page = repo_on("main", LIST)
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, LIST.replace("Every Monday", "Every Friday"))
        copy = published(root, page)
        self.assertIn('<del class="vd">Monday</del><ins class="vd">Friday</ins>', copy)
        self.assertIn("Changes against main", copy)
        self.assertIn('id="vd-script"', copy)

    def test_the_copy_is_never_in_the_working_tree(self):
        root, page = repo_on("main", LIST)
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, LIST + "<p>A new paragraph.</p>")
        self.assertIn('<ins class="vd">A new paragraph.</ins>', published(root, page))
        status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=root,
                                capture_output=True, text=True).stdout
        self.assertEqual(status.split(), ["M", page.relative_to(root).as_posix()])

    def test_a_removed_paragraph_comes_back_struck_through_as_a_block(self):
        root, page = repo_on("main", LIST + "<p>Kept.</p><p>Removed for good.</p>")
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, LIST + "<p>Kept.</p>")
        self.assertIn('<del class="vd vd-block">Removed for good.</del>', published(root, page))


    @unittest.skipUnless(vdoc_module.installed_browser(), "no headless browser installed: the toggle is not tested")
    def test_the_toggle_opens_each_folded_section_with_a_change_and_folds_it_again_when_off(self):
        root, page = repo_on("main", LIST + FOLDED)
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, LIST + FOLDED.replace("90 days", "30 days"))
        self.assertEqual({"on": [True, False], "off": [False, False]}, folds_after_toggling(published(root, page)))

    @unittest.skipUnless(vdoc_module.installed_browser(), "no headless browser installed: the arrows are not tested")
    def test_the_arrows_walk_the_changes_both_ways_round_past_hidden_ones_and_open_a_folded_one(self):
        was = LIST + FOLDED + "<p hidden>Hidden one.</p><p>Last one.</p>"
        root, page = repo_on("main", was)
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, was.replace("kept for 90", "kept for 30").replace("Hidden one", "Hidden two").replace("Last one", "Last two")
                  .replace("Every Monday", "Every Friday"))
        walked = folds_after_toggling(published(root, page), WALK)
        self.assertEqual([["two.", "4 / 4"], ["Friday", "1 / 4"], ["30", "2 / 4"], ["two.", "4 / 4"], ["30", "2 / 4"]], walked["steps"])
        self.assertEqual((True, [None, "4"]), (walked["open"], walked["off"]))


class NothingToMark(unittest.TestCase):
    def test_a_list_turned_into_two_columns_with_the_same_words_marks_nothing(self):
        root, page = repo_on("main", LIST)
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, COLUMNS)
        self.assertIsNone(published(root, page))

    def test_a_page_the_base_never_had_gets_no_copy(self):
        root, page, _ = new_page("plan")
        git(root, "checkout", "-q", "-b", "main")
        (root / "README").write_text("x")
        git(root, "add", "README")
        git(root, "commit", "-qm", "start")
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, LIST)
        self.assertIsNone(published(root, page))


class WhichBase(unittest.TestCase):
    def test_a_configured_branch_wins_over_main(self):
        root, page = repo_on("main", LIST)
        git(root, "checkout", "-q", "-b", "dev")
        with_body(page, LIST.replace("90 days", "30 days"))
        git(root, "commit", "-qam", "dev")
        git(root, "checkout", "-q", "-b", "feature")
        with_body(page, LIST.replace("90 days", "60 days"))
        git(root, "config", "suwagent.diffBase", "dev")
        copy = published(root, page)
        self.assertIn('<del class="vd">30</del><ins class="vd">60</ins>', copy)
        self.assertIn("Changes against dev", copy)

    def test_the_remotes_default_branch_is_the_base_whatever_its_name(self):
        remote, _ = repo_on("trunk", LIST)
        root = Path(str(remote) + "-clone")
        subprocess.run(["git", "clone", "-q", str(remote), str(root)], check=True)
        git(root, "checkout", "-q", "-b", "feature")
        page = root / "docs" / "visual" / "plan" / "2026-12-05-export-csv.html"
        with_body(page, LIST.replace("Every Monday", "Every Friday"))
        self.assertIn("Changes against trunk", published(root, page))

    def test_on_the_base_branch_the_page_is_compared_with_its_previous_version(self):
        root, page = repo_on("main", LIST)
        with_body(page, LIST.replace("Every Monday", "Every Friday"))
        git(root, "commit", "-qam", "friday")
        copy = published(root, page)
        self.assertIn('<del class="vd">Monday</del><ins class="vd">Friday</ins>', copy)
        self.assertIn("Changes against the previous version", copy)


class MovedAndPictures(unittest.TestCase):
    def test_a_moved_paragraph_is_marked_moved_where_it_now_stands_and_only_a_pointer_stays_behind(self):
        body = pagediff.mark_text(
            "<p>Reports reach the team.</p><p>The export covers every report of the team in one file.</p><p>Middle.</p>",
            "<p>Reports reach the team.</p><p>Middle.</p><p>The export covers every report of the team in one CSV file.</p>")
        self.assertIn('<ins class="vd vd-moved">The export covers every report of the team in one', body)
        self.assertIn('<ins class="vd">CSV ', body)
        self.assertIn('<span class="vd-moved-from">moved down ↓</span>', body)
        self.assertNotIn("<del", body.split("vd-moved-from")[0])

    def test_a_new_picture_is_framed_and_a_lost_one_comes_back_from_the_old_version(self):
        files = {("old", "img/old.png"): b"old picture", ("new", "img/new.png"): b"new picture"}
        body = pagediff.mark_text('<p>Screens.</p><figure><img src="img/old.png" alt="Old"></figure>',
                                  '<p>Screens.</p><figure><img src="img/new.png" alt="New"></figure>',
                                  lambda side, src: files.get((side, src)))
        self.assertIn('<img data-vd-media="added" src="img/new.png"', body)
        self.assertIn('<span class="vd-lost-media"><img src="data:image/png;base64,b2xkIHBpY3R1cmU="', body)

    def test_a_picture_replaced_under_the_same_name_is_a_change(self):
        files = {("old", "img/a.png"): b"before", ("new", "img/a.png"): b"after"}
        body = pagediff.mark_text('<p>Screen.</p><img src="img/a.png" alt="A">', '<p>Screen.</p><img src="img/a.png" alt="A">',
                                  lambda side, src: files.get((side, src)))
        self.assertIn('data-vd-media="added"', body)
        self.assertIn("vd-lost-media", body)

    def test_the_same_picture_marks_nothing(self):
        same = '<p>Screen.</p><img src="img/a.png" alt="A">'
        self.assertEqual(same, pagediff.mark_text(same, same, lambda side, src: b"same"))


class Sequences(unittest.TestCase):
    OLD = ("sequenceDiagram\n  participant U as User\n  participant A as App\n  participant M as Mail\n"
           "  U->>A: Export CSV\n  A-->>U: file\n  A->>M: email")
    NEW = ("sequenceDiagram\n  participant U as User\n  participant A as App\n  participant Q as Queue\n"
           "  U->>A: Export report\n  A->>Q: queue export\n  A-->>U: file")

    def test_new_and_lost_participants_and_messages_and_a_relabelled_message_are_banded(self):
        marked = pagediff.mark_sequence(self.OLD, self.NEW, pagediff.LABELS["en"]).splitlines()
        green, red, orange = pagediff.ADDED_BG, pagediff.LOST_BG, pagediff.CHANGED_BG
        self.assertEqual(marked[marked.index("  participant Q as Queue") - 1], f"  box {green} new")
        self.assertEqual(marked[marked.index("  participant M as Mail") - 1], f"  box {red} removed")
        self.assertEqual(marked[marked.index("  U->>A: Export report (was: Export CSV)") - 1], f"  rect {orange}")
        self.assertEqual(marked[marked.index("  A->>Q: queue export") - 1], f"  rect {green}")
        self.assertEqual(marked[marked.index("  A->>M: ✕ email") - 1], f"  rect {red}")
        self.assertNotEqual(marked[marked.index("  A-->>U: file") - 1].split()[0], "rect")

    def test_the_same_sequence_marks_nothing(self):
        self.assertIsNone(pagediff.mark_sequence(self.NEW, self.NEW, pagediff.LABELS["en"]))


class OtherDiagrams(unittest.TestCase):
    def test_a_changed_diagram_of_another_kind_shows_its_old_and_new_drawing_side_by_side(self):
        def figure(code):
            return (f'<figure class="diagram" data-mermaid="k"><svg>{code}</svg>'
                    f'<script type="text/x-mermaid" data-caption="States">\n{code}\n</script></figure>')
        old, new = figure("stateDiagram-v2\n  [*] --> Waits"), figure("stateDiagram-v2\n  [*] --> Runs")
        body = pagediff.mark_diagrams(old, new)
        was = re.search(r'<div class="vd-was">(.*?)</div><template', body, re.S)[1]
        self.assertIn('<div class="vd-before" data-vd="before">' + old, was)
        self.assertIn('<div class="vd-after" data-vd="after">' + new, was)


class Flowcharts(unittest.TestCase):
    OLD = "flowchart TB\n  A[Order] -->|has| B[Line]\n  A -->|paid by| C[Payment]"
    NEW = "flowchart TB\n  A[Order] -->|has| B[Line item]\n  A -->|ships as| D[Parcel]"

    def test_new_lost_and_renamed_nodes_and_arrows_are_styled_on_the_diagram_itself(self):
        marked = pagediff.mark_flowchart(self.OLD, self.NEW)
        self.assertIn("class D vdAdd", marked)
        self.assertIn("class C vdDel", marked)
        self.assertIn("class B vdChg", marked)
        self.assertIn("A -->|paid by| C[Payment]", marked)
        self.assertRegex(marked, r"linkStyle 1 stroke:#2b8a3e")
        self.assertRegex(marked, r"linkStyle 2 stroke:#c92a2a")

    def test_the_same_drawing_marks_nothing(self):
        self.assertIsNone(pagediff.mark_flowchart(self.NEW, self.NEW + "\n"))


if __name__ == "__main__":
    unittest.main()
