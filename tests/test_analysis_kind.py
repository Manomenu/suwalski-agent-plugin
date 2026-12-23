"""An analysis opens with its verdict and takes one path: the idea through The Algorithm and a comparison, or a known solution
judged against the goals. `check` refuses both paths or none, a goal nobody set, and an Algorithm with a step missing."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import re
import unittest

from test_kinds import ROLE_RE, new_page, vdoc

SECTION = r'<section data-role="{}">.*?</section>\n*'


def check(change):
    root, page, _ = new_page("analysis")
    text = page.read_text(encoding="utf-8")
    changed = change(text)
    assert changed != text, "the change under test did not touch the page"
    page.write_text(changed, encoding="utf-8")
    return vdoc("check", str(page), cwd=root)


def without(text, *roles):
    for role in roles:
        text = re.sub(SECTION.format(role), "", text, count=1, flags=re.S)
    return text


def as_analogy(text):
    """The page after its author took the skeleton's analogy path, exactly as its comment offers it."""
    return re.sub(r'<!-- The analogy path.*?(<section data-role="analogy">.*?</section>)\s*-->', r"\1",
                  without(text, "assumptions", "algorithm", "compare"), flags=re.S)


class AnalysisKind(unittest.TestCase):
    def refused(self, change, message):
        checked = check(change)
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn(message, checked.stdout)

    def test_a_new_analysis_opens_with_the_verdict_and_passes(self):
        root, page, content = new_page("analysis")
        shown = re.sub(r"<!--.*?-->", "", content, flags=re.S)
        self.assertEqual(["verdict", "goal", "assumptions", "algorithm", "compare"], ROLE_RE.findall(shown))
        checked = vdoc("check", str(page), cwd=root)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertNotIn("WARN", checked.stdout)

    def test_the_analogy_path_of_the_skeleton_passes_without_the_algorithm(self):
        checked = check(as_analogy)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertNotIn("WARN", checked.stdout)

    def test_both_paths_or_none_are_refused(self):
        self.refused(lambda t: t.replace("<!-- CONTENT END -->", '<section data-role="analogy"><h2>A</h2></section><!-- CONTENT END -->'),
                     "an analysis takes one path")
        self.refused(lambda t: without(t, "assumptions", "algorithm", "compare"), 'needs <section data-role="algorithm">')

    def test_the_verdict_comes_before_the_goals(self):
        def swapped(text):
            verdict = re.search(SECTION.format("verdict"), text, re.S)[0]
            return text.replace(verdict, "").replace('<section data-role="assumptions">', verdict + '<section data-role="assumptions">')
        self.refused(swapped, "sections come in this order: verdict, goal")

    def test_a_goal_without_an_author_is_refused(self):
        self.refused(lambda t: re.sub(r'<p class="by">.*?</p>', "", t, count=1), "has no author")
        self.refused(lambda t: re.sub(r'(<p class="by"><b>[^<]*</b>).*?</p>', r"\1</p>", t, count=1), "has no author")

    def test_every_goal_needs_its_own_author(self):
        self.refused(lambda t: t.replace('<h3 class="goal">', '<h3 class="goal">Cel bez autora.</h3>\n<h3 class="goal">', 1),
                     'the goal "Cel bez autora." has no author')

    def test_an_algorithm_with_a_step_missing_or_out_of_order_is_refused(self):
        self.refused(lambda t: t.replace("<h3>2. Delete", "<h3>Delete"), "(found: 1, 3, 4, 5)")
        self.refused(lambda t: t.replace("<h3>1. ", "<h3>X. ").replace("<h3>5. ", "<h3>1. ").replace("<h3>X. ", "<h3>5. "),
                     "(found: 5, 2, 3, 4, 1)")

    def test_a_requirement_and_a_constraint_are_kinds_of_fact_only_here(self):
        for note in ("Wymaganie: Ty, bo liczysz uwagę", "Ograniczenie: umowa dostawcy"):
            with self.subTest(note=note):
                self.assertNotIn("opens with no kind", check(lambda t: t.replace("Fact: its source", note)).stdout)
        root, page, _ = new_page("plan")
        page.write_text(page.read_text(encoding="utf-8").replace("Fact: its source", "Wymaganie: Ty"), encoding="utf-8")
        self.assertIn("opens with no kind", vdoc("check", str(page), cwd=root).stdout)


if __name__ == "__main__":
    unittest.main()
