"""A roadmap is the goals of a project only, in a fixed order: `new roadmap` lays out where to and what is fixed, then
the road; `check` refuses a road with no goal, with no goal or two goals marked now, or with goals out of order."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import re
import unittest

from test_kinds import ROLE_RE, new_page, vdoc


def goal(state):
    return f'<li class="{state}"><span class="dot"></span><span class="state">S</span><h3>The user can do X.</h3></li>'


def check_with(states):
    root, page, _ = new_page("roadmap")
    road = f'<section data-role="road"><h2>Cele</h2><ol class="road">{"".join(goal(s) for s in states)}</ol></section>'
    text = re.sub(r'<section data-role="road">.*?</section>', lambda m: road, page.read_text(encoding="utf-8"), count=1, flags=re.S)
    page.write_text(text, encoding="utf-8")
    return vdoc("check", str(page), cwd=root)


class RoadmapKind(unittest.TestCase):
    def test_a_new_roadmap_lays_out_where_to_then_the_road_and_passes(self):
        root, page, content = new_page("roadmap")
        self.assertEqual(["goal", "road"], ROLE_RE.findall(content))
        self.assertNotIn('class="route"', content, "each goal is written once, on the road")
        self.assertIn('<ol class="road">', content)
        checked = vdoc("check", str(page), cwd=root)
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertNotIn("WARN", checked.stdout)

    def test_goals_in_order_with_one_now_pass(self):
        checked = check_with(["done", "done", "now", "next", "later"])
        self.assertEqual(0, checked.returncode, checked.stdout)

    def test_exactly_one_goal_is_now(self):
        for states in (["done", "next"], ["now", "now", "next"]):
            with self.subTest(states=states):
                checked = check_with(states)
                self.assertEqual(1, checked.returncode, checked.stdout)
                self.assertIn('goals marked "now" (wanted 1)', checked.stdout)

    def test_goals_out_of_order_fail(self):
        checked = check_with(["now", "done", "next"])
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn("the road's goals come in this order: done, now, next, later (found: now, done, next)", checked.stdout)

    def test_a_road_without_goals_fails(self):
        checked = check_with([])
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn("has no <ol class=\"road\"> of goals", checked.stdout)


if __name__ == "__main__":
    unittest.main()
