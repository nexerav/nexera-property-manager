# Plan 1.7.0 — upload a rates statement, and look up an address

**Status: scoped down by the owner on 2026-12-06.** The upload does **one** job: read the address off the
statement and fill the Properties section with it. Nothing else is imported.

## What it does

Two buttons at the top of the Properties tab.

1. **Upload a rates statement** (PDF). The app reads the address, then:
   - one address found → the property form fills itself (name and address) and the owner presses **Add
     property**, exactly as today;
   - several addresses found (a block of units) → they are listed with a tick each, and **Add selected** creates
     them.
   Nothing is written until the owner presses a button that says Add.
2. **Look up an address**. Type a street, pick the match, and the address field fills. OpenStreetMap
   Nominatim, no API key.

## Not in scope

- Rates amounts, municipal valuations, account numbers. The statement is read for the **address only**.
- Creating a recurring rates expense. The owner can still make one by hand on the Money tab; this button does
  not.
- **OCR.** A scanned statement has no text layer, and OCR is a Premium feature (`CHANGELOG.md`, and
  `tests/test_app.py` asserts `OCR bill scanning` is absent from the free page). A scanned PDF is answered with
  one plain sentence, not a crash.
- Google Places as a default. Nominatim first; Google stays an opt-in extra behind a key.

## Reading the address

New module `imports.py`. `pypdf` reads the text layer — pure Python, about 1 MB, works inside the desktop zips.

```python
extract_text(blob)        -> str            # raises StatementError with a plain reason
find_addresses(text)      -> [Candidate]    # Candidate = {name, address, confidence}
```

`find_addresses` is deliberately layout-agnostic, because every municipality prints differently:

- a line with a **street number and a street type** (`12 Loop Street`, `48B Main Rd`) is high confidence;
- a **unit, stand, erf, or portion** marker near it (`Unit 3`, `Erf 1234`, `Portion 2`) is folded into the name;
- a following line that looks like suburb and city is appended when present;
- labels such as `Address`, `Stand`, `Property`, `Site` are a hint, never a requirement.

Results are de-duplicated, capped at 20, and carry a confidence so the screen can say "check this". A statement
with nothing recognisable returns an empty list and a note, and the form stays usable by hand. A sample
statement still helps — it turns a good heuristic into an exact one for that municipality — but the feature
works without one.

## Endpoints

| Method | Path | Writes? | Returns |
|---|---|---|---|
| POST | `/api/properties/import/preview` | no | `{"candidates": [{name, address, confidence}], "note": "..."}` |
| GET | `/api/lookup?q=` | no | `{"results": [{label, address}], "source": "openstreetmap"}` |

Both are `@login_required`. The preview **never** writes: it parses and returns. Creating a property still goes
through the existing `POST /api/properties`, so the rules that already guard a property (name required, kind
validated, activity recorded) stay in one place. The import buttons are not rendered when `DEMO_MODE=1`.

## Guards

5 MB cap, `%PDF-` header check, 10-page limit, parsed in memory, **the statement is never written to `data/`**,
and no network call is made while reading it. `ALLOW_IMPORT=0` and `ALLOW_LOOKUP=0` remove the buttons.

## Tests

Fixtures are generated with `reportlab`, which is already a dependency, so no municipal document enters the
repo:

| Test | Pins |
|---|---|
| `test_statement_address_is_read_from_a_pdf` | a generated statement yields the right address and unit name |
| `test_statement_without_a_text_layer_is_refused` | an image-only PDF gets the OCR/Premium sentence, not a 500 |
| `test_statement_rejects_a_non_pdf` | wrong bytes, and an oversized upload |
| `test_statement_preview_writes_nothing` | the books file is byte-identical after a preview |
| `test_statement_import_is_refused_in_demo_mode` | `DEMO_MODE=1` gives 403 and no buttons on the page |
| `test_lookup_fills_an_address` | `urlopen` patched with a recorded Nominatim payload |
| `test_lookup_failure_does_not_block_saving` | a timeout returns an empty list and the form still saves |

## Acceptance

- Upload one statement with one address: the form fills, Add property saves it, and it appears in the rent roll.
- Upload one with three units: three rows, tick two, Add selected creates two.
- Upload a scanned statement: one plain sentence about OCR, and the form still works.
- Type an address and press Look up: matches appear, one fills the field, nothing saves until Add property.

## Build note

The code is written on branch **`feature/1.7.0`**, in a **separate git worktree** at
`~/work/nexera-pm-1.7.0`, because on 2026-12-06 another session held uncommitted edits in `app.py`,
`templates/dashboard.html`, `static/js/app.js`, and `tests/test_app.py`. Merging waits for that tree to be
clean.

What the branch adds:

| File | Change |
|---|---|
| `imports.py` | new: `extract_text()` and `find_addresses()`, with plain-language `StatementError`s |
| `app.py` | `POST /api/properties/import/preview` and `GET /api/lookup`, plus `ALLOW_IMPORT` / `ALLOW_LOOKUP` |
| `templates/dashboard.html` | the Import section on Properties, hidden when `DEMO_MODE=1` |
| `static/js/app.js` | upload → preview → fill or tick → Add, and the lookup list |
| `static/css/app.css` | one block for `#lookup-results`; no new colours |
| `requirements.txt` | `pypdf==5.1.0` |
| `tests/test_app.py` | eight tests, including a generated PDF and a patched `urlopen` |

Verified in an image built from the branch: **43 tests, 1 skipped, and only the known `node` error** the demo
image gives. The eight new tests pass. `node --check static/js/app.js` is clean.

Still to do at merge: `version.py` to `1.7.0` and a `## 1.7.0` CHANGELOG section (left for the release step, so
`main` keeps saying 1.6.1 until the release exists), then README copy, demo rebuild, and the tag on the owner's
word.
