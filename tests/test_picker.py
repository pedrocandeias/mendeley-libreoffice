import unittest

import context  # noqa: F401
from mlo import picker


def rec(rid, family, year, title, collections=()):
    return {"id": rid, "authors": [{"family": family, "given": ""}],
            "year": year, "title": title, "collections": list(collections)}


LIB = [
    rec("a", "Anderson", 2024, "Wearables in the clinic", ["Health"]),
    rec("b", "Baumann", 2023, "Seating ergonomics"),
    rec("c", "Chadwell", 2020, "Prosthetic socket design", ["Health"]),
    rec("r", "Rodríguez", 2019, "Anthropometry of children"),
]


class TestPickState(unittest.TestCase):

    def test_search_keeps_earlier_picks(self):
        # The reported bug: pick one work, search for another, and the
        # first must still be picked.
        s = picker.PickState(LIB)
        s.search("anderson")
        s.add_results([0])
        s.search("chadwell")
        self.assertEqual([r["id"] for r in s.results], ["c"])
        s.add_results([0])
        self.assertEqual(s.picked, ["a", "c"])

    def test_picked_works_leave_the_results(self):
        s = picker.PickState(LIB, ["b"])
        s.search("")
        self.assertNotIn("b", [r["id"] for r in s.results])
        s.remove_positions([0])
        s.search("")
        self.assertEqual(s.picked, [])
        self.assertIn("b", [r["id"] for r in s.results])

    def test_preset_ids_start_picked_and_unknown_ids_are_ignored(self):
        s = picker.PickState(LIB, ["c", None, "zzz", "a", "c"])
        self.assertEqual(s.picked, ["c", "a"])

    def test_collection_filter_and_accent_folding(self):
        s = picker.PickState(LIB)
        self.assertEqual([r["id"] for r in s.search("", "Health")],
                         ["a", "c"])
        self.assertEqual([r["id"] for r in s.search("rodriguez")], ["r"])

    def test_out_of_range_positions_are_ignored(self):
        s = picker.PickState(LIB)
        s.search("anderson")
        self.assertFalse(s.add_results([5, -1]))
        self.assertFalse(s.remove_positions([0]))
        self.assertEqual(s.picked, [])

    def test_cap_reports_truncation(self):
        s = picker.PickState(LIB, max_shown=2)
        s.search("")
        self.assertEqual(len(s.results), 2)
        self.assertEqual(s.truncated, 2)
        self.assertIn("Showing 2 of 4", s.hint())

    def test_hint_counts_picks(self):
        s = picker.PickState(LIB)
        s.search("")
        self.assertIn("Double-click", s.hint())
        s.add_results([0, 1])
        s.search("")
        self.assertIn("2 works", s.hint())


if __name__ == "__main__":
    unittest.main()
