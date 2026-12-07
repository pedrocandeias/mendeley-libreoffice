import os
import unittest

import context  # noqa: F401
from mlo import bibtex, engine, styles

SAMPLE = os.path.join(os.path.dirname(__file__), "sample.bib")


def load():
    records = bibtex.parse_bibtex_file(SAMPLE)
    return {r["id"]: r for r in records}


def cluster(by_id, *ids, **kw):
    return {"items": [dict({"rec": by_id[i]}, **kw) for i in ids]}


class TestAuthorDate(unittest.TestCase):
    def setUp(self):
        self.by_id = load()

    def test_apa_citation_two_authors(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "smith2020deep")], styles.get_style("apa"))
        # smith2020deep and smith2020other share authors+year -> a/b
        self.assertIn("Smith & Jones", rendered[0])
        self.assertIn("2020", rendered[0])

    def test_apa_et_al(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "garcia2018stats")],
            styles.get_style("apa"))
        self.assertEqual(rendered[0], "(García et al., 2018)")

    def test_apa_disambiguation(self):
        clusters = [cluster(self.by_id, "smith2020other"),
                    cluster(self.by_id, "smith2020deep")]
        rendered, entries = engine.process(clusters, styles.get_style("apa"))
        # "Another view..." sorts before "Deep learning..." -> a / b
        self.assertEqual(rendered[0], "(Smith & Jones, 2020a)")
        self.assertEqual(rendered[1], "(Smith & Jones, 2020b)")
        self.assertTrue(any("(2020a)" in e for e in entries))
        self.assertTrue(any("(2020b)" in e for e in entries))

    def test_apa_locator(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "garcia2018stats", locator="12-14")],
            styles.get_style("apa"))
        self.assertEqual(rendered[0], "(García et al., 2018, pp. 12–14)")

    def test_apa_multi_item_cluster(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "garcia2018stats", "lee2019chapter")],
            styles.get_style("apa"))
        self.assertEqual(rendered[0], "(García et al., 2018; Lee, 2019)")

    def test_apa_entry_article(self):
        _, entries = engine.process(
            [cluster(self.by_id, "smith2020deep")], styles.get_style("apa"))
        e = entries[0]
        self.assertTrue(e.startswith("Smith, J. R., & Jones, A. (2020)."))
        self.assertIn("Nature Methods, 17(4), 321–334.", e)
        self.assertIn("https://doi.org/10.1038/s41592-020-0001-x", e)

    def test_apa_bibliography_sorted(self):
        clusters = [cluster(self.by_id, "nguyen2021attention"),
                    cluster(self.by_id, "garcia2018stats")]
        _, entries = engine.process(clusters, styles.get_style("apa"))
        self.assertTrue(entries[0].startswith("García"))
        self.assertTrue(entries[1].startswith("Nguyen"))

    def test_harvard_citation(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "smith2020deep", locator="5")],
            styles.get_style("harvard"))
        self.assertEqual(rendered[0], "(Smith and Jones, 2020, p. 5)")

    def test_harvard_entry_book(self):
        _, entries = engine.process(
            [cluster(self.by_id, "garcia2018stats")],
            styles.get_style("harvard"))
        e = entries[0]
        self.assertIn("(2018)", e)
        self.assertIn("Statistical Methods in Biology.", e)
        self.assertIn("3rd edn.", e)
        self.assertIn("Berlin: Springer.", e)

    def test_chicago_citation(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "smith2020deep", locator="45")],
            styles.get_style("chicago-ad"))
        self.assertEqual(rendered[0], "(Smith and Jones 2020, 45)")

    def test_grouped_citation_follows_reference_list_order(self):
        # Picked in a jumbled order; APA sorts alphabetically like the
        # reference list, whatever the order of selection.
        rendered, _ = engine.process(
            [cluster(self.by_id, "nguyen2021attention", "garcia2018stats",
                     "who2022report")],
            styles.get_style("apa"))
        self.assertEqual(
            rendered[0],
            "(García et al., 2018; Nguyen et al., 2021; "
            "World Health Organization, 2022)")

    def test_grouped_citation_keeps_per_work_locators(self):
        c = cluster(self.by_id, "nguyen2021attention", "garcia2018stats")
        c["items"][0]["locator"] = "7"
        c["items"][1]["prefix"] = "see"
        rendered, _ = engine.process([c], styles.get_style("apa"))
        self.assertEqual(
            rendered[0],
            "(see García et al., 2018; Nguyen et al., 2021, p. 7)")

    def test_harvard_grouped_citation_is_chronological(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "who2022report", "garcia2018stats",
                     "nguyen2021attention")],
            styles.get_style("harvard"))
        self.assertEqual(
            rendered[0],
            "(García, Müller and van der Berg, 2018; Nguyen et al., 2021; "
            "World Health Organization, 2022)")

    def test_corporate_author_citation(self):
        rendered, _ = engine.process(
            [cluster(self.by_id, "who2022report")], styles.get_style("apa"))
        self.assertEqual(rendered[0], "(World Health Organization, 2022)")


