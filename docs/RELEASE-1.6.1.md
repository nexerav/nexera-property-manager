# Release 1.6.1

**Status: done, 2026-12-06.** Tag `v1.6.1` is released and https://demo.nexerav.com runs 1.6.1.
This is the patch that fixes the three findings listed at the end of `docs/RELEASE-1.6.0.md`.

## What was wrong, and why

1. **A field marked `hidden` still painted.** `app.css` had no `[hidden]` rule, and `.field` sets
   `display: flex`. An author rule beats the browser's own `[hidden] { display: none }`, so every field
   with a class that sets display stayed visible when the code hid it. That showed the Category and Vendor
   fields on an Income recurring rule, the Recovery category on ordinary income, and the Custom dates
   boxes in the toolbar. Fixed with `[hidden] { display: none !important; }` above the display rules.
2. **An optional date started on today.** At startup `app.js` filled *every* empty date input in a form
   with today, skipping only `#invoice-due`. A new recurring rule therefore arrived with an `End` of the
   same day, so the rule created no month after the one it started in — a silent functional bug, not just
   a look. Fixed by an explicit `optionalDates = ["invoice-due", "rule-end"]` list.
3. **The demo notice pushed the sign-in card aside.** The public demo's nginx injects a banner straight
   after `<body>`, and `auth.css` laid `body` out as a centred row. The banner became a second flex item,
   so the card sat beside it, off-centre. `body` is now a column, anything under `body` that is not `.box`
   stretches across the top, and `.box` uses `margin-block: auto` so it stays centred with or without a
   notice.
4. **The empty history said only "Nothing recorded yet."** The demo sample writes no activity lines on
   purpose (`docs/PLAN-1.6.0.md`, step 9), so the empty state was the only history a visitor could see.
   The wording now explains what will appear. No sample records were invented.

## Changes

| File | Change |
|---|---|
| `static/css/app.css` | `[hidden] { display: none !important; }` with the reason in a comment |
| `static/css/auth.css` | `body` is a column; `body > :not(.box)` spans the top; `.box` centres with `margin-block: auto` |
| `static/js/app.js` | `optionalDates` list for the startup date defaults; new history empty-state sentence |
| `tests/test_app.py` | `test_hidden_fields_stay_hidden_and_optional_dates_start_empty`, which asserts the CSS rule, the auth layout, the hidden rule fields, the empty End input, the optional-dates list, and the new wording |
| `version.py`, `CHANGELOG.md` | `1.6.1` and its section |

## Release

- Commit `7f45f81 Keep hidden fields hidden and leave optional dates empty`, pushed to `main`.
- Tests on `7f45f81`: success (full suite, including the `node` check this time).
- Annotated tag `v1.6.1`, message `Nexera Property Manager 1.6.1`, pushed.
- `release.yml` run 47633712364: `Build mac`, `Build windows`, `publish` all successful.
- Release is the latest and not a draft: `Nexera-Property-Manager-mac.zip` (20,632,511 bytes) and
  `Nexera-Property-Manager-windows.zip` (20,130,800 bytes), with the `## 1.6.1` notes and no `## 1.6.0`.

## Demo

`/opt/nexera-demo/app` was fast-forwarded to `7f45f81` (the two pin files are still the only dirty files,
kept by the owner's decision in `docs/RELEASE-1.6.0.md`) and rebuilt. No data migration: `demo_seed` stays 3,
so `ensure_demo_story()` did nothing and the sample was not regenerated. The nightly seed file is unchanged
and still installs a 1.6.0-era sample, which 1.6.1 renders the same way.

## Verification on the live demo (headless Chrome, 1440x857)

| Check | Measured |
|---|---|
| Notice above the card | bar rect left 24.0, right 1416.0, top 24.0 (full content width); card top 265.0, below the bar |
| Card centring | card left 540.0, right 900.0, centre 720.0 against viewport centre 720.0 — 0.0px offset |
| Income rule fields | no Category and no Vendor: both wrappers `display: none`, inputs 0.0x0.0px, `offsetParent` null |
| Date defaults | Start `2026-12-06`, End empty |
| Kind switched to Expense | Category (242.9x42.0px, "Utilities") and Vendor appear; back to Income hides both |
| Custom dates | From/To hidden at "Last 12 months" (0.0x0.0px) and visible at "Custom dates" (165.8x42.0px each) |
| History empty state | reads "No changes yet. Anything you add, edit, or delete on this page is listed here, newest first." |
| Version | sign-in footer `Version 1.6.1`; `/health` reports `1.6.1` |

Screenshots are in `/home/costa/work/ux-evidence/nexera-pm-1.6.1/`, outside this repository. No form was
submitted and no record was created, saved, or deleted during verification.
