import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import insights  # noqa: E402

GOOD = {"core": "A thing happened.", "ai": "", "cyber": "Patch now.", "geo": ""}


def item(n, link=True):
    it = {"source": "S", "cat": "cyber", "title": f"T{n}", "summary": "", "ts": n}
    if link:
        it["link"] = f"https://example.com/{n}"
    return it


class InsightTests(unittest.TestCase):
    def test_cached_items_are_not_reanalysed(self):
        items = [item(1), item(2)]
        cache = {"https://example.com/1": GOOD}
        seen = []
        out = insights.add_insights(items, cache, analyse=lambda b: seen.extend(b) or {0: GOOD})
        self.assertEqual([i["title"] for i in seen], ["T2"])
        self.assertEqual(items[0]["insight"], GOOD)
        self.assertEqual(items[1]["insight"], GOOD)
        self.assertEqual(set(out), {"https://example.com/1", "https://example.com/2"})

    def test_cache_is_pruned_to_current_items(self):
        out = insights.add_insights([item(1)], {"https://example.com/1": GOOD, "https://old": GOOD}, analyse=lambda b: {})
        self.assertEqual(list(out), ["https://example.com/1"])

    def test_batch_is_capped_newest_first(self):
        seen = []
        insights.add_insights([item(n) for n in range(5)], {}, analyse=lambda b: seen.extend(b) or {}, limit=2)
        self.assertEqual([i["ts"] for i in seen], [4, 3])

    def test_failure_ships_items_without_insight(self):
        def boom(_):
            raise RuntimeError("api down")
        items = [item(1)]
        out = insights.add_insights(items, {}, analyse=boom)
        self.assertNotIn("insight", items[0])
        self.assertEqual(out, {})

    def test_no_key_skips_without_calling(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            items = [item(1)]
            self.assertEqual(insights.add_insights(items, {}), {})
            self.assertNotIn("insight", items[0])

    def test_clean_rejects_bad_shapes_and_trims(self):
        self.assertIsNone(insights.clean({"core": "", "ai": "", "cyber": "", "geo": ""}))
        self.assertIsNone(insights.clean({"core": 3, "ai": "", "cyber": "", "geo": ""}))
        long = insights.clean({"core": "x " * 400, "ai": "", "cyber": "", "geo": ""})
        self.assertLessEqual(len(long["core"]), insights.MAX_LEN)

    def test_key_falls_back_without_link(self):
        self.assertEqual(insights.item_key(item(7, link=False)), "S|T7")


if __name__ == "__main__":
    unittest.main()
