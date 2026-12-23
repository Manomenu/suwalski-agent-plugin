"""vdoc.py knows the proof kind: `new proof` creates the page in docs/visual/proof/, `check` needs situation, task, action, result and remaining in that order (no verdict section, no <details>), warns when the page is not light, and lists its media. No page kind has a table of contents."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VDOC = Path(__file__).resolve().parent.parent / "plugins" / "suwagent" / "scripts" / "vdoc.py"
TEMPLATE = VDOC.parent.parent / "shared" / "template.html"


def vdoc(*args, cwd):
    return subprocess.run([sys.executable, str(VDOC), *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")


def sec(role, inner="<p>x</p>"):
    return f'<section data-role="{role}"><h2>H</h2>{inner}</section>\n'


SITUATION, ACTION, REMAINING = sec("situation"), sec("action"), sec("remaining", "<p>Nic.</p>")
TASK = sec("task", '<p><b>Cel:</b> x.</p><ul class="leads"><li><b>Stałe.</b><span class="note">Fakt: spec</span></li></ul>')
HEADER = '<header class="doc-head"><span class="doc-kind">PR proof</span><h1>T</h1><ul class="marks"><li class="mark holds">gate 1/1</li></ul></header>\n'


def result(inner="<p>Before and after.</p><table><tr><td>5/17</td><td>15/17</td></tr></table>"):
    return sec("result", inner)


def star(res=None):
    return HEADER + SITUATION + TASK + ACTION + (res or result()) + REMAINING




def video(path, source):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", source, "-t", "3", "-c:v", "libvpx", "-y", str(path)], check=True)


class ProofPage:
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="vdoc-proof-"))
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        created = vdoc("new", "proof", "export-csv", "--title", "Export CSV proof", "--date", "2026-10-25", cwd=self.root)
        self.assertEqual(0, created.returncode, created.stderr)
        self.page = self.root / "docs" / "visual" / "proof" / "2026-10-25-export-csv.html"

    def fill(self, body):
        text = self.page.read_text(encoding="utf-8")
        self.page.write_text(re.sub(r"<!-- CONTENT START -->.*?<!-- CONTENT END -->",
                                    lambda m: f"<!-- CONTENT START -->\n{body}\n<!-- CONTENT END -->", text, flags=re.S), encoding="utf-8")


class ProofKind(ProofPage, unittest.TestCase):
    def test_new_proof_page_lands_in_its_folder(self):
        self.assertIn('data-kind="proof"', self.page.read_text(encoding="utf-8"))

    def test_new_proof_lays_out_the_five_parts_with_a_before_after_in_action(self):
        content = re.search(r"<!-- CONTENT START -->(.*?)<!-- CONTENT END -->", self.page.read_text(encoding="utf-8"), re.S)[1]
        self.assertEqual(["situation", "task", "action", "result", "remaining"],
                         re.findall(r'<section\b[^>]*data-role="([\w-]+)"', content))
        action = re.search(r'data-role="action".*?</section>', content, re.S)[0]
        self.assertIn('<div class="media-pair">', action)
        self.assertIn('<ul class="marks">', content)
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout)

    def test_check_warns_when_the_task_names_no_fixed_points(self):
        checked = self.check(HEADER + SITUATION + sec("task", "<p><b>Cel:</b> x.</p>") + ACTION + result() + REMAINING)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn('WARN  <section data-role="task"> names no facts', checked.stdout)

    def test_the_skeleton_judges_the_goal_in_its_marks_and_its_result(self):
        content = re.search(r"<!-- CONTENT START -->(.*?)<!-- CONTENT END -->", self.page.read_text(encoding="utf-8"), re.S)[1]
        self.assertIn('<li class="mark holds">goal reached</li>', content)
        result_part = re.search(r'<section data-role="result".*?</section>', content, re.S)[0]
        self.assertIn("<p><b>Goal reached.</b>", result_part)

    def test_the_skill_ships_a_bug_fix_as_the_bug_before_and_the_fix_after(self):
        skill = (VDOC.parent.parent / "skills" / "pr-proof" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("| a test added or changed that was red before the fix, specs not | bug fix |", skill)
        self.assertIn("no test was red before it is a\ncontradiction", skill)
        self.assertIn("A bug fix changes a spec only when the bug revealed a promise", skill)

    def check(self, body):
        self.fill(body)
        return vdoc("check", str(self.page), cwd=self.root)

    def test_check_accepts_a_star_page_in_order(self):
        checked = self.check(star())
        self.assertEqual(0, checked.returncode, checked.stdout + checked.stderr)
        self.assertNotIn("WARN", checked.stdout)

    def test_check_fails_without_the_required_sections(self):
        checked = self.check('<section data-role="scenario"><h2>Scenario</h2><p>x</p></section>')
        self.assertNotEqual(0, checked.returncode)
        for role in ("situation", "task", "action", "result", "remaining"):
            self.assertIn(f'data-role="{role}"', checked.stdout)

    def test_check_fails_when_result_comes_before_the_situation(self):
        checked = self.check(HEADER + result() + SITUATION + TASK + ACTION + REMAINING)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn("ERROR a proof page's sections come in this order: situation, task, action, result, remaining"
                      " (found: result, situation, task, action, remaining)", checked.stdout)

    def test_check_fails_when_remaining_is_not_last(self):
        self.assertNotEqual(0, self.check(HEADER + SITUATION + TASK + ACTION + REMAINING + result()).returncode)

    def test_check_fails_on_a_verdict_section(self):
        checked = self.check(sec("verdict") + star())
        self.assertNotEqual(0, checked.returncode)
        self.assertIn('ERROR a proof page has no <section data-role="verdict">: the state marks go in the header, under the title, and the story starts with the situation', checked.stdout)

    def test_check_fails_on_a_details_element(self):
        checked = self.check(HEADER + sec("situation", "<details><summary>S</summary><p>x</p></details>") + TASK + ACTION + result() + REMAINING)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn("ERROR a proof page has no <details>: every section is visible, and the reader asks for more in the conversation", checked.stdout)

    def test_check_warns_on_more_than_three_list_items(self):
        checked = self.check(HEADER + SITUATION + TASK + sec("action", "<ul><li>a</li><li>b</li><li>c</li><li>d</li></ul>") + result() + REMAINING)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn('WARN  <section data-role="action"> has 4 list items outside its evidence (max 3): keep the ones that matter', checked.stdout)

    def test_the_fixed_points_of_the_task_are_not_cut_to_a_count(self):
        checked = self.check(HEADER + SITUATION + sec("task", '<ul class="leads"><li>a</li><li>b</li><li>c</li><li>d</li></ul>') + ACTION + result() + REMAINING)
        self.assertNotIn("list items", checked.stdout)

    def test_check_warns_on_a_section_of_more_than_sixty_words(self):
        checked = self.check(HEADER + sec("situation", "<p>" + "word " * 70 + "</p>") + TASK + ACTION + result() + REMAINING)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn('WARN  <section data-role="situation"> has 71 words of prose (max 60): cut it to 1-3 short sentences', checked.stdout)

    def test_check_warns_when_the_result_has_no_evidence(self):
        checked = self.check(star(result("<p>Wszystko działa.</p>")))
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn('WARN  <section data-role="result"> has no evidence: show a media-pair (screenshots or video, before and after), a figure, a steps list or a table', checked.stdout)

    def test_check_does_not_limit_the_evidence_in_the_result(self):
        many = ("<p>Jeden.</p><table><tr><td>" + "cell " * 200 + "</td></tr></table><p>Dwa.</p><table><tr><td>b</td></tr></table>"
                '<p>Trzy.</p><ol class="steps"><li><p>a</p></li><li><p>b</p></li><li><p>c</p></li><li><p>d</p></li></ol>'
                '<p>Cztery.</p><div class="media-pair"><figure class="media after"><img data-plain="a page of text" src="x.png"><figcaption>' + "word " * 100 + "</figcaption></figure></div>")
        (self.page.parent / "x.png").write_bytes(b"x")
        checked = self.check(star(result(many.replace('src="x.png"', 'src="img/x.png"'))))
        self.assertNotIn("WARN", checked.stdout.replace("ERROR image img/x.png", ""))
        self.assertNotIn("list items", checked.stdout)

    def test_check_warns_on_a_paragraph_of_three_sentences(self):
        checked = self.check(star(result("<p>Raz. Dwa. Trzy zdania.</p><table><tr><td>a</td></tr></table>")))
        self.assertIn('WARN  <section data-role="result"> has a paragraph of 3 sentences (max 2): cut it to 1-2 short sentences', checked.stdout)

    def test_check_warns_on_a_long_list_in_the_result_outside_the_evidence(self):
        checked = self.check(star(result("<ul><li>a</li><li>b</li><li>c</li><li>d</li></ul><table><tr><td>a</td></tr></table>")))
        self.assertIn('WARN  <section data-role="result"> has 4 list items outside its evidence (max 3): keep the ones that matter', checked.stdout)

    def test_check_warns_when_the_prose_of_the_page_has_more_than_250_words(self):
        page = HEADER + "".join(sec(r, "<p>" + "word " * 50 + '</p><ul class="leads"><li>x</li></ul>') for r in ("situation", "task", "action", "result", "remaining"))
        checked = self.check(page)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertRegex(checked.stdout, r"WARN  the page has \d+ words of prose outside its evidence \(max 250\): a proof is read in a minute; the reader asks for the rest")

    def test_words_in_the_evidence_and_the_header_are_not_counted(self):
        table = "<table><tr><td>" + "cell " * 300 + "</td></tr></table>"
        checked = self.check(star(result("<p>Tabela.</p>" + table)))
        self.assertNotIn("words of prose", checked.stdout)

    def test_refresh_of_a_result_first_page_works_but_check_fails_on_its_order(self):
        old = HEADER + sec("verdict") + REMAINING + result() + ACTION + SITUATION + TASK
        self.fill(old)
        refreshed = vdoc("refresh", str(self.page), cwd=self.root)
        self.assertEqual(0, refreshed.returncode, refreshed.stderr)
        self.assertIn("<h2>H</h2>", self.page.read_text(encoding="utf-8"))
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn("come in this order", checked.stdout)

    def test_check_lists_media_under_img_and_media(self):
        (self.page.parent / "media").mkdir()
        (self.page.parent / "media" / "after.mp4").write_bytes(b"x")
        checked = self.check(star(result('<p>Po.</p><div class="media-pair"><figure class="media after">'
                  '<video controls preload="metadata" src="media/after.mp4"></video><figcaption>Po</figcaption>'
                  '</figure></div>')))
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertNotIn("WARN", checked.stdout)
        self.assertIn("media/after.mp4", checked.stdout)

    def test_check_rejects_a_missing_or_misplaced_video(self):
        checked = self.check(HEADER + sec("situation", '<video src="clip.mp4"></video>') + TASK + ACTION +
                             result('<video src="media/none.mp4"></video>') + REMAINING)
        self.assertNotEqual(0, checked.returncode)
        self.assertIn("clip.mp4", checked.stdout)
        self.assertIn("media/none.mp4", checked.stdout)

    def test_links_name_a_proof_sibling(self):
        sibling = self.root / "docs" / "visual" / "recap"
        created = vdoc("new", "recap", "export-csv", "--title", "Export", "--date", "2026-10-25", cwd=self.root)
        self.assertEqual(0, created.returncode, created.stderr)
        linked = vdoc("links", str(sibling / "2026-10-25-export-csv.html"), cwd=self.root)
        self.assertIn("nav proof", linked.stdout)
        self.assertIn("PR proof", linked.stdout)

    def test_template_has_the_media_pair_block_and_its_labels(self):
        text = TEMPLATE.read_text(encoding="utf-8")
        for needle in (".media-pair", ".media-toggle", 'before: "Przed"', 'after: "Po"', 'before: "Before"', 'after: "After"'):
            self.assertIn(needle, text)

    def test_the_calm_column_is_scoped_to_the_page_kinds(self):
        css = TEMPLATE.read_text(encoding="utf-8")
        calm = ':is([data-kind="proof"], [data-kind="recap"], [data-kind="spec"], [data-kind="plan"], [data-kind="prototype"], [data-kind="roadmap"], [data-kind="analysis"]) {'
        block = css[css.index(calm):css.index("\n}\n", css.index(calm))]
        for needle in ("& .layout { max-width: 808px; }",
                       "& main > section { background: none; border: 0; border-radius: 0; box-shadow: none;",
                       "& .doc-head { background: none; border: 0;"):
            self.assertIn(needle, block)
        rules = [line for line in css.splitlines() if "proof" in line and "{" in line]
        self.assertTrue(all(line.lstrip().startswith(('[data-kind="proof"]', calm, "/*")) for line in rules), rules)
        self.assertNotRegex(block, r"#[0-9a-fA-F]{3,8}\b|rgb\(")
        self.assertIn("if (!h || !commentable) return;", css)
        self.assertNotIn('[data-role="verdict"]', css)
        self.assertNotIn('[data-kind="proof"] details', css)

    def test_a_new_proof_page_has_no_table_of_contents(self):
        text = self.page.read_text(encoding="utf-8")
        self.assertNotIn('class="toc"', text)
        self.assertNotIn(".toc", text)


class NoTableOfContents(unittest.TestCase):
    """The side table of contents is gone from the template and from every kind made from it."""

    def test_no_kind_renders_a_table_of_contents(self):
        root = Path(tempfile.mkdtemp(prefix="vdoc-toc-"))
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        for kind in ("spec", "plan", "recap", "proof", "board"):
            with self.subTest(kind=kind):
                self.assertEqual(0, vdoc("new", kind, "demo", "--title", "Demo", "--date", "2026-10-25", cwd=root).returncode)
                made = next((root / "docs" / "visual" / kind).glob("*.html")).read_text(encoding="utf-8")
                self.assertIn(f'data-kind="{kind}"', made)
                for needle in ('class="toc"', ".toc", "table of contents", "S.contents", "Spis treści"):
                    self.assertNotIn(needle, made)
                self.assertIn(".layout { max-width: 970px;", made)

    def test_refresh_removes_the_table_of_contents_from_an_older_page(self):
        root = Path(tempfile.mkdtemp(prefix="vdoc-toc-"))
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        vdoc("new", "spec", "demo", "--title", "Demo", "--date", "2026-10-25", cwd=root)
        page = next((root / "docs" / "visual" / "spec").glob("*.html"))
        text = page.read_text(encoding="utf-8").replace('<main>', '<nav class="toc" aria-label="Contents"></nav>\n<main>', 1)
        page.write_text(text + "", encoding="utf-8")
        self.assertIn('class="toc"', page.read_text(encoding="utf-8"))
        self.assertEqual(0, vdoc("refresh", str(page), cwd=root).returncode)
        self.assertNotIn('class="toc"', page.read_text(encoding="utf-8"))


class PlainProof(ProofPage, unittest.TestCase):
    def test_check_refuses_file_names_in_the_text(self):
        for words in ("<p>Zmiana w <code>Threads.tsx</code>.</p>", "<p>Poprawka w pliku record/record.ts.</p>"):
            with self.subTest(words=words):
                self.fill(star(result(f"{words}<table><tr><td>1</td></tr></table>")))
                checked = vdoc("check", str(self.page), cwd=self.root)
                self.assertNotEqual(0, checked.returncode, checked.stdout)
                self.assertIn("a proof page names files", checked.stdout)

    def test_check_accepts_commands_and_code_in_the_text(self):
        self.fill(star(result("<p>Teraz <code>just tmux-dev start</code> startuje kontenery, a saveThesis() sprawdza długość.</p>"
                              "<table><tr><td>1</td></tr></table>")))
        checked = vdoc("check", str(self.page), cwd=self.root)
        self.assertEqual(0, checked.returncode, checked.stdout)


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg makes and reads the recordings")
class StillRecording(ProofPage, unittest.TestCase):
    def page_with(self, source):
        video(self.page.parent / "media" / "walk.webm", source)
        self.fill(star(result('<p>Przejście.</p><figure class="media after"><video controls src="media/walk.webm"></video>'
                              "<figcaption>Po</figcaption></figure>")))
        return vdoc("check", str(self.page), cwd=self.root)

    def test_check_refuses_a_recording_in_which_nothing_moves(self):
        checked = self.page_with("color=c=white:s=320x240:r=25")
        self.assertNotEqual(0, checked.returncode, checked.stdout)
        self.assertIn("the whole recording shows one still screen", checked.stdout)

    def test_check_accepts_a_recording_that_moves_only_late(self):
        checked = self.page_with("color=c=white:s=320x240:r=25:d=2[a];testsrc=s=320x240:r=25:d=1[b];[a][b]concat[out0]")
        self.assertEqual(0, checked.returncode, checked.stdout)

    def test_check_accepts_a_recording_that_moves(self):
        checked = self.page_with("testsrc=s=320x240:r=25")
        self.assertEqual(0, checked.returncode, checked.stdout)


if __name__ == "__main__":
    unittest.main()
