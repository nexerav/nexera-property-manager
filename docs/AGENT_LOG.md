# Agent log

## 2026-12-06, the website's download button

What changed: On the live homepage at `/var/www/nexerav/index.html`, the free card's "Download on GitHub" button now points at `https://github.com/nexerav/nexera-property-manager/releases/latest` instead of the repository root, so it opens the newest release with the Mac and Windows zips. Nothing else on the page changed, and the footer "GitHub" link still goes to the repository. The previous file is kept as `index_backup_20261206_before_release_link.html`, because that directory has no version control. The old copy under the same path on the Cloud VM was not touched.

Why: The owner pointed out that nexerav.com sends people to GitHub to fetch the Windows and Mac files. The button did reach GitHub, but the repository page, where the downloads are a sidebar item rather than the thing in front of you; `releases/latest` resolves to `v1.6.1` directly.

Files: `/var/www/nexerav/index.html` (live site, not this repository), progress.md, docs/AGENT_LOG.md.

Verification: `https://www.nexerav.com/` serves `href="https://github.com/nexerav/nexera-property-manager/releases/latest"` on that button with `cf-cache-status: DYNAMIC`, so no Cloudflare purge was needed, and the origin on `127.0.0.1:8080` agrees. `.../releases/latest` answers 200 and lands on `/releases/tag/v1.6.1`. The two direct links in `README.md` (`/releases/latest/download/Nexera-Property-Manager-{mac,windows}.zip`) return 200 with 20,632,511 and 20,130,800 bytes, the same sizes as the `v1.6.1` assets, so the "latest" paths already track releases without changing.

Open items: the homepage still says only "Download on GitHub"; if the owner wants the two files named on the page, that is a copy change, not a link change.

## 2026-12-06 later, 1.6.1

What changed: Fixed the three findings listed at the end of `docs/RELEASE-1.6.0.md` and released them as 1.6.1. `static/css/app.css` gained `[hidden] { display: none !important; }` because `.field { display: flex }` beat the hidden attribute, which painted the Category and Vendor fields on an Income recurring rule, the Recovery category on ordinary income, and the Custom dates boxes in the toolbar. `static/js/app.js` no longer fills `#rule-end` with today at startup: every empty date input had been set to today except `invoice-due`, so a new recurring rule silently ended the day it began and created no later month. `static/css/auth.css` lays `body` out as a column and stretches anything under `body` that is not `.box`, because the public demo's nginx injects a banner straight after `<body>` and the row layout put the sign-in card beside it instead of centring it. The Settings history empty state now explains what will appear. `version.py` and `CHANGELOG.md` carry 1.6.1, one test covers all of it, tag `v1.6.1` was pushed, and the demo was rebuilt.

Why: The owner said "fix" after reading the three findings from the 1.6.0 verification, and the offer had been to fix them as a 1.6.1 patch release. The End date was the serious one: it was a functional bug, not a look.

Files: static/css/app.css, static/css/auth.css, static/js/app.js, tests/test_app.py, version.py, CHANGELOG.md, docs/RELEASE-1.6.1.md (new), progress.md, docs/AGENT_LOG.md.

Verification: `test_hidden_fields_stay_hidden_and_optional_dates_start_empty` passes. The suite gave 35 tests, 1 skipped, and only the known `node` error the demo image gives; CI on `7f45f81` ran the full suite with `node` and passed. `node --check static/js/app.js` was clean. `release.yml` run 47633712364 finished with both builds and `publish` successful, and the release is the latest with `Nexera-Property-Manager-mac.zip` (20,632,511 bytes) and `Nexera-Property-Manager-windows.zip` (20,130,800 bytes). The demo answers `1.6.1` on `/health` locally and publicly, with `demo_seed` still 3 and the sample untouched. Headless Chrome on the live demo measured the notice bar at left 24.0 to right 1416.0 with the card centre at 720.0 against a viewport centre of 720.0; no Category or Vendor on an Income rule (both 0.0x0.0px, `offsetParent` null) and both back at 242.9x42.0px when Kind is Expense; Start `2026-12-06` with End empty; From/To hidden until "Custom dates"; and the new history sentence.

Open items: `/opt/nexera-demo/app` still carries the two pin files as its only local changes. The nightly seed remains a static `demo_seed` 3 file, so its dates age. Screenshots sit in `/home/costa/work/ux-evidence/nexera-pm-1.6.1/`, outside the repository.

## 2026-12-06, 1.6.0 release and demo rebuild

What changed: Tagged `v1.6.0` (`9215ab5`, annotated, on `b1fa4b7`) and pushed the tag, so `release.yml` built the Mac and Windows downloads and published the release. Rebuilt https://demo.nexerav.com from 1.6.0: `/opt/nexera-demo/app` was fast-forwarded from `9d0341c` to `b1fa4b7`, which removed the guessed Lochaitis theme from the live checkout, and only the `Dockerfile` and `requirements.txt` pins were restored from a stash. Replaced the nightly sample at `/opt/nexera-demo/demo/rental_data.json` with a `demo_seed` 3 file generated by the app itself, because the old seed had no marker and `ensure_demo_story()` leaves such a file alone, so every 00:00 reset would have reverted the demo to a pre-1.6.0 sample. Wrote the plan and the record into `docs/RELEASE-1.6.0.md`.

Why: The owner asked whether GitHub had the latest work, then chose "both, in that order" for the two items `progress.md` listed as open: the release, and the demo rebuild.

Files: docs/RELEASE-1.6.0.md (new), progress.md, docs/AGENT_LOG.md.

Verification: `release.yml` run 47630242233 finished with `Build mac`, `Build windows`, and `publish` all successful; the release is the latest, not a draft, with `Nexera-Property-Manager-mac.zip` (20,632,574 bytes) and `Nexera-Property-Manager-windows.zip` (20,128,646 bytes), and its body carries the `## 1.6.0` section and no `## 1.5.1`. The demo answers `1.6.0` on `/health` locally on `127.0.0.1:5090` and through Cloudflare, and the sign-in page reads `Version 1.6.0`. Its books hold `demo_seed` 3 with 45 income rows (44 received, 1 outstanding), 1 recurring rule, 2 contacts, and no activity lines. `/opt/nexera-demo/reset-demo.sh` was run by hand, the same body the 00:00 cron runs, and the demo still showed 1.6.0 with `demo_seed` 3 afterwards. Headless Chrome against the public demo passed five checks with no console errors: version string, Received and Outstanding beside the totals (`Outstanding R 8,500.00`, matching the one outstanding row), the `Recurring rent and expenses` section and the Status column, 2 saved contacts with `Download books` returning `nexera-books-2026-12-06.json`, and a computed-style scan finding zero uses of the old `#13254f` or `#ff8a00`. The workbench suite was not run again: no application code changed, and the tag's own Tests run was green.

Open items: `/opt/nexera-demo/app` stays dirty by the two pin files, by the owner's choice; moving the pins into the repository is still a separate task. The `demo_seed` 3 seed file is static, so its dates will age and regenerating it is manual. Three cosmetic findings are listed at the end of `docs/RELEASE-1.6.0.md`: the demo banner sits beside the sign-in card instead of above it, a freshly reset demo shows an empty Settings history, and the recurring-rule form shows a Category dropdown and a pre-filled End date.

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
