"""`check` renders the page in a headless browser, with every <details> and popover open, and fails when something
sticks out of its box; with no browser it says the layout was not checked and does not fail."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import os
import re
import subprocess
import sys
import tempfile
import unittest

from test_kinds import VDOC, new_page, vdoc

sys.path.insert(0, str(VDOC.parent))
from vdoc import installed_browser  # noqa: E402

CHIPS = ('<span class="tag" style="white-space:nowrap">AC-export-csv-12 waits for its test</span> '
         '<span class="tag" style="white-space:nowrap">AC-export-csv-13 waits for its test</span>')
FIXED_CHIPS = CHIPS.replace("white-space:nowrap", "white-space:normal")


def popover(chips):
    return (f'<button popovertarget="ids">ids</button>'
            f'<div id="ids" popover style="width:10em;padding:8px">{chips}</div>')


def details(chips):
    return f'<details><summary>ids</summary><div style="width:10em">{chips}</div></details>'


def check_with(extra):
    root, page, _ = new_page("plan")
    text = re.sub(r'(<section data-role="approach">.*?)(</section>)', lambda m: m[1] + f"<p>{extra}</p>" + m[2],
                  page.read_text(encoding="utf-8"), count=1, flags=re.S)
    page.write_text(text, encoding="utf-8")
    return vdoc("check", str(page), cwd=root)


@unittest.skipUnless(installed_browser(), "no headless browser installed")
class LayoutInABrowser(unittest.TestCase):
    def test_nowrap_chips_overflowing_a_fixed_width_popover_fail(self):
        checked = check_with(popover(CHIPS))
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertRegex(checked.stdout, r'ERROR span\.tag "AC-export-csv-12 waits for its test" is cut off by div#ids "[^"]*" by \d+ px')

    def test_the_same_chips_wrapping_inside_the_popover_pass(self):
        checked = check_with(popover(FIXED_CHIPS))
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertNotIn("layout", checked.stdout)

    def test_an_overflow_inside_a_closed_details_is_found(self):
        checked = check_with(details(CHIPS))
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn("sticks out of div", checked.stdout)


class LayoutWithoutABrowser(unittest.TestCase):
    def test_no_browser_says_the_layout_was_not_checked_and_does_not_fail(self):
        root, page, _ = new_page("plan")
        env = {**os.environ, "PATH": tempfile.mkdtemp(prefix="no-browser-")}
        checked = subprocess.run([sys.executable, str(VDOC), "check", str(page)], cwd=root, env=env,
                                 capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn("WARN  layout not checked: no headless browser", checked.stdout)


if __name__ == "__main__":
    unittest.main()
