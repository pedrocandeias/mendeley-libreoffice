"""Search-and-pick state behind the Insert/Edit Citation dialog.

Kept free of UNO so it can be unit-tested. The dialog shows two lists:
search results, and the works picked for the citation. Searching only
ever changes the results; the picked list changes only when the user
adds or removes a work, so a new search can never lose a pick.
"""

import unicodedata


def record_label(rec):
    fams = ", ".join(n["family"] for n in (rec.get("authors") or [])[:3])
    if len(rec.get("authors") or []) > 3:
        fams += " et al."
    year = rec.get("year") or "n.d."
    title = rec.get("title") or "(untitled)"
    if len(title) > 70:
        title = title[:67] + "..."
    return "%s (%s) — %s" % (fams or "(no author)", year, title)


def fold(s):
    """Lower-case and strip accents so "rodriguez" finds "Rodríguez"."""
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower())
                   if not unicodedata.combining(c))


def matches(rec, query):
    hay = fold(" ".join([
        " ".join(n["family"] + " " + n["given"]
                 for n in (rec.get("authors") or [])),
        str(rec.get("year") or ""),
        rec.get("title") or "",
        rec.get("container") or "",
        rec.get("id") or "",
        " ".join(rec.get("collections") or []),
    ]))
    return all(tok in hay for tok in fold(query).split())


class PickState:
    """Records on offer, the current search results and the picked works."""

    def __init__(self, records, picked_ids=(), max_shown=300):
        self.records = list(records)
        self.by_id = {}
        for rec in self.records:
            self.by_id.setdefault(rec.get("id"), rec)
        self.max_shown = max_shown
        self.picked = []            # record ids, in the order added
        self.results = []           # records currently listed as results
        self.truncated = 0          # matches left out by max_shown
        self.add([i for i in picked_ids if i])

    def search(self, query="", collection=None):
        """Recompute the results; picked works are listed separately."""
        query = (query or "").strip()
        self.results = []
        self.truncated = 0
        for rec in self.records:
            if rec.get("id") in self.picked:
                continue
            if collection is not None and \
                    collection not in (rec.get("collections") or []):
                continue
            if query and not matches(rec, query):
                continue
            if len(self.results) >= self.max_shown:
                self.truncated += 1
            else:
                self.results.append(rec)
        return self.results

    def add(self, ids):
        """Pick works by id; returns True if anything new was picked."""
        added = False
        for rid in ids:
            if rid in self.by_id and rid not in self.picked:
                self.picked.append(rid)
                added = True
        return added

    def add_results(self, positions):
        """Pick the works at these positions in the current results."""
        return self.add([self.results[p].get("id") for p in positions
                         if 0 <= p < len(self.results)])

    def remove_positions(self, positions):
        """Un-pick the works at these positions in the picked list."""
        drop = set(self.picked[p] for p in positions
                   if 0 <= p < len(self.picked))
        self.picked = [rid for rid in self.picked if rid not in drop]
        return bool(drop)

    def picked_records(self):
        return [self.by_id[rid] for rid in self.picked]

    def hint(self):
        n = len(self.picked)
        if self.truncated:
            return ("Showing %d of %d matches — search to narrow them."
                    % (len(self.results), len(self.results) + self.truncated))
        if n == 0:
            return ("Double-click a work (or select it and press Add) to "
                    "cite it. Search again to add more.")
        if n == 1:
            return "1 work to cite. Search again to add more to this citation."
        return ("%d works to cite; they will be combined into one citation."
                % n)
