"""Citation processing engine.

Takes citation clusters in document order plus a style, and produces:
  * the rendered text for each cluster
  * the ordered list of bibliography entries

A cluster is {"items": [{"rec": record, "locator": str,
                         "prefix": str, "suffix": str}]}.
Records embedded in clusters are snapshots stored in the document, so
processing works even when the library is unavailable; callers should
substitute fresher library records into the clusters before processing.
"""

import difflib
import re

_DOI_PREFIX_RE = re.compile(
    r"^\s*(?:(?:https?://)?(?:dx\.)?doi\.org/|doi:\s*)", re.IGNORECASE)
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")

# A snapshot title has to be this close to a library title to count as
# the same work: a fixed typo or recased word passes, another paper
# from the same series does not.
_FUZZY_TITLE_MIN = 0.95
_FUZZY_TITLE_GAP = 0.05


def _norm_doi(doi):
    return _DOI_PREFIX_RE.sub("", doi or "").strip().lower()


def _norm_title(title):
    return _NON_ALNUM_RE.sub(" ", (title or "").lower()).strip()


class LibraryIndex(object):
    """Look up the library record for a citation's snapshot record.

    Matches by id first. A citation imported from Word, or one whose
    work was merged or re-added in Mendeley, carries an id the library
    no longer has, so it falls back to the DOI, then the title (exact,
    then near-identical), so a refresh still picks up the library's
    corrected metadata instead of keeping the stale snapshot for ever.
    """

    def __init__(self, records):
        self.by_id = {}
        self.by_doi = {}
        self.by_title = {}
        for rec in records or []:
            rid = rec.get("id")
            if rid:
                self.by_id[rid] = rec
            doi = _norm_doi(rec.get("doi"))
            if doi and doi not in self.by_doi:
                self.by_doi[doi] = rec
            title = _norm_title(rec.get("title"))
            if title:
                self.by_title.setdefault(title, []).append(rec)

    def find(self, snapshot):
        rec = self.by_id.get(snapshot.get("id"))
        if rec is not None:
            return rec
        doi = _norm_doi(snapshot.get("doi"))
        if doi and doi in self.by_doi:
            return self.by_doi[doi]
        title = _norm_title(snapshot.get("title"))
        if not title:
            return None
        exact = self.by_title.get(title)
        if exact:
            return exact[0] if len(exact) == 1 else None
        return self._fuzzy_title(title)

    def _fuzzy_title(self, title):
        scored = []
        for candidate, recs in self.by_title.items():
            if len(recs) != 1:
                continue
            # A cheap length gate before the expensive comparison.
            if abs(len(candidate) - len(title)) > len(title) * 0.1:
                continue
            ratio = difflib.SequenceMatcher(None, title, candidate).ratio()
            if ratio >= _FUZZY_TITLE_MIN:
                scored.append((ratio, recs[0]))
        if not scored:
            return None
        scored.sort(key=lambda x: x[0], reverse=True)
        if len(scored) > 1 and scored[0][0] - scored[1][0] < _FUZZY_TITLE_GAP:
            return None                    # ambiguous: leave the snapshot
        return scored[0][1]


def substitute_library_records(clusters, library_records):
    """Replace each cluster item's snapshot with its library record.

    Items whose work cannot be found keep their snapshot. Returns the
    number of items substituted.
    """
    index = LibraryIndex(library_records)
    swapped = 0
    for cluster in clusters:
        for it in cluster.get("items", []):
            rec = index.find(it.get("rec") or {})
            if rec is not None and rec is not it.get("rec"):
                it["rec"] = rec
                swapped += 1
    return swapped


def build_cluster_items(chosen_ids, by_id, locator, prefix, suffix,
                        preset_items=None):
    """Build cluster items for the records the user picked.

    The dialog offers one locator/prefix/suffix for the whole cluster.
    When editing an existing citation whose works carry different values
    (a Word import can), returning those fields unchanged must not
    flatten them onto every work — so in that case each work that was
    already in the citation keeps its own.

    chosen_ids is in the order the works should appear; by_id maps a
    record id to its record.
    """
    preset_items = list(preset_items or [])
    original = dict((it.get("rec", {}).get("id"), it) for it in preset_items)
    untouched = False
    if preset_items:
        first = preset_items[0]
        untouched = (
            locator == (first.get("locator", "") or "").strip()
            and prefix == (first.get("prefix", "") or "").strip()
            and suffix == (first.get("suffix", "") or "").strip())
    items = []
    for rid in chosen_ids:
        rec = by_id.get(rid)
        if rec is None:
            continue
        prev = original.get(rid) if untouched else None
        if prev is not None:
            items.append({"rec": rec,
                          "locator": prev.get("locator", "") or "",
                          "prefix": prev.get("prefix", "") or "",
                          "suffix": prev.get("suffix", "") or ""})
        else:
            items.append({"rec": rec, "locator": locator,
                          "prefix": prefix, "suffix": suffix})
    return items


def process(clusters, style):
    """Return (rendered_citations, bibliography_entries)."""
    works = {}     # id -> record (first-seen snapshot)
    order = []     # ids in order of first appearance
    for cluster in clusters:
        for it in cluster["items"]:
            rid = it["rec"].get("id")
            if rid not in works:
                works[rid] = it["rec"]
                order.append(rid)

    numbers = {}
    year_suffix = {}
    if style.kind == "numeric":
        bib_ids = order
        numbers = dict((rid, i + 1) for i, rid in enumerate(order))
    else:
        bib_ids = sorted(works, key=lambda rid: style.sort_key(works[rid]))
        # Disambiguate same author(s) + same year with a/b/c suffixes.
        groups = {}
        for rid in bib_ids:
            rec = works[rid]
            key = (style.short_names(rec), rec.get("year"))
            groups.setdefault(key, []).append(rid)
        for (names, year), rids in groups.items():
            if len(rids) > 1 and year:
                for i, rid in enumerate(rids):
                    year_suffix[rid] = chr(ord("a") + i)

    def cite_position(it):
        """Order works inside a grouped citation the way the style wants.

        Numeric styles sort by number while rendering; author-date
        styles follow the reference list (APA, Chicago) or the year
        (Harvard), so "(Anderson et al., 2024; Baumann & Maria, 2023)"
        reads the same whichever order the works were picked in.
        """
        rid = it["rec"].get("id")
        rec = works[rid]
        key = style.sort_key(rec)
        if style.cite_order == "year":
            return (rec.get("year") or 9999, key)
        return key

    rendered = []
    for cluster in clusters:
        items = []
        cluster_items = cluster["items"]
        if style.kind != "numeric":
            cluster_items = sorted(cluster_items, key=cite_position)
        for it in cluster_items:
            rid = it["rec"].get("id")
            items.append({
                "rec": works[rid],
                "locator": it.get("locator", ""),
                "prefix": it.get("prefix", ""),
                "suffix": it.get("suffix", ""),
                "year_suffix": year_suffix.get(rid, ""),
                "number": numbers.get(rid),
            })
        rendered.append(style.citation(items))

    entries = [style.entry(works[rid],
                           year_suffix=year_suffix.get(rid, ""),
                           number=numbers.get(rid))
               for rid in bib_ids]
    return rendered, entries