class TestNumeric(unittest.TestCase):
    def setUp(self):
        self.by_id = load()

    def test_ieee_numbering_by_first_appearance(self):
        clusters = [cluster(self.by_id, "lee2019chapter"),
                    cluster(self.by_id, "smith2020deep"),
                    cluster(self.by_id, "lee2019chapter")]
        rendered, entries = engine.process(clusters, styles.get_style("ieee"))
        self.assertEqual(rendered[0], "[1]")
        self.assertEqual(rendered[1], "[2]")
        self.assertEqual(rendered[2], "[1]")
        self.assertTrue(entries[0].startswith("[1] K.-Y. Lee,"))
        self.assertTrue(entries[1].startswith("[2] J. R. Smith and A. Jones,"))

    def test_ieee_range_collapse(self):
        clusters = [cluster(self.by_id, "smith2020deep"),
                    cluster(self.by_id, "smith2020other"),
                    cluster(self.by_id, "garcia2018stats"),
                    cluster(self.by_id, "who2022report"),
                    cluster(self.by_id, "smith2020deep", "smith2020other",
                            "garcia2018stats", "who2022report"),
                    cluster(self.by_id, "smith2020deep", "smith2020other",
                            "who2022report")]
        rendered, _ = engine.process(clusters, styles.get_style("ieee"))
        self.assertEqual(rendered[-2], "[1]–[4]")
        self.assertEqual(rendered[-1], "[1], [2], [4]")

    def test_ieee_entry_article(self):
        _, entries = engine.process(
            [cluster(self.by_id, "smith2020deep")], styles.get_style("ieee"))
        e = entries[0]
        self.assertIn('"Deep learning for DNA sequence analysis,"', e)
        self.assertIn("vol. 17,", e)
        self.assertIn("no. 4,", e)
        self.assertIn("pp. 321–334,", e)
        self.assertIn("2020.", e)

    def test_vancouver_citation_and_entry(self):
        clusters = [cluster(self.by_id, "smith2020deep"),
                    cluster(self.by_id, "smith2020other"),
                    cluster(self.by_id, "smith2020deep", "smith2020other")]
        rendered, entries = engine.process(clusters,
                                           styles.get_style("vancouver"))
        self.assertEqual(rendered[0], "(1)")
        self.assertEqual(rendered[2], "(1,2)")
        self.assertTrue(entries[0].startswith("1. Smith JR, Jones A."))
        self.assertIn("2020;17(4):321-334.", entries[0])

    def test_numeric_locator_disables_collapse(self):
        clusters = [cluster(self.by_id, "smith2020deep", locator="7")]
        rendered, _ = engine.process(clusters, styles.get_style("ieee"))
        self.assertEqual(rendered[0], "[1, p. 7]")

    def test_ieee_prefix_and_suffix(self):
        clusters = [cluster(self.by_id, "smith2020deep", prefix="see",
                            suffix="for the full derivation")]
        rendered, _ = engine.process(clusters, styles.get_style("ieee"))
        self.assertEqual(rendered[0],
                         "see [1], for the full derivation")

    def test_vancouver_prefix_with_locator(self):
        clusters = [cluster(self.by_id, "smith2020deep", prefix="cf.",
                            locator="7")]
        rendered, _ = engine.process(clusters, styles.get_style("vancouver"))
        self.assertEqual(rendered[0], "cf. (1, p. 7)")

    def test_numeric_prefix_disables_collapse(self):
        clusters = [cluster(self.by_id, "smith2020deep"),
                    cluster(self.by_id, "smith2020other"),
                    cluster(self.by_id, "smith2020deep", "smith2020other",
                            prefix="see")]
        rendered, _ = engine.process(clusters, styles.get_style("ieee"))
        self.assertEqual(rendered[-1], "see [1], see [2]")


