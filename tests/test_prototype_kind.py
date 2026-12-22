"""A prototype page shows three to five real looks of one screen and one question to pick from them: vdoc.py check
refuses too few or too many variants, a variant drawn as a sketch or shown without a picture, and a pick that does not
offer each variant once."""
import git_env  # noqa: F401  (drops a hook's GIT_DIR before any test runs git)
import re
import unittest
from pathlib import Path

from test_kinds import ROLE_RE, new_page, vdoc

PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")

NOTE = '<ol><li data-at="0 0 1 1"><b>New:</b> what differs.</li></ol>'


def variant(letter, picture=True, sketch=False):
    if sketch:
        body = '<div class="wire"><div class="wf-body"><span class="wf-line"></span></div></div>'
    else:
        body = f'<img src="img/{letter}.png" alt="Variant {letter}">{NOTE}' if picture else "<p>Described in words.</p>"
    return f'<figure class="variant{" noted" if picture and not sketch else ""}"><figcaption><b>{letter.upper()} · Name.</b> Idea.<span class="note">Cost.</span></figcaption>{body}</figure>'


def pick(letters):
    options = "".join(f'<label><input type="radio" value="{x}"><span><b>{x.upper()}</b></span></label>' for x in letters)
    return f'<form class="questions"><fieldset data-id="pick"><legend>Which one?</legend>{options}</fieldset></form>'


def page_with(variants, options):
    root, page, _ = new_page("prototype")
    (page.parent / "img").mkdir()
    for name in ("now", "a", "b", "c", "d", "e", "f"):
        (page.parent / "img" / f"{name}.png").write_bytes(PNG)
    body = ('<header class="doc-head"><span class="doc-kind">Prototype</span><h1>Which timeline?</h1></header>'
            '<section data-role="goal"><h2>Goal</h2><p>See what happened when.</p>'
            '<ul class="leads"><li><b>The data of the thread.</b> Fixed.</li></ul>'
            f'<figure class="noted"><img src="img/now.png" alt="Now">{NOTE}<figcaption>Now</figcaption></figure></section>'
            f'<section data-role="variants"><h2>Variants</h2>{"".join(variants)}</section>'
            f'<section data-role="pick"><h2>Pick</h2>{pick(options)}</section>')
    text = page.read_text(encoding="utf-8")
    text = re.sub(r"(<!-- CONTENT START -->).*?(<!-- CONTENT END -->)", lambda m: m[1] + body + m[2], text, flags=re.S)
    page.write_text(text, encoding="utf-8")
    return vdoc("check", str(page), cwd=root)


class PrototypeKind(unittest.TestCase):
    def test_a_new_prototype_lays_out_goal_variants_and_pick(self):
        _, _, content = new_page("prototype")
        self.assertEqual(["goal", "variants", "pick"], ROLE_RE.findall(content))
        self.assertIn('<ul class="leads">', re.search(r'data-role="goal".*?</section>', content, re.S)[0])
        self.assertIn('<figure class="variant noted">', content)
        self.assertIn('type="radio"', content)

    def test_three_real_variants_and_a_pick_of_each_pass(self):
        checked = page_with([variant(x) for x in "abc"], "abc")
        self.assertEqual(0, checked.returncode, checked.stdout)
        self.assertIn("img/a.png", checked.stdout, "the variants' pictures are listed for publishing")

    def test_fewer_than_three_or_more_than_five_variants_fail(self):
        for letters in ("ab", "abcdef"):
            with self.subTest(variants=len(letters)):
                checked = page_with([variant(x) for x in letters], letters)
                self.assertEqual(1, checked.returncode, checked.stdout)
                self.assertIn("wanted 3-5", checked.stdout)

    def test_a_sketch_is_not_a_variant(self):
        checked = page_with([variant("a"), variant("b"), variant("c", sketch=True)], "abc")
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn("variant 3 is a sketch", checked.stdout)

    def test_a_variant_without_a_picture_fails(self):
        checked = page_with([variant("a"), variant("b", picture=False), variant("c")], "abc")
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn("variant 2 has no screenshot or recording", checked.stdout)

    def test_the_pick_offers_each_variant_once(self):
        checked = page_with([variant(x) for x in "abcd"], "abc")
        self.assertEqual(1, checked.returncode, checked.stdout)
        self.assertIn("offers 3 options for 4 variants", checked.stdout)


if __name__ == "__main__":
    unittest.main()
