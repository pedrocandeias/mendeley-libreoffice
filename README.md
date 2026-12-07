# Mendeley Cite for LibreOffice

[![CI](https://github.com/pedrocandeias/mendeley-libreoffice/actions/workflows/ci.yml/badge.svg)](https://github.com/pedrocandeias/mendeley-libreoffice/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![LibreOffice Writer](https://img.shields.io/badge/LibreOffice-Writer-18A303.svg)
![Python](https://img.shields.io/badge/Python-3.x-3776AB.svg)

A LibreOffice Writer extension that brings Mendeley citations to
LibreOffice, similar to the **Mendeley Cite** add-in for Microsoft Word:
search your Mendeley library, insert citations, and generate a formatted
bibliography that renumbers and restyles on refresh.

> **Not affiliated with, endorsed by, or sponsored by Mendeley or
> Elsevier.** "Mendeley" is a trademark of Elsevier; it is used here only
> to describe interoperability. This is an independent, unofficial
> project.

## Overview

Mendeley Cite for LibreOffice puts your reference library where your
writing happens. If you've used the Mendeley Cite add-in for Microsoft
Word, you already know the workflow — this brings that same experience to
LibreOffice Writer, which has never had an official Mendeley integration
of its own.

Instead of copying references by hand or juggling a separate citation
window, you write, place your cursor, and pull citations straight from
your Mendeley library through a searchable picker. Filter by any Mendeley
folder to narrow a large library down to the collection you're actually
drawing from, select one or several references at once, and add page
numbers or a prefix like "see" when you need them. The bibliography at
the end of your document is generated for you and stays in sync: add,
move, or delete a citation and a single Refresh renumbers everything,
re-sorts the reference list, and re-formats every entry.

It fits how researchers actually work. You can connect directly to your
Mendeley account over the official API and sync your library — including
its folder structure — or, if you'd rather not deal with API
credentials, point it at a BibTeX file exported from Mendeley and work
entirely offline. Five citation styles are built in — APA 7th, Harvard,
Chicago 17th author-date, IEEE, and Vancouver — covering both
author-date and numbered conventions, with automatic 2020a/2020b
disambiguation and citation-range collapsing handled the way each style
expects.

Because every citation carries a snapshot of its own reference data
embedded in the document, your files stay refreshable and portable even
when the original library isn't at hand — and switching a finished
manuscript from one style to another is a single menu click. It's a
lightweight, dependency-free extension: install the `.oxt`, and a
Mendeley menu appears in Writer.

## Features

- **Mendeley menu and toolbar in Writer**: Insert Citation, Edit
  Citation, Insert Bibliography, Refresh, Import from Mendeley Cite
  (Word), Settings.
- **Grouped citations**: search for a work and double-click it (or
  select it and press *Add*) to move it into *Works in this citation*;
  then search for the next one. Searching never drops works already
  added, and *Remove* takes one back out. They all go into one
  citation, e.g. `(Anderson et al., 2024; Baumann & Maria, 2023;
  Chadwell et al., 2020)`. The works are ordered the way
  the style wants — as in the reference list for APA and Chicago,
  chronologically for Harvard, by number for IEEE and Vancouver —
  whatever order you clicked them in, and each keeps its own page
  numbers, prefix and suffix.
- **Edit an existing citation**: double-click a citation, or right-click
  it and choose *Edit Citation (Mendeley)*, or click inside it and use
  *Mendeley ▸ Edit Citation*. You can change its page numbers, add or
  remove works, or adjust the prefix and suffix — no need to delete and
  re-insert. The
  picker opens with the citation's works already selected and its fields
  filled in. Works cited in the document but missing from your library
  are still listed, using the snapshot stored alongside the citation.
- **Refresh follows your library, even after merges**: each refresh
  re-reads every cited work from the library so corrections made in
  Mendeley reach the document. A citation is matched by Mendeley id
  first; when that id no longer exists (the work was merged with a
  duplicate, deleted and re-added, or came in from a Word document)
  it is matched by DOI, then by title, and the citation adopts the
  library record from then on. Only a work with no match at all keeps
  its stored snapshot.
- **Two library sources**
  - **BibTeX file** exported from Mendeley Reference Manager
    (*File → Export All → BibTeX*). Works offline, no API keys needed —
    this is the recommended way to start.
  - **Mendeley REST API**: sign in with OAuth2 and sync your library
    directly. Requires your *own* API application (client ID/secret) —
    see [Getting Mendeley API credentials](#getting-mendeley-api-credentials).
- **Built-in citation styles**: APA 7, APA 7 in European Portuguese
  (*s.d.*, *2.ª ed.*, *Consultado em …*), Harvard (Cite Them Right),
  Chicago 17th author-date, IEEE, Vancouver.
- **Standards and reports**: a standard number such as
  `ISO 7250-1:2017` (Mendeley's *Revision* field) and the edition are
  printed after the title, never twice and never invented.
- **Clickable DOIs and URLs**: the DOI or URL each style prints at the
  end of an entry is a real hyperlink (the resolver URL in APA, Harvard
  and Chicago; the bare identifier after `doi:` in IEEE and Vancouver),
  styled with Writer's *Internet Link* character style. A DOI field
  that holds the full `https://doi.org/...` address is recognised and
  not doubled.
- **Properly italicised bibliographies**: each style italicises what it
  should — the journal name and volume in APA, the journal or
  proceedings name in IEEE, the book title in a chapter reference, and
  nothing at all in Vancouver. Restyling rewrites the formatting along
  with the text, so no italics are left behind from the previous style,
  and they survive a `.docx` round-trip through Word. Every refresh also
  clears any other character formatting sitting on the entries, so a
  bibliography inserted after an all-caps heading does not stay in
  capitals for ever; its look comes from the *Bibliography 1* paragraph
  style, which is where to change it.
- **Live document model, like Mendeley in Word**: each citation is a
  bookmark (`MLO_C_<key>`) whose cluster payload — compressed JSON
  embedding the cited records — is stored in user-defined document
  properties (`MLO_DATA_<key>_n`, chunked to stay within Word's
  255-character property limit), so documents remain refreshable even
  without the library at hand. Numeric styles renumber by order of
  appearance; author-date styles get automatic `2020a`/`2020b`
  disambiguation; page locators, prefixes and suffixes are supported;
  the bibliography is the text spanned by the `MLO_BIBLIOGRAPHY`
  bookmark and is rebuilt on every refresh.
- **One undo step per command**: inserting a citation or refreshing a
  long document rewrites every citation and the whole bibliography, but
  a single *Ctrl+Z* takes it all back — the edits are grouped into one
  undo action and the view is locked while they run, so Writer neither
  flickers nor scrolls around.
- **Copy and paste works**: pasting a citation gives the copy its own
  identity on the next refresh, so it renders, renumbers and reaches the
  bibliography like any other citation instead of becoming dead text.
  (Pasting into a *different* document cannot carry the reference data,
  which lives in the source document's properties.)
- **Import from Mendeley Cite (Word)**: documents whose citations were
  inserted by the official Mendeley Cite add-in for Microsoft Word can
  be converted in place. The add-in stores each citation in a content
  control tagged `MENDELEY_CITATION_v3_<base64>`, carrying the full CSL
  record of every cited work, so the conversion keeps your citations,
  their page locators and the bibliography without needing your library
  at hand. The conversion is one-way — the Word add-in no longer
  recognises the converted citations — so it can be abandoned by closing
  the document without saving. Requires LibreOffice 7.4 or newer (older
  versions do not expose content controls to extensions).
- **DOCX-safe**: bookmarks and custom document properties survive
  round-trips through the `.docx` filter in both LibreOffice and
  Microsoft Word, so live citations are preserved whether you keep your
  manuscript in `.odt` or `.docx`. Documents written by 0.1.x (which
  stored citations in reference-mark names — an ODF-only construct) are
  still read, and the next *Refresh* migrates them to the new format.

## Install (easy way — no terminal needed)

1. **Download the extension.** Go to the
   [Releases page](https://github.com/pedrocandeias/mendeley-libreoffice/releases/latest)
   and, under **Assets**, click the `mendeley-libreoffice-x.y.z.oxt` file (e.g. `mendeley-libreoffice-0.6.3.oxt`) to download it.
   (If the browser warns about an unknown file type, keep it — an `.oxt`
   file is just a LibreOffice extension package.)
2. **Open LibreOffice Writer.**
3. In the menu bar, choose **Tools ▸ Extensions…** (in some versions:
   *Tools ▸ Extension Manager…*).
4. Click **Add…**, browse to your Downloads folder, select the
   `mendeley-libreoffice.oxt` file you just downloaded and confirm.
   Accept the license if asked.
5. Click **Close**, then **quit LibreOffice completely and open it
   again**.
6. Open any Writer document — a **Mendeley** menu now appears in the
   menu bar.

**First use:** choose **Mendeley ▸ Settings**. The simplest setup is a
BibTeX file: in Mendeley Reference Manager choose
*File ▸ Export All ▸ BibTeX*, save the `.bib` file, and point the
extension at it. No account sign-in or API keys are required for this
mode.

**If the Mendeley menu items do nothing** your LibreOffice build lacks
Python scripting (rare; the default builds all include it). On
Debian/Ubuntu, install the `libreoffice-script-provider-python` package
and restart.

**Updates** are offered in place: in *Tools ▸ Extensions…* click
**Check for Updates** and LibreOffice will find, download and install
any newer release by itself. You can still update by hand with **Add…**
on a freshly downloaded `.oxt`, and **Remove** uninstalls.

**Requires LibreOffice 7.0 or newer.** *Import from Mendeley Cite
(Word)* additionally needs 7.4, since older versions do not expose Word
content controls to extensions; that one command says so if you try it
on an older build, and everything else works regardless.

## Install from source (developers)

```sh
./install.sh
```

This builds the `.oxt` and installs it, auto-detecting native, snap and
flatpak LibreOffice installations. To remove it later:

```sh
./install.sh --uninstall
```

Alternatively, build and install by hand (`./build.sh`, then
`unopkg add --force dist/mendeley-libreoffice.oxt`), or use
*Tools ▸ Extensions… ▸ Add* and pick the freshly built `.oxt`.

## Usage

1. **Mendeley → Settings…** — pick a citation style and a library
   source:
   - *BibTeX*: browse to the `.bib` file you exported from Mendeley
     Reference Manager. Re-export whenever your library changes; the
     file is re-read on every use.
   - *API*: enter your client ID/secret, then **Sign in & sync**. Your
     browser opens for the Mendeley login; the library is cached locally.
     Use **Sync now** later to pull changes.
2. Place the cursor in your text and use **Mendeley → Insert
   Citation…** — type to filter, pick a **collection** from the
   dropdown to browse just that folder of your library, Ctrl-click for
   multiple works, and optionally add page numbers or a prefix
   (e.g. “see”). Collections come from your Mendeley folders when using
   the API source, or from the `mendeley-groups` BibTeX field when
   present (Mendeley Desktop exports it; Reference Manager currently
   does not).
3. To change a citation later, click anywhere inside it and choose
   **Mendeley → Edit Citation…**. The picker reopens with that
   citation's works selected and its page/prefix/suffix filled in;
   Ctrl-click to add or remove works. Leaving the page, prefix and
   suffix fields untouched preserves whatever each work already had, so
   a citation whose works carry different page numbers keeps them.
4. **Mendeley → Insert Bibliography** at the end of the document.
5. **Mendeley → Refresh Citations and Bibliography** after adding,
   moving or deleting citations, or after changing the style.

**Coming from Word?** Open the `.docx` in Writer and choose
**Mendeley → Import from Mendeley Cite (Word)…**. Citations written by
the official Word add-in are converted in place, keeping their page
locators and bibliography, after which they behave like any other
citation here. The conversion is one-way — the Word add-in will not
recognise them afterwards — so if you are not happy with the result,
close the document without saving.

The old Word reference list is cleared as part of the import, so you end
up with one bibliography rather than two: LibreOffice, opening the
`.docx`, keeps only the first entry inside Word's bibliography control
and leaves the rest of the list in the document as ordinary paragraphs,
and those strays are removed. Entries that no imported citation cites —
references added to the list by hand, or whose citation was deleted from
the text — are left where they are and reported at the end of the
import, since the generated bibliography cannot reproduce them.

Configuration, OAuth tokens and the library cache are stored in
`~/.config/mendeley-libreoffice/`, with `config.json` and `tokens.json`
readable only by you (they hold your API credentials).

To add metadata Mendeley cannot store, create `record_overrides.json`
in the same folder, keyed by the work's Mendeley id. Only
`resource_type` (e.g. `"database"`) and `accessed` (an ISO date, printed
as the retrieval date) are read, and they survive every sync:

```json
{"<mendeley-id>": {"resource_type": "database", "accessed": "2026-05-02"}}
```

## Getting Mendeley API credentials

The Mendeley API requires every application to identify itself with a
client ID and secret, and Mendeley/Elsevier does not publish shared
credentials for third-party plugins — so you register your own (free)
app once. The Settings dialog has a **How to get credentials…** button
with the same steps:

1. Go to <https://dev.mendeley.com> (the Mendeley developer portal).
2. Sign in with your Mendeley / Elsevier account.
3. Open **My Apps** → **Register a new app**.
4. Enter any name and description. Set the **redirect URL** to
   `http://localhost:8123`.
5. **Generate a client secret**, save the app, and note the **app ID**
   (this is the client ID — a short number) and the secret.
   In the extension's Settings, the **Redirect URI** field must match
   the redirect URL you registered *character for character* — even a
   missing or extra trailing slash makes Mendeley reject the sign-in
   with "Redirection URI does not match".
6. In Writer: *Mendeley → Settings…*, choose the API source, enter both
   values and click **Sign in & sync**. Your browser opens to authorize
   access; afterwards the library is cached locally and **Sync now**
   pulls updates.

> **If registration is unavailable**: Elsevier has at times closed the
> developer portal to new app registrations. In that case use the
> BibTeX source instead — in Mendeley Reference Manager choose
> *File → Export All → BibTeX* and point the extension at the exported
> file. You get the same citation features; just re-export when your
> library changes.

## Development

```
src/
  description.xml         extension metadata
  META-INF/manifest.xml   registers the Python component and Addons.xcu
  Addons.xcu              Mendeley menu + toolbar
  ProtocolHandler.xcu     routes org.mendeley.lo:* URLs to the component
  python/mendeley_lo.py   UNO protocol handler (org.mendeley.lo:*)
  python/pythonpath/mlo/  pure-Python core + UNO glue
    bibtex.py             BibTeX parser (no dependencies)
    styles.py             citation style renderers
    engine.py             ordering, numbering, disambiguation
    mendeley_api.py       OAuth2 + document fetch (stdlib only)
    config.py             config/tokens/library storage
    payload.py            cluster payload encoding + naming (no UNO)
    document.py           bookmarks, payload properties, bibliography, refresh
    dialogs.py            runtime-built UNO dialogs
    actions.py            menu command implementations
```

Run the tests (pure-Python core; no LibreOffice needed):

```sh
python3 -m unittest discover -s tests
python3 scripts/demo.py     # render the sample library in every style
```

The unit tests cover the pure-Python core only. The UNO layer —
`document.py`, the protocol handler and the Word importer — is covered
by integration tests that drive a real headless LibreOffice:

```sh
./scripts/run_uno_tests.sh
```

This builds the `.oxt`, installs it into a throwaway LibreOffice
profile, starts `soffice` headless on a UNO socket and runs every
`scripts/uno_*.py` test against it, cleaning up afterwards. It needs
`soffice`/`unopkg` on `PATH` and a `python3` that can `import uno`
(on Debian/Ubuntu: `sudo apt-get install libreoffice-writer
python3-uno`), and it must **not** be run as root, since `unopkg`
refuses to install a user extension for root. CI runs the same script
on every push.

The individual tests can also be run by hand against an already-running
soffice — see each script's header:

- `uno_smoke.py` — citation marks, bibliography, refresh and restyle.
- `uno_docx_roundtrip.py` — saves as `.docx`, reloads, restyles, and
  checks that pre-0.2 reference-mark citations migrate on refresh.
- `uno_word_import_test.py` — builds Word-style content controls,
  converts them and checks the import is idempotent.
- `uno_editing_test.py` — a refresh is one undo step, citations in
  tables and footnotes number in reading order, pasted copies are
  adopted as independent citations, Edit Citation finds the citation at
  the cursor and stores changes to it, and bibliography italics are
  applied and cleared correctly when restyling.
- `uno_dispatch_check.py` — every `org.mendeley.lo:*` command resolves
  to the protocol handler (requires the extension to be installed).

## Known limitations

- Bibliography entries carry italics and hyperlinks only; there is no
  small-caps, bold or superscript formatting, and in-text citations
  stay plain.
- Citations inside text frames, headers and footers refresh correctly
  but sort after body citations for numbering purposes. Citations in
  tables and footnotes/endnotes are numbered in reading order.
- The five styles cover the common cases but are not full CSL; styles
  live in `src/python/pythonpath/mlo/styles.py` and are easy to extend.
- Importing from Mendeley Cite (Word) leaves one empty, untagged content
  control behind per converted citation: LibreOffice offers no API to
  delete a content control, so they are emptied and stripped of their
  Mendeley tag instead. They are zero-length and inert — nothing
  recognises them as citations any more — but they do stay in the file.
- `.docx` files edited in Word keep their live citations (Word preserves
  the bookmarks and custom properties), but the citations are not
  recognised by the official Mendeley Cite add-in as its own. Conversion
  runs one way only: *Import from Mendeley Cite (Word)* brings Word
  documents into this extension's format, and there is no export back.

## Contributing

Issues and pull requests are welcome. The citation engine, BibTeX parser
and style renderers are pure Python with no LibreOffice dependency, so
they can be developed and tested from the command line (`python3 -m
unittest discover -s tests`). New citation styles are self-contained
classes in `src/python/pythonpath/mlo/styles.py`: implement the
`entry_*` methods for the reference types you care about, and
`italic_fields()` to say which parts of an entry are italic.

## Releases

Continuous integration runs the unit tests, the UNO integration tests
and builds the `.oxt` on every push. To cut a release, bump the version
in **all three** of

- `src/description.xml`
- `src/python/pythonpath/mlo/__init__.py`
- `update.xml` — both its `<version>` and the download URL, which must
  point at the `.oxt` the new tag will publish

then push a matching tag:

```sh
git tag v0.6.3
git push origin v0.6.3
```

The release workflow refuses to publish unless the tag matches all
three and the feed's download URL matches the asset it is about to
upload; it then rebuilds the extension and publishes a GitHub release
with the `.oxt` attached. `update.xml` is what *Check for Updates*
fetches, so a stale feed would offer users a dead link — hence the
check.

## License

Released under the [MIT License](LICENSE).
