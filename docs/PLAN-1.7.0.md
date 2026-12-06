# Plan 1.7.0 — import properties, and look up an address

**Status: planned 2026-12-06, not started.** Blocked on two things:

1. **A sample rates statement, redacted,** and the name of the municipality that issues it. A parser written
   without a real file is guesswork.
2. **A clean tree.** On 2026-12-06 another session held uncommitted edits in `app.py`,
   `templates/dashboard.html`, `static/js/app.js` and `tests/test_app.py`. Branch from `main` once those land;
   do not build on top of an uncommitted tree.

## Why

The Properties tab is typed in by hand, one unit at a time: name, address, type, expected rent, notes. A
landlord with six units retypes the same municipal data six times, then adds the rates as an expense by hand
every month. Both of those are the app's job.

Two additions, both on the Properties tab:

- **Upload a rates statement** — one municipal PDF becomes properties, and optionally the monthly rates
  expense that repeats itself from then on.
- **Look up an address** — type a street, pick the right address, and the property form fills itself.

## Scope

In: reading a rates statement that has a **text layer**, a preview before anything is saved, dedupe, an
optional recurring rates rule, and an address lookup that can be switched off.

Out: **OCR** (a scanned statement). OCR is listed as a Premium feature in `CHANGELOG.md` and
`tests/test_app.py` asserts `OCR bill scanning` is absent from the free page. 1.7.0 keeps that line: a scanned
PDF is recognised and answered with a plain message, not silently failed.

Out too: editing or deleting properties from the statement, multi-property bulk edit, and importing anything
other than the property and its rates line.

## A. Upload a rates statement

### The screen

A new section at the top of the Properties tab, above "Add or edit a property":

```text
Import
  [Upload a rates statement]   [Look up an address]
  Reads a municipal rates account (PDF). Nothing is saved until you choose the rows.
```

Choosing a file shows a preview table. **Nothing is written to the books until the owner ticks rows and
presses Add.** A mis-parsed statement written straight into the books is worse than typing it.

| ✓ | Name | Address | Type | Valuation | Rates a month | Status |
|---|---|---|---|---|---|---|
| ☑ | Unit 1 - 12 Loop Street | 12 Loop Street, Cape Town | Residential | R 1,850,000 | R 1,240.50 | New |
| ☐ | Unit 2 - 12 Loop Street | 12 Loop Street, Cape Town | Residential | R 1,420,000 | R 980.00 | Already added |

Then: `Add 1 property` · `Cancel`, and a tick box **"Also add the monthly rates as a recurring expense"**
(on by default, because that is the point of the feature).

### Where the data goes

| Statement field | Lands in |
|---|---|
| Stand or unit address | `address`, and a suggested `name` (`Unit 1 - 12 Loop Street`, editable in the preview) |
| Municipal valuation | new optional `rates.valuation` on the property, and shown in the preview |
| Account number | new optional `rates.account`, used for dedupe |
| Municipality | `rates.municipality` |
| Rates amount a month | a `recurring` rule: kind `expense`, category `Rates`, `day_of_month` from the statement, `start` the statement month, description `Municipal rates` |

`rates` is a new optional sub-object on a property: `{account, valuation, municipality, imported_at}`.
`normalize()` keeps it when present and does not invent it. Exports ignore it in 1.7.0; the rent roll keeps its
current columns.

### Parsing

`app.py` gains an `imports.py` module. Reading uses **`pypdf`** (pure Python, about 1 MB, works inside the
PyInstaller desktop zips). No OCR, no shelling out, no network.

```text
imports.py
  extract_text(blob) -> str            # raises StatementError with a plain reason
  parse_statement(text) -> [Candidate] # chooses a municipality parser, else the generic one
  Candidate = {name, address, kind, valuation, rates, account, day_of_month, start, confidence}
```

One parser per municipality, because the layouts differ in the account-number pattern, the address block, and
how "RATES" and the totals are labelled. Order of work: the owner's own municipality first, then a generic
parser that looks for a rates line, a valuation line, an account pattern and an address block, and says so
when its confidence is low. Additional municipalities are 50–100 lines each, and each needs a sample.

### Guards

