#!/usr/bin/env python3
"""Drive the real Insert/Edit Citation dialog against a live soffice.

The dialog is modal, so its execute() is swapped for a script that plays
the user's part — typing searches, highlighting results, pressing Add and
Remove — and then presses Insert. This checks that the UNO controls and
listeners are wired as picker.PickState expects, including the reported
bug: pick a work, search for another, and the first must stay picked.

Run like uno_smoke.py: soffice headless listening on port 2002.
"""

import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + "/src/python/pythonpath")

import uno  # noqa: E402


def connect(port, attempts=30):
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local)
    url = ("uno:socket,host=localhost,port=%d;urp;"
           "StarOffice.ComponentContext" % port)
    for _ in range(attempts):
        try:
            return resolver.resolve(url)
        except Exception:
            time.sleep(1)
    raise SystemExit("could not connect to soffice on port %d" % port)


results = []


def check(label, cond):
    print(("PASS  " if cond else "FAIL  ") + label)
    results.append(bool(cond))


def rec(rid, family, year, title):
    return {"id": rid, "type": "article-journal", "title": title,
            "authors": [{"family": family, "given": "A."}], "year": year}


LIB = [rec("a", "Anderson", 2024, "Wearables in the clinic"),
       rec("b", "Baumann", 2023, "Seating ergonomics"),
       rec("c", "Chadwell", 2020, "Prosthetic socket design"),
       rec("r", "Rodríguez", 2019, "Anthropometry of children")]


def press(dialog, name, done, timeout=5.0):
    """Click a button the way a user would, through accessibility.

    The click reaches the dialog's listener asynchronously, so wait until
    done() reports its effect (or time out and let the check fail).
    """
    dialog.getControl(name).getAccessibleContext().doAccessibleAction(0)
    end = time.time() + timeout
    while time.time() < end and not done():
        time.sleep(0.05)


def items(dialog, name):
    return list(dialog.getControl(name).getItems())


class _Scripted:
    """Wraps the dialog so execute() runs a scenario instead of blocking."""

    def __init__(self, dialog, scenario):
        self._dialog = dialog
        self._scenario = scenario

    def execute(self):
        return self._scenario(self._dialog)

    def __getattr__(self, name):
        return getattr(self._dialog, name)


def run_dialog(ctx, scenario, preset=None):
    from mlo import dialogs
    real = dialogs.make_dialog

    def scripted(*args, **kw):
        dialog, model = real(*args, **kw)
        return _Scripted(dialog, scenario), model

    dialogs.make_dialog = scripted
    try:
        return dialogs.insert_citation_dialog(ctx, LIB, preset)
    finally:
        dialogs.make_dialog = real


def test_search_keeps_pick(ctx):
    seen = {}

    def scenario(d):
        search = d.getControl("search")
        results_list = d.getControl("list")
        search.setText("anderson")
        seen["first"] = items(d, "list")
        # Reported bug: highlight a work, then search for another.
        results_list.selectItemPos(0, True)
        search.setText("chadwell")
        seen["picked_after_search"] = items(d, "picked")
        seen["results_after_search"] = items(d, "list")
        results_list.selectItemPos(0, True)
        press(d, "add", lambda: len(items(d, "picked")) == 2)
        seen["picked_after_add"] = items(d, "picked")
        search.setText("")
        seen["results_all"] = items(d, "list")
        seen["hint"] = d.getControl("hint").getText()
        return 1

    out = run_dialog(ctx, scenario)
    check("search narrows results",
          len(seen["first"]) == 1 and "Anderson" in seen["first"][0])
    check("highlighted work survives a new search",
          len(seen["picked_after_search"]) == 1
          and "Anderson" in seen["picked_after_search"][0])
    check("Add button picks the highlighted result",
          len(seen["picked_after_add"]) == 2)
    check("picked works leave the results list",
          len(seen["results_all"]) == 2)
    check("hint reports two works", "2 works" in seen["hint"])
    check("insert returns both works",
          out is not None
          and sorted(it["rec"]["id"] for it in out) == ["a", "c"])


def test_remove_and_accents(ctx):
    seen = {}

    def scenario(d):
        d.getControl("search").setText("rodriguez")
        seen["accent"] = items(d, "list")
        seen["picked_start"] = items(d, "picked")
        d.getControl("picked").selectItemPos(0, True)
        press(d, "remove", lambda: len(items(d, "picked")) == 1)
        seen["picked_after_remove"] = items(d, "picked")
        d.getControl("pages").setText("12")
        return 1

    preset = [{"rec": LIB[1], "locator": "", "prefix": "", "suffix": ""},
              {"rec": LIB[2], "locator": "", "prefix": "", "suffix": ""}]
    out = run_dialog(ctx, scenario, preset)
    check("accent-insensitive search finds Rodríguez",
          len(seen["accent"]) == 1 and "Rodríguez" in seen["accent"][0])
    check("editing starts with the citation's works picked",
          len(seen["picked_start"]) == 2)
    check("Remove un-picks a work", len(seen["picked_after_remove"]) == 1)
    check("save returns the remaining work with its pages",
          out is not None and [it["rec"]["id"] for it in out] == ["c"]
          and out[0]["locator"] == "12")


def test_highlight_counts_on_insert(ctx):
    def scenario(d):
        d.getControl("search").setText("baumann")
        d.getControl("list").selectItemPos(0, True)
        return 1        # Insert without pressing Add

    out = run_dialog(ctx, scenario)
    check("a highlighted result is cited on Insert without Add",
          out is not None and [it["rec"]["id"] for it in out] == ["b"])


def test_cancel(ctx):
    def scenario(d):
        d.getControl("list").selectItemPos(0, True)
        return 0

    check("cancel returns None", run_dialog(ctx, scenario) is None)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 2002
    ctx = connect(port)
    test_search_keeps_pick(ctx)
    test_remove_and_accents(ctx)
    test_highlight_counts_on_insert(ctx)
    test_cancel(ctx)
    if not all(results):
        print("PICKER TESTS FAILED")
        sys.exit(1)
    print("PICKER TESTS OK")


if __name__ == "__main__":
    main()
