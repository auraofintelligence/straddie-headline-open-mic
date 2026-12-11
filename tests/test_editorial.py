import json
import unittest
from pathlib import Path
from tools import refresh_site as site

class Editorial(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(site.APPROVED.read_text(encoding="utf-8"))
        self.row = self.rows[0]

    def test_harm_variants_are_held(self):
        for title in (
            "Driver left people to die after a collision",
            "Escaped animal had previously been involved in killing people",
            "Worker recalls nearly drowning",
            "Unusual council meeting adjourned after serious injuries",
            "Hit and run casts shadow over raffle",
        ):
            with self.subTest(title=title), self.assertRaisesRegex(ValueError, "Editorial guard"):
                site.validate([{**self.row, "title": title}])

    def test_harmless_oddities_pass(self):
        for title in ("Missing bowling trophy was under raffle table", "Council names street sweeper"):
            self.assertEqual(site.validate([{**self.row, "title": title}])[0]["title"], title)

    def test_unsafe_links_and_duplicates_rejected(self):
        for url in ("javascript:alert(1)", "https://host.test@fraud.test", "https://site.test/a b"):
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "Unsafe"):
                site.validate([{**self.row, "url": url}])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            site.validate([self.row, self.row])

    def test_titles_and_cues_escape_markup(self):
        card = site.clipping({**self.row, "title": "<script>", "prompt": "<b>Hey</b>"})
        self.assertIn("&lt;script&gt;", card)
        self.assertIn("&lt;b&gt;Hey&lt;/b&gt;", card)
        self.assertNotIn("<script>", card)

    def test_public_outputs_are_reviewed_and_legacy_art_is_absent(self):
        rows = site.validate(self.rows)
        public = json.loads((site.ROOT / "assets/data/headlines.json").read_text(encoding="utf-8"))
        self.assertEqual(public["headlines"], rows)
        for file in ("index.html", "headlines.html", "archive.html"):
            html = (site.ROOT / file).read_text(encoding="utf-8")
            self.assertNotIn("left 3 women to die", html)
            self.assertNotIn("headline-images", html)
        self.assertFalse(any((site.ROOT / "data/archive").glob("*.json")))
        self.assertFalse(any((site.ROOT / "assets/data/headline-images").glob("*.svg")))
        self.assertIn("No reviewed clippings", site.listings([]))

if __name__ == "__main__":
    unittest.main()
