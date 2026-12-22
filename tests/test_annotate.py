"""`vdoc.py annotate` puts notes with arrows on a clickable prototype. They point at elements, so they follow the app;
the reader turns them on and off; where there is room, no arrow, note or button of theirs covers a control of the app."""
import json
import tempfile
import unittest
from pathlib import Path

from test_diagrams import vdoc, vdoc_module

STYLE = """body{margin:0;font:16px sans-serif} main{width:500px;margin:0 auto;padding:20px} button{height:36px}
.row{display:flex;gap:8px;margin:60px 0}"""


def page(body):
    return f"<!DOCTYPE html><html><head><style>{STYLE}</style></head><body>{body}</body></html>"


APP = page("""<main><h1>Report</h1>
<div class="row"><button id="left">Left</button><button id="middle">Middle</button><button id="right">Right</button></div>
<div class="row"><button id="open" onclick="more.hidden=false">Open</button></div><p id="more" hidden>Opened part</p>
<div style="height:1200px"></div><button id="last">Last</button></main>
<button id="corner" style="position:fixed;right:8px;bottom:8px">Send</button>""")
NOTES = [{"at": "#last", "text": "Below the fold"}, {"at": "#middle", "text": "Between two buttons"},
         {"at": "#more", "text": "Only after a <b>click</b>"}]
# What the reader sees after each step of a walk: a step is JavaScript, and `layer` is where the notes are drawn.
WALK = """<script>addEventListener("load", async () => {
  const layer = document.getElementById("suw-notes-layer").shadowRoot, out = [];
  const rect = el => { const r = el.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const press = css => { const [l, t, r, b] = rect(layer.querySelector(css)), at = [(l + r) / 2, (t + b) / 2];
    if (document.elementFromPoint(...at)?.id === "suw-notes-layer") layer.elementFromPoint(...at).click(); };
  for (const step of [() => {}, STEPS]) {
    step(); await new Promise(r => setTimeout(r, 250));
    out.push({ notes: [...layer.querySelectorAll(".note,.sheet:not([hidden]) span")].map(n => n.textContent),
      boxes: [...layer.querySelectorAll(".note,.sheet:not([hidden]),.toggle")].map(rect),
      frames: [...layer.querySelectorAll("rect")].map(rect),
      arrows: [...layer.querySelectorAll("path")].map(p => Array.from({ length: 200 }, (_, i) => { const q = p.getPointAtLength(p.getTotalLength() * i / 199); return [q.x, q.y]; })),
      elements: Object.fromEntries([...document.querySelectorAll("[id]")].filter(e => e.id !== "suw-notes-layer").map(e => [e.id, rect(e)])),
      controls: Object.fromEntries([...document.querySelectorAll("button")].map(b => [b.id, rect(b)])) });
  }
  fetch("/done", { method: "POST", body: JSON.stringify(out) });
});</script>"""
WIDE, PHONE = (1280, 900), (500, 900)


def inside(point, box):
    return box[0] < point[0] < box[2] and box[1] < point[1] < box[3]