class TestItalicSpans(unittest.TestCase):
    def setUp(self):
        self.by_id = load()

    def italics(self, style_id, rec_id, number=None):
        entry = styles.get_style(style_id).entry(self.by_id[rec_id],
                                                 number=number)
        return [str(entry)[s:e] for s, e in entry.spans]

    def test_entry_is_still_a_plain_string(self):
        entry = styles.get_style("apa").entry(self.by_id["smith2020deep"])
        self.assertIsInstance(entry, str)
        self.assertTrue(entry.startswith("Smith, J. R., & Jones, A. (2020)."))

    def test_apa_journal_and_volume(self):
        self.assertEqual(self.italics("apa", "smith2020deep"),
                         ["Nature Methods", "17"])

    def test_apa_chapter_italicises_the_book(self):
        self.assertEqual(self.italics("apa", "lee2019chapter"),
                         ["Systems Biology Handbook"])

    def test_ieee_italicises_journal_not_article_title(self):
        self.assertEqual(self.italics("ieee", "smith2020deep", number=1),
                         ["Nature Methods"])

    def test_vancouver_has_no_italics(self):
        self.assertEqual(self.italics("vancouver", "smith2020deep", number=1),
                         [])

    def test_spans_are_ordered_and_within_the_text(self):
        for style_id in ("apa", "harvard", "chicago-ad", "ieee", "vancouver"):
            for rec_id in self.by_id:
                entry = styles.get_style(style_id).entry(self.by_id[rec_id],
                                                         number=1)
                last = 0
                for start, end in entry.spans:
                    self.assertLessEqual(0, start, (style_id, rec_id))
                    self.assertLess(start, end, (style_id, rec_id))
                    self.assertLessEqual(end, len(entry), (style_id, rec_id))
                    self.assertGreaterEqual(start, last, (style_id, rec_id))
                    last = end

    def test_missing_field_yields_no_span(self):
        rec = dict(self.by_id["smith2020deep"], container="")
        entry = styles.get_style("apa").entry(rec)
        self.assertEqual([str(entry)[s:e] for s, e in entry.spans], ["17"])


class TestLinkSpans(unittest.TestCase):
    def setUp(self):
        self.by_id = load()

    def links(self, style_id, rec_id, number=None):
        entry = styles.get_style(style_id).entry(self.by_id[rec_id],
                                                 number=number)
        return [(str(entry)[s:e], url) for s, e, url in entry.links]

    def test_apa_doi_url_is_linked_without_trailing_stop(self):
        self.assertEqual(
            self.links("apa", "smith2020deep"),
            [("https://doi.org/10.1038/s41592-020-0001-x",
              "https://doi.org/10.1038/s41592-020-0001-x")])

    def test_ieee_doi_tail_links_to_the_resolver(self):
        self.assertEqual(
            self.links("ieee", "smith2020deep", number=1),
            [("10.1038/s41592-020-0001-x",
              "https://doi.org/10.1038/s41592-020-0001-x")])

    def test_resolver_url_stored_in_doi_field_is_not_doubled(self):
        rec = dict(self.by_id["smith2020deep"],
                   doi="https://doi.org/10.1038/s41592-020-0001-x")
        entry = styles.get_style("apa").entry(rec)
        self.assertEqual(entry.count("https://doi.org/"), 1)
        self.assertTrue(entry.endswith(
            "https://doi.org/10.1038/s41592-020-0001-x"))
        rec["doi"] = "doi:10.1038/s41592-020-0001-x"
        entry = styles.get_style("ieee").entry(rec, number=1)
        self.assertTrue(entry.endswith("doi: 10.1038/s41592-020-0001-x."))

    def test_entry_without_doi_or_url_has_no_links(self):
        rec = dict(self.by_id["smith2020deep"], doi="", url="")
        entry = styles.get_style("apa").entry(rec)
        self.assertEqual(entry.links, ())

    def test_links_are_ordered_and_within_the_text(self):
        for style_id in ("apa", "harvard", "chicago-ad", "ieee", "vancouver"):
            for rec_id in self.by_id:
                entry = styles.get_style(style_id).entry(self.by_id[rec_id],
                                                         number=1)
                last = 0
                for start, end, url in entry.links:
                    self.assertLessEqual(last, start, (style_id, rec_id))
                    self.assertLess(start, end, (style_id, rec_id))
                    self.assertLessEqual(end, len(entry), (style_id, rec_id))
                    self.assertTrue(url.startswith("http"), (style_id, rec_id))
                    last = end

    def test_link_spans_trim_sentence_punctuation(self):
        self.assertEqual(
            styles.link_spans("See https://example.org/a). Then doi:10.1/x."),
            [(4, 25, "https://example.org/a"),
             (37, 43, "https://doi.org/10.1/x")])


