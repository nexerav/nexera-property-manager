# DESIGN-1.6.0

The look for 1.6.0: **slate and teal**. One accent, one shadow, hairline borders, and a white app bar instead of the dark navy band.

**Status: applied on branch `release/1.6.0`, not merged, not on `main`.** The owner asked for a new design on 2026-12-05. `docs/PLAN-1.6.0.md` step 0 wanted a Figma file; none exists, so this file is the design source for step 2 unless the owner names a Figma file instead. The five bookkeeping additions are untouched and still wait behind that decision.

This is a re-skin, not a rebuild: every class name, every `data-tab` button, every Premium control, and every route is as it was. The money format `R 8,500.00` is unchanged. Nothing loads from a CDN.

## Palette

Measured with the WCAG 2.1 relative luminance formula, not estimated.

| Token | Hex | Used for | On | Contrast |
|---|---|---|---|---|
| `--ink` | `#0f172a` | body text, headings, card values | `--surface` | 17.85:1 |
| `--muted` | `#2d3748` | hints, labels, table heads, footer | `--surface` | 11.99:1 |
| `--muted` | `#2d3748` | same, over the page | `--bg` | 10.94:1 |
| `--nav-text` | `#475569` | inactive tabs, Log out | `--surface` | 7.58:1 |
| `--accent` | `#0f766e` | primary buttons, links, active tab | `--surface` | 5.47:1 |
| white | `#ffffff` | button and tab text | `--accent` | 5.47:1 |
| white | `#ffffff` | hovered button text | `--accent-dark` | 7.58:1 |
| `--locked-text` | `#5f6b7a` | Premium and disabled controls | `#eef2f7` | 4.83:1 |
| `--green` | `#047857` | positive amounts | `--surface` | 5.48:1 |
| `--red` | `#b91c1c` | negative amounts, Delete text | `--surface` | 6.47:1 |
| `--warn-ink` | `#78350f` | banner text | `--warn` | 8.75:1 |

Every pair clears WCAG AA for normal text. `#2d3748` stays the muted colour on purpose: `tests/test_app.py` looks for `--muted: #2d3748` in `static/css/app.css`, and at 12:1 it is already far above AA.

Surfaces: `--bg` `#f1f5f9` for the page, `--surface` `#ffffff` for cards, `--line` `#e2e8f0` for hairlines, `--line-strong` `#cbd5e0` for input and button edges.

## Type

`Inter`, then `system-ui`, then `-apple-system`, then `Segoe UI`. No webfont request; Inter is used when the computer already has it.

- Page text 1rem, helpers 0.82rem, fine print 0.85rem.
- Card labels and table heads: 0.75rem, weight 650, uppercase, letter-spacing 0.05em, colour `--muted`.
- Card values: 1.45rem, weight 700, `--ink`, `font-variant-numeric: tabular-nums` so money columns align.
- Numeric table cells are right aligned and tabular.

## Surfaces and states

- Cards, sections, toolbars: radius 12px, 1px `--line` border, one shadow token (`--shadow`). Stat cards get a 3px `--accent` top edge so the eye finds them.
- Inputs and buttons: radius 8px. Focus is a 2px teal ring at 35% alpha, never a colour-only change.
- The app bar is white with a hairline underneath, capped at the same 1100px as the content, so the tabs line up with the cards.
- Delete in a table is quiet by default (white, red text, pale red border). The first press arms it, and the armed button is the only solid red on the page.
- Premium stays visible and locked: dashed border, `--locked-text`, and the PREMIUM tag.

## Files

- `static/css/app.css` — tokens plus every signed-in component. The token block is the only place a colour is written down.
- `static/css/auth.css` — new. Carries the same tokens for sign in, forgot password, reset, desktop setup, desktop reset, and quit. Each of those pages used to keep its own copy of the colours in a `<style>` block; they now link this file.
- `templates/login.html`, `forgot.html`, `reset.html`, `setup.html`, `desktop_reset.html`, `quit.html` — inline styles replaced by the link.
- `templates/invoice.html` — same tokens, kept inline so the sheet prints on its own. Print and the two downloads are separated: Print is solid, the downloads are outlined.
- `static/js/app.js` — chart bars `#0f766e` for income and `#dc2626` for expenses.

Keep the two `:root` blocks in `app.css` and `auth.css` in step. They are duplicated because the standalone pages must not pull in the signed-in component rules.

## Verified

- Contrast: every pair in the table above, computed from the tokens as they are written in `app.css`.
- Suite: `python3 -m unittest tests.test_app -v` on Python 3.11, 22 passed, 1 skipped, and the known `node` error that a pristine `9d0341c` checkout also gives.
- Rendered at 1440px and 430px in headless Chrome against a `DEMO_MODE=1` copy with sample books: sign in, overview, money, settings, an invoice, and the Premium notice. Tabs scroll sideways on a narrow screen, cards fall from two across to one, and no row action wraps.
