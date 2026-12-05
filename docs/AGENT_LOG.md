# Agent log

## 2026-12-05, 1.6.0

What changed: Built the five free additions from `docs/PLAN-1.6.0.md` on branch `release/1.6.0`, one commit each. `Migrate the books file to 1.6.0` was folded into the recurring commit, which carries the schema: `contacts`, `recurring`, `activity`, and `status` on income and expense, with old rows defaulting to received or paid. Recurring rules turn into rows on the signed-in dashboard only, keyed by rule and month, never for a future month. Paid and outstanding is a control on each row and extra figures beside the existing totals, with a Status column in the profit and loss, transactions, and rent-roll exports. Typed tenant and vendor names are saved as contacts. Settings downloads the books file and shows the newest 30 of the last 200 changes. The demo sample moved to `demo_seed` 3. `version.py` says `1.6.0`.

Why: The owner accepted the plan and asked for all five, one commit per feature.

Files: app.py, exports.py, demo_data.py, version.py, CHANGELOG.md, README.md, AGENTS.md, progress.md, templates/dashboard.html, static/js/app.js, static/css/app.css, tests/test_app.py.

Verification: `python3 -m unittest tests.test_app -v` grew from 24 tests to 34; the only error is the `node` binary the demo image lacks, which a pristine `9d0341c` also gives. Rendered the changed screens in headless Chrome against a `DEMO_MODE=1` copy.

Open items: 1.6.0 is merged to `main` and pushed. Still open: no `v1.6.0` tag, no desktop release, and no demo rebuild, until the owner asks. The `nexera_github` deploy key stays bound to `nexerav/nexerav.com`; this repository uses `~/.ssh/nexera_pm_github` through the `github-pm` alias.

## 2026-12-05 later

What changed: Proposed and built a theme for 1.6.0 on branch `release/1.6.0`: slate and teal, a white app bar with a hairline, teal as the only accent, tabular figures for money, and quiet Delete buttons that go solid red only when armed. `static/css/app.css` now carries every colour as a token. New `static/css/auth.css` replaces the seven inline `<style>` blocks on the standalone pages. `templates/invoice.html` and the chart colours in `static/js/app.js` follow the same tokens. `docs/DESIGN-1.6.0.md` records the palette with measured contrast.

Why: `docs/PLAN-1.6.0.md` step 0 wanted a Figma file and none exists, so no design source was available for step 2. The owner asked for a new design on 2026-12-05.

Files: static/css/app.css, static/css/auth.css, templates/login.html, forgot.html, reset.html, setup.html, desktop_reset.html, quit.html, invoice.html, static/js/app.js, docs/DESIGN-1.6.0.md, progress.md, docs/AGENT_LOG.md.

Verification: every colour pair computed against WCAG 2.1 and all clear AA for normal text; the dimmed Premium text was moved from `#64748b` to `#5f6b7a` after it measured 4.23:1. Suite on Python 3.11 gave 22 passed, 1 skipped, and the known `node` error a pristine checkout also gives. Rendered in headless Chrome against a `DEMO_MODE=1` copy at 1440px and 430px: sign in, overview, money, settings, an invoice, and the Premium notice.

Open items: steps 3 to 12 of `docs/PLAN-1.6.0.md`, the five bookkeeping additions, are not started. The theme is accepted and on `main`.

## 2026-12-05

What changed: Wrote the 1.6.0 plan into `docs/PLAN-1.6.0.md`, word for word as it was drafted, with a status header that says it is not started and blocked at step 0 because no Figma file is named. Pointed `progress.md` and `AGENTS.md` at it, so the next session finds the plan in the two files it reads first. Corrected the machine facts those files still had from 2026-11-26: the workbench is on `nexerav`, `origin` is the `github-pm` alias with this repository's own deploy key, `/opt/nexera-demo/app` also carries the guessed theme, and the test command that works on `nexerav` is the one inside the `nexera-demo-demo` image.

Why: The 1.6.0 plan existed only in a Grok session whose working directory was `/opt/nexera-demo/app`, so a new session reading `progress.md` and `AGENTS.md` had no idea 1.6.0 existed.

Files: docs/PLAN-1.6.0.md, progress.md, AGENTS.md, docs/AGENT_LOG.md.

Verification: `grep -rn 'PLAN-1.6.0'` reaches the plan from `progress.md` and `AGENTS.md`. Docs only, so the suite can only come out unchanged: `nexerav` has no pip, venv, or Flask, so it ran in the existing `nexera-demo-demo` image on Python 3.11 and gave 22 passed, 1 skipped, and 1 error for the `node` binary that image lacks. A pristine copy of `9d0341c` gave the same 22, 1, 1. No live directory touched, no tag, no demo rebuild.

Open items: none on the push path. The dedicated key `~/.ssh/nexera_pm_github` was added 2026-12-05 with write access, `ssh -T git@github-pm` answers `Hi nexerav/nexera-property-manager!`, and `492ce79` pushed to `main`. Before that, `git push` returned `denied to deploy key` for the older keys, and adding `nexerav_github.pub` here answered "key already in use", because a GitHub deploy key serves one repository only.

Step 0 still needs the Figma URL, file key, and the seven frame node ids. No design exists yet, so a design has to be drawn in the Nexera Ventures team (`team::1699145933344454022`) or the owner names the file. Steps 2 to 12 wait on that.

## 2026-11-26 later

What changed: The workbench is the home server `nexerav`, not the rented server. GitHub remains the sync. The rented server `156.155.253.123` is being cancelled.

Why: The owner is cancelling the Cloud VM. That name means the rented machine, not the computer at the house.

Files: AGENTS.md, progress.md, docs/AGENT_LOG.md.

Verification: Docs only. `nexerav` still has no GitHub SSH key, so the clone was not moved in this change.

## 2026-11-26

What changed: Recorded where this app is edited and where the demo, website, and waitlist run. Added `AGENTS.md` and `progress.md`.

Why: The next coding session needs one workbench directory, and the live folders are not that directory.

Files: AGENTS.md, progress.md, docs/AGENT_LOG.md.

Verification: The workbench clone is `~/work/nexera-property-manager` on the Cloud VM. No live directory was edited.

## 2026-11-11

What changed: Version 1.5.0 adds a double-click Mac and Windows app. The first page asks for a password, the app creates its own secret key, and the books stay in Documents/Nexera Property Manager. Server installs still require SECRET_KEY and APP_PASSWORD. GitHub release workflow builds the zips and publishes the changelog.

Why: Landlords should not have to use a terminal.

Files: desktop.py, app.py, auth.py, version.py, templates/setup.html, templates/desktop_reset.html, templates/quit.html, templates/login.html, templates/dashboard.html, scripts/build_desktop.py, scripts/release_notes.py, .github/workflows/release.yml, README.md, CHANGELOG.md, SECURITY.md, tests/test_app.py.

Verification: `python3 -m unittest tests.test_app -v` passed, including a live desktop process that served the password page on 127.0.0.1.

Open items: Mac and Windows will warn on first open until the downloads are signed with a paid developer certificate. The desktop server binds on 127.0.0.1 without a DNS lookup, and a headless run does not wait on a dialog. On Windows, a password reset with no console exits instead of waiting for a key.

Version 1.5.1 zips the Mac app with ditto so the shortcuts inside the app survive. The 1.5.0 Mac zip stored copies instead, and macOS called the app damaged. On current macOS the first open is System Settings, Privacy & Security, Open Anyway. Right-click Open remains the path on older Macs.