class TestBuildClusterItems(unittest.TestCase):
    def setUp(self):
        self.by_id = load()

    def build(self, ids, locator="", prefix="", suffix="", preset=None):
        return engine.build_cluster_items(ids, self.by_id, locator, prefix,
                                          suffix, preset)

    def test_insert_applies_fields_to_every_work(self):
        items = self.build(["smith2020deep", "garcia2018stats"],
                           locator="12", prefix="see")
        self.assertEqual([it["locator"] for it in items], ["12", "12"])
        self.assertEqual([it["prefix"] for it in items], ["see", "see"])

    def test_order_follows_chosen_ids(self):
        items = self.build(["garcia2018stats", "smith2020deep"])
        self.assertEqual([it["rec"]["id"] for it in items],
                         ["garcia2018stats", "smith2020deep"])

    def test_unknown_id_is_skipped(self):
        items = self.build(["smith2020deep", "does-not-exist"])
        self.assertEqual([it["rec"]["id"] for it in items],
                         ["smith2020deep"])

    def test_untouched_edit_keeps_per_work_locators(self):
        preset = [{"rec": self.by_id["smith2020deep"], "locator": "5",
                   "prefix": "", "suffix": ""},
                  {"rec": self.by_id["garcia2018stats"], "locator": "99",
                   "prefix": "", "suffix": ""}]
        # The dialog showed the first work's locator; it came back as-is.
        items = self.build(["smith2020deep", "garcia2018stats"],
                           locator="5", preset=preset)
        self.assertEqual([it["locator"] for it in items], ["5", "99"])

    def test_changed_edit_applies_to_every_work(self):
        preset = [{"rec": self.by_id["smith2020deep"], "locator": "5",
                   "prefix": "", "suffix": ""},
                  {"rec": self.by_id["garcia2018stats"], "locator": "99",
                   "prefix": "", "suffix": ""}]
        items = self.build(["smith2020deep", "garcia2018stats"],
                           locator="7", preset=preset)
        self.assertEqual([it["locator"] for it in items], ["7", "7"])

    def test_work_added_while_editing_gets_the_shared_fields(self):
        preset = [{"rec": self.by_id["smith2020deep"], "locator": "5",
                   "prefix": "", "suffix": ""}]
        items = self.build(["smith2020deep", "lee2019chapter"],
                           locator="5", preset=preset)
        self.assertEqual([it["locator"] for it in items], ["5", "5"])

    def test_removing_a_work_while_editing(self):
        preset = [{"rec": self.by_id["smith2020deep"], "locator": "5",
                   "prefix": "", "suffix": ""},
                  {"rec": self.by_id["garcia2018stats"], "locator": "99",
                   "prefix": "", "suffix": ""}]
        items = self.build(["garcia2018stats"], locator="5", preset=preset)
        self.assertEqual([it["rec"]["id"] for it in items],
                         ["garcia2018stats"])
        self.assertEqual(items[0]["locator"], "99")


