"""A screenshot explains itself: vdoc.py check refuses one without notes on it, and the page draws the frames, numbers
and arrows from the places the notes name, at any width and also in a figure that is shown later."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import re
import struct
import unittest

from test_annotate import BROWSER
from test_diagrams import TEMPLATE, vdoc_module
from test_kinds import new_page, vdoc


def png(width, height):
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", width, height) + b"\x08\x06\x00\x00\x00"


def noted(notes, cls="noted", src="img/a.png"):
    items = "".join(f'<li data-at="{at}">{text}</li>' for at, text in notes)
    return f'<figure class="{cls}"><img src="{src}" alt="A"><ol>{items}</ol><figcaption>A</figcaption></figure>'


GOOD = ("10 10 200 40", "<b>New:</b> you press it, the code saves the list.")


class NotedCheck(unittest.TestCase):
    def check(self, figure, kind="plan"):
        root, page, _ = new_page(kind)
        (page.parent / "img").mkdir()
        (page.parent / "img" / "a.png").write_bytes(png(800, 500))
        text = page.read_text(encoding="utf-8")
        page.write_text(re.sub(r"(<!-- CONTENT START -->).*?(<!-- CONTENT END -->)",
                               lambda m: f"{m[1]}<section><h2>Look</h2>{figure}</section>{m[2]}", text, flags=re.S), encoding="utf-8")
        return vdoc("check", str(page), cwd=root).stdout

    def test_a_screenshot_with_notes_passes(self):
        out = self.check(noted([GOOD]))
        self.assertNotIn("screenshot", out)

    def test_every_page_that_shows_screens_refuses_one_without_notes(self):
        for kind in ("plan", "proof", "prototype", "recap"):
            with self.subTest(kind=kind):
                self.assertIn("screenshot img/a.png has no notes on it", self.check('<figure><img src="img/a.png" alt="A"></figure>', kind))

    def test_a_screenshot_may_say_why_it_needs_no_notes(self):
        self.assertNotIn("has no notes", self.check('<img data-plain="the unchanged screen" src="img/a.png" alt="A">'))
        self.assertIn("has no notes", self.check('<img data-plain="" src="img/a.png" alt="A">'))

    def test_what_a_note_may_not_be(self):
        cases = {
            "has 0 notes (wanted 1-6)": [],
            "has 7 notes (wanted 1-6)": [GOOD] * 7,
            "has 13 words (max 12": [("0 0 9 9", "<b>New:</b> " + "word " * 13)],
            'needs data-at="x y width height"': [("10 10", "Short.")],
            "leaves the picture, which is 800x500": [("700 10 200 40", "Short.")],
        }
        for message, notes in cases.items():
            with self.subTest(message=message):
                self.assertIn(message, self.check(noted(notes)))


SVG = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='800' height='500'%3E%3Crect width='800' height='500' fill='gray'/%3E%3C/svg%3E"
WALK = """<script type="module">
  const read = () => [...document.querySelectorAll(".noted")].map(f => { const i = f.querySelector("img").getBoundingClientRect(), o = f.querySelector("ol").getBoundingClientRect();
    return { drawn: f.classList.contains("drawn"), beside: o.left >= i.right, under: o.top >= i.bottom, picture: i.width,
      wide: f.scrollWidth > f.clientWidth + 1, shapes: f.querySelectorAll("svg *").length }; });
  await new Promise(r => setTimeout(r, 400));
  document.querySelector("#late").hidden = false;
  await new Promise(r => setTimeout(r, 400));
  fetch("/done", { method: "POST", body: JSON.stringify(read()) });
</script>"""


@BROWSER
class NotedDrawing(unittest.TestCase):
    def draw(self, size):
        one = noted([GOOD, ("300 300 90 90", "<b>Change:</b> second.")], src=SVG)
        body = f'<section><h2>Look</h2>{one}<div class="media-pair">{one.replace("noted", "media after noted", 1)}<figure class="media before"></figure></div><div id="late" hidden>{one}</div></section>'
        head, tail = TEMPLATE.read_text(encoding="utf-8").replace("<!-- CONTENT START -->\n", f"<!-- CONTENT START -->\n{body}").rsplit("</body>", 1)
        answer, name = vdoc_module.browser_answer({"/": ("text/html; charset=utf-8", (head + WALK + "</body>" + tail).encode())}.get, "the notes", size=size, timeout=30)
        self.assertIsNotNone(answer, f"{name} answered nothing")
        self.assertTrue(all(f["shapes"] and not f["wide"] and f["picture"] > 100 for f in answer), answer)
        return answer

    def test_a_wide_window_puts_the_notes_beside_the_picture_also_when_shown_later(self):
        alone, _, late = self.draw((1280, 900))
        self.assertTrue(alone["drawn"] and alone["beside"], alone)
        self.assertTrue(late["drawn"] and late["beside"], late)

    def test_a_phone_or_a_narrow_column_puts_them_under_it(self):
        self.assertTrue(all(f["under"] and not f["drawn"] for f in self.draw((500, 900))))
        self.assertTrue(self.draw((1280, 900))[1]["under"])


if __name__ == "__main__":
    unittest.main()