- 5 MB cap (`5_000_001` read then reject, the same shape as the logo upload's 2 MB check).
- `%PDF-` header check before handing the bytes to `pypdf`.
- At most 10 pages parsed, and a whole-request time budget.
- Parsed in memory. **The statement is never written to `data/`** and never kept after the request.
- Dedupe on `rates.account`, then on the normalised address; a match is listed as "Already added" and cannot
  be ticked.
- Import is refused while `DEMO_MODE=1`, because the public demo must not become a PDF upload endpoint.

### Plain-language failures

| Case | Message |
|---|---|
| No text layer (scanned) | "This PDF is a picture. Reading it needs OCR, which is a Premium feature. Type the property in below." |
| Encrypted | "This PDF is password protected. Open it and print or export it as a plain PDF first." |
| Not a PDF | "That is not a PDF. Export the statement as PDF and try again." |
| Too large | "Keep the statement under 5 MB." |
| Nothing recognised | "No rates lines found. Nothing was saved." |

## B. Look up an address

A button beside the Address field on the property form: **Look up an address**. Typing `12 loop` returns up
to five matches, each with "Use this". Choosing one fills `address` (street, suburb, city, postcode) and, when
the result carries a unit or building number, suggests `name`. Nothing is saved until Add property, exactly as
today.

### The service

**OpenStreetMap Nominatim**, through our own endpoint:

- No API key and no billing, unlike Google Places.
- Storing the result is allowed under ODbL **with attribution**, which is what a books app needs. Google's
  Maps Platform terms restrict storing Places content beyond `place_id`, which is a licensing problem for an
  app that must keep an address forever.
- Polite use, enforced in code: a `User-Agent` of `NexeraPropertyManager/<version> (+https://www.nexerav.com)`,
  at most one request a second across the process, a 5 second timeout, 5 results, an in-memory cache of
  results for 24 hours, and a hard `ALLOW_LOOKUP=0` switch.

```python
# app.py
GET /api/lookup?q=<text>   ->  {"results": [{label, address, name_hint}], "source": "openstreetmap"}
```

`@login_required`. The endpoint never writes. If it cannot reach the service — offline, blocked, rate limited —
it answers 200 with an empty list and a `note`, so the form still saves by hand. A lookup never blocks a save.

### Privacy

The text the owner types leaves this machine for that one request, so the UI says so in one line under the
button: "Your search text is sent to OpenStreetMap to find the address." The README and `SECURITY.md` say the
same. Nothing is sent unless the button is pressed, and `ALLOW_LOOKUP=0` removes the button entirely for
anyone who does not want it.

## C. Google Places — optional, off unless a key is set

Only for an owner who insists. Both switches must be set:

```text
GOOGLE_MAPS_API_KEY=...     # their key, their billing
ALLOW_GOOGLE_LOOKUP=1       # second, deliberate switch
```

When both are set, the lookup endpoint prefers Google Places Autocomplete with session tokens, then Place
Details for the chosen result, and returns the same shape as Nominatim so the screen does not change. Only the
formatted address and `place_id` are read; no photos, reviews, or opening hours, so nothing extra is stored.

What the README must say plainly: the key is the owner's, the calls are billed to the owner, and Google's terms
limit how much Places content may be kept, which is why OpenStreetMap is the default and this is the fallback.
No key is ever committed, and the feature is silent when the key is missing.

## Endpoints

| Method | Path | Writes? | Notes |
|---|---|---|---|
| POST | `/api/properties/import/preview` | no | multipart `statement`; returns candidates, skips and a reason when it fails |
| POST | `/api/properties/import` | yes, once | JSON list of the ticked candidates plus `create_rule: true|false`; one save under the data lock |
| GET | `/api/lookup?q=` | no | Nominatim by default, Google when both switches are set |

All three are `@login_required`, all three are refused with `DEMO_MODE=1`, and the two import endpoints are
refused when `request.files` is missing or the body is not the expected shape.

The import writes in one pass: properties first, then the recurring rule these rows point at, then one
`activity` line — `Imported 3 properties from a rates statement` and, when a rule is made,
`Added recurring rates expense`. Activity labels carry no account digits.

## Data model

- `properties[]` gains an optional `rates` object. Present only when imported. `normalize()` keeps it, and the
  file written before 1.7.0 is still valid.
- `recurring[]` gains no new fields. An imported rates rule is an ordinary rule, editable and deletable like
  any other, and deleting it leaves the rows it already made.
- No new top-level keys, so `save_data()`'s contract in `AGENTS.md` is unchanged.

## Screen work

- `templates/dashboard.html`: a new section in `data-view="properties"` holding the two buttons, a hidden
  `<input type="file" accept="application/pdf">`, and the preview table (hidden until there are candidates).
  The property form gains the lookup button under Address and a result list.
- `static/js/app.js`: upload and render the preview, tick handling, the two POSTs, and the lookup with its
  empty, error and disabled states. `[hidden]` already works for all of it, because 1.6.1 fixed that rule.
- `static/css/app.css`: no new colours. The preview table reuses `.table-wrap`, and the status pills reuse the
  existing secondary and danger buttons.
- The import section is not rendered at all when `DEMO_MODE=1` or `ALLOW_IMPORT=0`.

## Tests

Fixtures are generated, not committed: `reportlab` is already a dependency, so the suite builds a small
statement PDF in a temp folder, parses it, and asserts the round trip. That also proves the text layer is
readable without shipping a municipal document into the repo.

| Test | What it pins |
|---|---|
| `test_statement_preview_writes_nothing` | preview returns candidates and the books file is byte-identical afterwards |
| `test_statement_import_creates_properties_and_one_rule` | two units become two properties and one `recurring` rule with category `Rates` |
| `test_statement_import_skips_a_duplicate` | the same account again is reported as already added and nothing is written |
| `test_statement_without_a_text_layer_is_refused` | an image-only PDF gets the OCR/Premium message, not a 500 |
| `test_statement_rejects_bad_input` | not a PDF, over 5 MB, encrypted, empty |
| `test_import_is_refused_in_demo_mode` | `DEMO_MODE=1` returns 403 and the section is absent from the page |
| `test_import_makes_no_network_call` | `urllib.request.urlopen` patched to raise; an import still succeeds |
| `test_lookup_fills_an_address` | `urlopen` patched with a recorded Nominatim payload; result shape and no write |
| `test_lookup_is_off_when_disabled` | `ALLOW_LOOKUP=0` gives an empty result and the button is absent |
| `test_lookup_failure_does_not_block_saving` | a timeout answers 200 with a note, and a property can still be added |

The suite runs in CI on Python 3.11 with `node` present, and in the `nexera-demo-demo` image, which is how the
commands in `AGENTS.md` stay honest.

## Security and privacy

- No statement file is stored; nothing is written to `data/` except properties, the optional rule, and the
  activity line.
- Size, page count, and time budgets are enforced before parsing, and `pypdf` runs in-process on bytes only.
- `ALLOW_IMPORT=0` and `ALLOW_LOOKUP=0` exist as kill switches. `SECURITY.md` gains both, plus the sentence
  that a lookup sends typed text to OpenStreetMap and that a rates statement never leaves the machine.
- `GOOGLE_MAPS_API_KEY`, when used, lives in `.env` only, is never echoed back, and is absent from the books
  file — the same rule `AGENTS.md` already sets for mail settings.

## Rollout

1. `version.py` to `1.7.0`, a `## 1.7.0` section in `CHANGELOG.md`, and README sections for the two buttons
   with the privacy line.
2. `pypdf` pinned in `requirements.txt`. The demo image rebuilds with it; the desktop zips get it through
   PyInstaller with no hidden imports needed.
3. Rebuild the demo only after the tag, as with 1.6.0 and 1.6.1. The import buttons stay hidden there because
   `DEMO_MODE=1`.
4. Tag `v1.7.0` only on the owner's word.

## Sizing

| Piece | Work |
|---|---|
| `imports.py` + one municipality parser + generic fallback | 1 day with tests |
| Preview screen and the two POSTs | half a day |
| Lookup endpoint, cache, throttle, UI, privacy copy | half a day |
| Extra municipality parsers | 1–2 hours each, and each needs a sample statement |
| Google Places, only if insisted | half a day, plus the owner's key and billing |

## Open questions

1. **A redacted statement, and the municipality.** Without it, step one is a parser for a document nobody has
   seen.
2. **Should the import create the rates rule by default,** or only when ticked? The plan says ticked by
   default, because a property with rates on its own statement is exactly what the rule is for.
3. **Nominatim or Google.** The plan defaults to Nominatim and treats Google as the opt-in extra. If Google is
   wanted as the default, that is a different set of terms to live with, and the README has to say so.
4. **Overhead properties.** A rates statement is always a physical stand, so the import never creates an
   `Overhead` property. Confirm that is right.

## Acceptance

- Upload one statement with three units: the preview shows three rows with the right address and monthly
  rates; adding them writes three properties and one `Rates` recurring rule; the dashboard shows this month's
  rates as outstanding.
- Upload the same statement again: everything is "Already added" and nothing is written.
- Upload a scanned statement: one plain sentence about OCR and Premium, and the form still works.
- Type `12 loop street` and press Look up: five addresses, one fills the form, and nothing is saved until Add
  property.
- With `ALLOW_LOOKUP=0` or no network: the button is gone or the lookup says so, and a property can still be
  added by hand.


