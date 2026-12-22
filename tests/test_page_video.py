"""A recording on a phone: the frame the reader's app opens a page in refuses full screen, so the page has its own way
to fill the window with the whole recording, and a phone on its side does not lose half its height to the feedback bar."""
import unittest

from test_annotate import BROWSER
from test_diagrams import TEMPLATE, vdoc_module

BODY = """<section><h2>Recording</h2><p>One.</p><div class="media-pair"><figure class="media after">
<video controls width="960" height="600"></video><figcaption>After</figcaption></figure></div></section>"""
WALK = """<script type="module">
  const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); };
  const video = document.querySelector("video"), out = [];
  const state = () => out.push({ video: box(video), window: [0, 0, document.documentElement.clientWidth, innerHeight],
    top: document.elementFromPoint(innerWidth / 2, innerHeight - 5) === video, close: document.querySelectorAll(".video-close").length,
    bar: getComputedStyle(document.querySelector(".feedback-bar")).position, cut: [...document.querySelectorAll(".feedback-bar button")].filter(b => b.getBoundingClientRect().right > document.documentElement.clientWidth).length, open: document.querySelectorAll(".video-open").length });
  state();
  for (const step of [STEPS]) { step(); await new Promise(r => setTimeout(r, 100)); state(); }
  fetch("/done", { method: "POST", body: JSON.stringify(out) });
</script>"""
OPEN = "() => document.querySelector('.video-open').click()"
CLOSE = "() => document.querySelector('.video-close').click()"
ESCAPE = "() => dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))"
SIDEWAYS, NARROW, DESK = (900, 400), (500, 900), (1280, 900)


@BROWSER
class PageVideo(unittest.TestCase):
    def walk(self, size, *steps, fullscreen=False):
        refuse = f"<script>Object.defineProperty(document, 'fullscreenEnabled', {{ value: {str(fullscreen).lower()} }})</script>"
        text = TEMPLATE.read_text(encoding="utf-8").replace("<!-- CONTENT START -->\n", f"<!-- CONTENT START -->\n{refuse}{BODY}")
        head, tail = text.rsplit("</body>", 1)
        text = head + WALK.replace("STEPS", ",".join(steps)) + "</body>" + tail
        answer, name = vdoc_module.browser_answer({"/": ("text/html; charset=utf-8", text.encode())}.get, "the recording", size=size, timeout=30)
        self.assertIsNotNone(answer, f"{name} answered nothing")
        return answer

    def test_without_full_screen_the_recording_fills_the_window_and_comes_back(self):
        for shut in (CLOSE, ESCAPE):
            rest, large, back = self.walk(DESK, OPEN, shut)
            self.assertEqual(large["window"], large["video"])
            self.assertTrue(large["top"], "something covers the recording")
            self.assertEqual(1, large["close"])
            self.assertEqual((rest["video"], 0), (back["video"], back["close"]))

    def test_with_full_screen_the_player_needs_no_second_button(self):
        self.assertEqual(0, self.walk(DESK, fullscreen=True)[0]["open"])

    def test_the_feedback_bar_leaves_a_phone_on_its_side_its_height(self):
        self.assertEqual("static", self.walk(SIDEWAYS)[0]["bar"])
        self.assertEqual("fixed", self.walk(DESK)[0]["bar"])

    def test_a_narrow_window_cuts_no_button_of_the_feedback_bar(self):
        self.assertEqual(0, self.walk(NARROW)[0]["cut"])


if __name__ == "__main__":
    unittest.main()