def meet(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


BROWSER = unittest.skipUnless(vdoc_module.installed_browser(), "no headless browser installed")


class Annotate(unittest.TestCase):
    def annotated(self, notes=NOTES, app=APP):
        root = Path(tempfile.mkdtemp(prefix="annotate-"))
        (root / "app.html").write_text(app, encoding="utf-8")
        (root / "notes.json").write_text(json.dumps(notes), encoding="utf-8")
        return root, vdoc("annotate", "app.html", "notes.json", "--lang", "pl", cwd=root)

    def walk(self, size, *steps, notes=NOTES, app=APP):
        root, done = self.annotated(notes, app)
        self.assertEqual(0, done.returncode, done.stderr)
        walk = WALK.replace("STEPS", ",".join(f"() => {{ {s} }}" for s in steps))
        text = (root / "app.html").read_text(encoding="utf-8").replace("</body>", walk + "</body>")
        answer, name = vdoc_module.browser_answer({"/": ("text/html; charset=utf-8", text.encode())}.get, "the notes", size=size, timeout=30)
        self.assertIsNotNone(answer, f"{name} answered nothing")
        return answer

    def assert_points_at(self, state, *ids):
        """One frame around each named element, and on a wide screen an arrow that starts at the frame's edge."""
        self.assertEqual(len(ids), len(state["frames"]))
        for name in ids:
            l, t, r, b = state["elements"][name]
            near = [f for f in state["frames"] if all(abs(x - y) < 8 for x, y in zip(f, (l, t, r, b)))]
            self.assertTrue(near, f"no frame around {name}: {state['frames']}")
            if state["arrows"]:
                starts = [line[0] for line in state["arrows"]]
                self.assertTrue([p for p in starts if l - 9 < p[0] < r + 9 and t - 9 < p[1] < b + 9], f"no arrow starts at {name}")

    def assert_nothing_covered(self, state):
        for name, control in state["controls"].items():
            self.assertFalse([b for b in state["boxes"] if meet(b, control)], f"a note or its button covers {name}")
            self.assertFalse([p for line in state["arrows"] for p in line if inside(p, control)], f"an arrow crosses {name}")

    @BROWSER
    def test_notes_follow_clicks_and_scrolling_and_turn_off_and_on(self):
        first, clicked, off, on, scrolled = self.walk(WIDE, "document.getElementById('open').click()", "press('.toggle')", "press('.toggle')", "scrollTo(0, 60)")
        self.assertEqual(["2Between two buttons"], first["notes"])
        self.assert_points_at(first, "middle")
        self.assertEqual(["2Between two buttons", "3Only after a <b>click</b>"], sorted(clicked["notes"]))
        self.assertEqual(2, len(clicked["arrows"]))
        self.assertEqual(([], [], []), (off["notes"], off["frames"], off["arrows"]))
        self.assertEqual(clicked["notes"], on["notes"])
        for state in (clicked, on, scrolled):
            self.assert_points_at(state, "middle", "more")
        for state in (first, clicked, off, on, scrolled):
            self.assert_nothing_covered(state)

    @BROWSER
    def test_on_a_phone_the_notes_come_one_at_a_time_and_keep_their_numbers(self):
        first, second, back = self.walk(PHONE, "press('.next')", "press('.prev')")
        self.assertEqual(["1Below the fold(1/2)"], first["notes"])
        self.assertEqual(["2Between two buttons(2/2)"], second["notes"])
        self.assert_points_at(second, "middle")
        self.assertEqual(first["notes"], back["notes"])
        self.assert_points_at(back, "last")
        for state in (first, second, back):
            self.assert_nothing_covered(state)

    @BROWSER
    def test_the_notes_work_inside_a_native_modal_and_leave_what_is_behind_it_alone(self):
        app = page("""<main><button id="under">Under</button></main>
<dialog id="d" style="transform:translateX(9px);width:300px"><button id="ok">OK</button></dialog>""")
        notes = [{"at": "#under", "text": "Under"}, {"at": "#ok", "text": "In the window"}]
        for size, place in ((WIDE, ""), (PHONE, "(1/1)")):
            with self.subTest(size=size):
                first, opened, off, closed = self.walk(size, "d.showModal(); d.onclick = () => d.close()", "press('.toggle')", "press('.toggle'); d.close()", notes=notes, app=app)
                self.assertEqual(["1Under" + place], first["notes"])
                self.assertEqual(["2In the window" + place], opened["notes"])
                self.assert_points_at(opened, "ok")
                self.assertEqual([], off["notes"])
                self.assertEqual(opened["elements"]["ok"], off["elements"]["ok"], "hiding the notes closed the window")
                self.assertEqual(["1Under" + place], closed["notes"])

    @BROWSER
    def test_a_note_never_stands_on_a_side_menu(self):
        menu = "".join(f'<button id="m{i}" style="display:block;width:260px;height:60px">Menu {i}</button>' for i in range(14))
        app = page(f"""<div style="position:fixed;left:0;top:0">{menu}</div>
<main style="margin:0 0 0 280px;width:600px"><div class="row"><button id="a">A</button><button id="b">B</button></div></main>""")
        for size in (WIDE, (1000, 900)):
            with self.subTest(size=size):
                state, _ = self.walk(size, "", notes=[{"at": "#a", "text": "Next to the menu"}], app=app)
                self.assertEqual(1, len(state["notes"]))
                self.assert_points_at(state, "a")
                if size == WIDE:
                    self.assert_nothing_covered(state)

    @BROWSER
    def test_an_element_scrolled_out_of_its_own_box_gets_no_note_until_it_is_scrolled_in(self):
        app = page("""<main><p id="top">Top</p><div id="box" style="height:100px;overflow:auto"><div style="height:300px"></div><p id="deep">Deep</p></div>
<div style="height:500px"></div></main>""")
        notes = [{"at": "#top", "text": "Top"}, {"at": "#deep", "text": "Deep"}]
        first, scrolled = self.walk(WIDE, "box.scrollTop = 999", notes=notes, app=app)
        self.assert_points_at(first, "top")
        self.assert_points_at(scrolled, "top", "deep")

    @BROWSER
    def test_with_the_notes_off_the_button_moves_off_a_control_that_scrolls_under_it(self):
        app = page("""<main><p id="top">Top</p><div style="height:1300px"></div><button id="wide" style="display:block;margin-left:auto">Buy</button><div style="height:900px"></div></main>""")
        _, _, scrolled = self.walk(PHONE, "press('.toggle')", "scrollTo(0, wide.offsetTop - innerHeight + 44)", notes=[{"at": "#top", "text": "Top"}], app=app)
        self.assert_nothing_covered(scrolled)

    @BROWSER
    def test_an_invalid_selector_is_shown_and_the_other_notes_stay(self):
        state, _ = self.walk(WIDE, "", notes=[{"at": "[data-note=1]", "text": "Bad"}, {"at": "#middle", "text": "Good"}])
        self.assertEqual(["1✗ [data-note=1]", "2Good"], sorted(state["notes"]))

    def test_running_it_again_replaces_the_notes(self):
        root, _ = self.annotated()
        once = (root / "app.html").read_text(encoding="utf-8")
        vdoc("annotate", "app.html", "notes.json", "--lang", "pl", cwd=root)
        self.assertEqual(once, (root / "app.html").read_text(encoding="utf-8"))
        self.assertEqual(APP, vdoc_module.NOTES_RE.sub("", once))

    def test_a_note_that_points_at_nothing_or_says_nothing_is_refused(self):
        for bad in ([], {}, [{"at": "#a"}], [{"at": "#a", "text": " "}], [{"at": "#a", "text": "x", "side": "left"}]):
            with self.subTest(notes=bad):
                root, done = self.annotated(bad)
                self.assertNotEqual(0, done.returncode)
                self.assertEqual(APP, (root / "app.html").read_text(encoding="utf-8"))

    def test_a_notes_file_that_is_missing_or_not_json_is_refused_in_words(self):
        root, _ = self.annotated()
        (root / "broken.json").write_text("[{", encoding="utf-8")
        for name in ("broken.json", "missing.json"):
            done = vdoc("annotate", "app.html", name, cwd=root)
            self.assertIn(f"{name} is not a readable JSON file", done.stderr)
            self.assertNotIn("Traceback", done.stderr)

    def test_a_page_without_a_body_end_is_refused(self):
        _, done = self.annotated(app="<div>part</div>")
        self.assertIn("has no </body>", done.stderr)


if __name__ == "__main__":
    unittest.main()