class TestLibraryMatching(unittest.TestCase):
    def rec(self, **kw):
        base = {"id": "", "type": "article-journal", "title": "",
                "authors": [{"family": "Doe", "given": "J."}],
                "year": None, "container": "", "volume": "", "issue": "",
                "pages": "", "publisher": "", "place": "", "doi": "",
                "url": "", "edition": ""}
        base.update(kw)
        return base

    def swap(self, snapshot, library):
        clusters = [{"items": [{"rec": snapshot}]}]
        n = engine.substitute_library_records(clusters, library)
        return n, clusters[0]["items"][0]["rec"]

    def test_id_match_wins(self):
        lib = [self.rec(id="a", title="One", year=2020),
               self.rec(id="b", title="One", year=2021)]
        n, rec = self.swap(self.rec(id="b", title="One"), lib)
        self.assertEqual((n, rec["year"]), (1, 2021))

    def test_stale_id_falls_back_to_doi_with_any_prefix(self):
        lib = [self.rec(id="new", title="Fixed title", year=2018,
                        doi="10.1007/978-3-319-94947-5_88")]
        snap = self.rec(id="gone", title="Old title",
                        doi="https://doi.org/10.1007/978-3-319-94947-5_88")
        n, rec = self.swap(snap, lib)
        self.assertEqual((n, rec["id"], rec["year"]), (1, "new", 2018))

    def test_stale_id_falls_back_to_exact_title(self):
        lib = [self.rec(id="new", title="Inclusive Design", year=2010)]
        n, rec = self.swap(self.rec(id="gone", title="inclusive design."),
                           lib)
        self.assertEqual((n, rec["id"]), (1, "new"))

    def test_near_identical_title_matches(self):
        lib = [self.rec(id="new", year=2018, title=(
            "Interdisciplinary-Based Development of User-Friendly "
            "Customized 3D Printed Upper Limb Prosthesis"))]
        snap = self.rec(id="gone", title=(
            "Inrterdisciplinary-based Development of User-Friendly "
            "Customized 3D Printed Upper Limb Prosthesis"))
        n, rec = self.swap(snap, lib)
        self.assertEqual((n, rec["year"]), (1, 2018))

    def test_different_work_keeps_the_snapshot(self):
        lib = [self.rec(id="x", title="A parametric design approach for "
                                      "affordable customized 3D sockets")]
        snap = self.rec(id="gone", title="A parametric design approach for "
                                         "affordable customized 3D hands")
        n, rec = self.swap(snap, lib)
        self.assertEqual((n, rec["id"]), (0, "gone"))

    def test_ambiguous_title_keeps_the_snapshot(self):
        lib = [self.rec(id="x", title="Guest Editorial", year=2019),
               self.rec(id="y", title="Guest Editorial", year=2021)]
        n, rec = self.swap(self.rec(id="gone", title="Guest editorial"), lib)
        self.assertEqual((n, rec["id"]), (0, "gone"))

    def test_untitled_snapshot_is_left_alone(self):
        n, rec = self.swap(self.rec(id="gone"), [self.rec(id="x", title="")])
        self.assertEqual((n, rec["id"]), (0, "gone"))


class TestEngine(unittest.TestCase):
    def test_snapshot_only_processing(self):
        rec = {"id": "x1", "type": "article-journal", "title": "T",
               "authors": [{"family": "Doe", "given": "Jane"}],
               "year": 2005, "container": "J", "volume": "1", "issue": "",
               "pages": "1-2", "publisher": "", "place": "", "doi": "",
               "url": "", "edition": ""}
        rendered, entries = engine.process(
            [{"items": [{"rec": rec}]}], styles.get_style("apa"))
        self.assertEqual(rendered[0], "(Doe, 2005)")
        self.assertEqual(len(entries), 1)

    def test_no_year(self):
        rec = {"id": "x2", "type": "generic", "title": "Untitled thing",
               "authors": [{"family": "Doe", "given": "J"}], "year": None,
               "container": "", "volume": "", "issue": "", "pages": "",
               "publisher": "", "place": "", "doi": "", "url": "",
               "edition": ""}
        rendered, _ = engine.process(
            [{"items": [{"rec": rec}]}], styles.get_style("apa"))
        self.assertEqual(rendered[0], "(Doe, n.d.)")


if __name__ == "__main__":
    unittest.main()
