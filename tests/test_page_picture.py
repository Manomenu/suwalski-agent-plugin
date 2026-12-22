"""A click on a picture opens it over the page, with its notes: whole where that makes it larger, else near the spot that
was clicked; a second click changes between the two, and the page comes back as it was."""
import unittest

from test_annotate import BROWSER
from test_diagrams import TEMPLATE, vdoc_module
from test_noted import GOOD, SVG, noted

WALK = """<script type="module">
  const wait = () => new Promise(r => setTimeout(r, 250));
  const page = document.querySelector("main figure img"), out = [];
  const state = () => { const z = document.querySelector(".zoom"); if (!z) { out.push(null); return; }
    const i = z.querySelector("img").getBoundingClientRect(), o = z.querySelector("ol").getBoundingClientRect();
    out.push({ near: z.classList.contains("near"), larger: i.width > page.clientWidth * 1.2, frames: z.querySelectorAll("rect").length,
      notes: o.top >= 0 && o.bottom <= innerHeight + 1, cut: i.left < 0 || i.right > innerWidth + 1 }); };
  const press = (e, x, y) => { const r = e.getBoundingClientRect(); e.dispatchEvent(new MouseEvent("click", { bubbles: true, clientX: r.left + r.width * x, clientY: r.top + r.height * y })); };
  await wait(); press(page, .8, .5); await wait(); state();
  press(document.querySelector(".zoom img"), .8, .5); await wait(); state();
  dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" })); await wait(); state();
  press(page, .5, .5); await wait(); document.querySelector(".video-close").click(); state();
  fetch("/done", { method: "POST", body: JSON.stringify(out) });
</script>"""


@BROWSER
class PagePicture(unittest.TestCase):
    def walk(self, size, picture=SVG):
        head, tail = TEMPLATE.read_text(encoding="utf-8").replace(
            "<!-- CONTENT START -->\n", f"<!-- CONTENT START -->\n<section><h2>Look</h2>{noted([GOOD], src=picture)}</section>").rsplit("</body>", 1)
        answer, name = vdoc_module.browser_answer({"/": ("text/html; charset=utf-8", (head + WALK + "</body>" + tail).encode())}.get, "the picture", size=size, timeout=30)
        self.assertIsNotNone(answer, f"{name} answered nothing")
        self.assertEqual([None, None], answer[2:], "Escape and the button close it")
        return answer[:2]

    def test_on_a_laptop_a_small_picture_opens_whole_and_larger_and_a_click_goes_near(self):
        whole, near = self.walk((1280, 800), SVG.replace("800", "450").replace("500", "280"))
        self.assertEqual({"near": False, "larger": True, "frames": 1, "notes": True, "cut": False}, whole)
        self.assertEqual({"near": True, "larger": True, "frames": 1, "notes": True, "cut": True}, near)

    def test_on_a_phone_the_first_tap_goes_near_because_the_whole_picture_would_be_no_larger(self):
        near, whole = self.walk((500, 900))
        self.assertEqual({"near": True, "larger": True, "frames": 1, "notes": True, "cut": True}, near)
        self.assertEqual({"near": False, "larger": False, "frames": 1, "notes": True, "cut": False}, whole)


if __name__ == "__main__":
    unittest.main()
