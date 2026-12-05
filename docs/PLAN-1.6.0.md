# PLAN-1.6.0

Version 1.6.0 of `nexerav/nexera-property-manager`: the Nexera Figma layout, then five free bookkeeping additions.

**Status: not started. Blocked at step 0.** Nothing in this plan has been built. `version.py` says `1.5.1`, the latest tag is `v1.5.1`, and `main` is `9d0341c`.

**Why step 0 is blocked.** Step 0 needs a real Figma file: its URL, the file key, and the node id of the sign-in, overview, properties, money, invoices, maintenance, and settings frames. No such file is named in this repository, on the website, or in the home directory. Either the Nexera Ventures team (`accounts@nexerav.com`, `team::1699145933344454022`) already holds that design, or a new design has to be drawn there first. Step 0 says what to do meanwhile: "If those frames are missing, stop and ask." Until a file is named, steps 2 to 12 do not start.

The plan below is the text written on 2026-12-05, kept word for word. Notes added after that date sit at the end of this file, set apart, so the original still reads on its own.

It was recovered from Grok session `01a245df-e22f-75d0-bdac-50b6293fc6ac`, titled "Nexera 1.6.0 Figma and books plan", whose working directory was `/opt/nexera-demo/app`. That is why the plan was never in this repository. It is here now.

---

This is the plan for another model to execute. Do not start the work from this note until step 0 has a real Figma URL. Nothing below has been built.

## Result

Version **1.6.0** of `nexerav/nexera-property-manager`. The screens follow the Nexera Figma file. These five additions are in the free edition:

1. Recurring rent and recurring expenses.
2. Paid or outstanding on each income and expense row.
3. A saved list of tenants and vendors.
4. A download of the books file from Settings.
5. A short local history of adds, edits, and deletes.

Premium stays locked. The sentence stays: "Premium adds instant invoicing, invoices emailed straight from the platform, a property deal pipeline, and AI agents that handle the admin."

## Do not do

- Do not email invoices, add the property pipeline, or add AI agents.
- Do not add a second login, a tenant portal, Postgres, WhatsApp, or bill scanning.
- Do not commit `.env`, `data/rental_data.json`, or `data/logo.*`.
- Do not run `docker compose config`.
- Do not push a git tag. A tag matching `v1.6.0` starts `.github/workflows/release.yml` and builds the Mac and Windows downloads. Leave that until the owner asks.
- Do not rebuild the container `nexera-demo`, and do not edit `/var/www/nexerav` or `/opt/nexera-waitlist`. A push updates GitHub only.
- Do not commit the existing `Dockerfile` and `requirements.txt` edits in `/opt/nexera-demo/app`. Those pins were already dirty and are a separate task.
- Do not keep the theme already edited in this folder. It was guessed from the Lochaitis Trust CSS. It is not the Figma file.

## Where the code is

GitHub is `nexerav/nexera-property-manager`. Published code is **1.5.1**, commit `9d0341c`. `version.py` says `1.5.1`.

`AGENTS.md` says the working copy is `~/work/nexera-property-manager` on the home server, and that `/opt/nexera-demo/app` is the running demo and must not be the place that gets commits. On this machine that workbench folder does not exist. `/opt/nexera-demo/app` is the clone that was fast-forwarded to `9d0341c`, and it has uncommitted edits.

## Step 0. Get the Figma file

The signed-in Figma account is **Nexera Ventures** (`accounts@nexerav.com`), team **accounts's team**, key `team::1699145933344454022`. No Figma URL is stored in this repo, the website, or the home directory.

Open that team's files and take the file the owner means for this app. Record the URL, the file key, and the node id of each frame you will follow: sign-in, overview, properties, money, invoices, maintenance, settings. If those frames are missing, stop and ask. Do not invent a second layout.

Before any `get_design_context` call, load the `figma-design-to-code` skill. Use the frame's file key and node id. Copy layout, type, and colour from those frames. Keep the product name **Nexera Property Manager**. Do not copy the Lochaitis Trust logo, the Trust's unit names, or its tenant names.

## Step 1. Make a clean working copy

1. Clone `git@github.com:nexerav/nexera-property-manager.git` to `~/work/nexera-property-manager` if that folder is missing. If the push remote from this server has no key, use the remote that `/opt/nexera-demo/app` already uses, and say so in the pull request.
2. `git fetch`, `git status`, `git log --oneline -5`. Stop if the branch has commits or edits you did not make.
3. Branch from `main`: `release/1.6.0`.
4. Leave `/opt/nexera-demo/app` uncommitted. Do not copy its `Dockerfile` or `requirements.txt` into the workbench.

## Step 2. Apply the Figma design

Touch presentation only. Do not add the five features in this step.

Files:

- `static/css/app.css` for the signed-in page.
- `static/css/auth.css` for sign-in, forgot password, reset, desktop setup, desktop reset, and quit.
- `templates/dashboard.html`, `login.html`, `forgot.html`, `reset.html`, `setup.html`, `desktop_reset.html`, `quit.html`, `invoice.html`.

Rules:

- Keep every `data-tab` button. `static/js/app.js` switches sections with `.tabs button[data-tab]`.
- Keep the Premium controls visible, locked, and labelled Premium. They call `showPremium()` or open `WAITLIST_URL`.
- Money on screen stays `R 8,500.00`. `labels.format_zar` and `static/js/format.js` stay the source. The test looks for `--muted: #2d3748` in `app.css`. If Figma uses a lighter grey for help text, keep `#2d3748` for `.hint` and `.fine-print`.
- Do not add a font or icon CDN. Use Inter if it is named, then Segoe UI, then system-ui.
- One Gunicorn worker stays as it is.

## Step 3. Extend the books file

`save_data()` writes the whole JSON document. `normalize()` must keep every existing key and the new ones. Existing keys are `properties`, `income`, `expenses`, `maintenance`, `invoices`, `settings`, `auth`, and `demo_seed`.

Add these keys. An old file that lacks them still opens. The first save adds the empty lists. Do not rewrite a file on read.

- `contacts`: `{id, name, role, phone, email, notes}`. `role` is `Tenant`, `Vendor`, or `Both`.
- `recurring`: the rules in step 4.
- `activity`: the lines in step 8.

Income gains `status`: `received` or `outstanding`. Expense gains `status`: `paid` or `outstanding`. A missing status on an old row means `received` or `paid`, which is how those rows behave today.

Profit and loss still adds every row. Outstanding money is an extra pair of figures, not a reason to drop the row from the existing total.

## Step 4. Recurring rent and expenses

A rule is not a transaction. Store it in `recurring`:

- `id`, `kind` (`income` or `expense`), `property_id`, `amount`, `description`
- `day_of_month` from 1 to 28
- `start` and optional `end`, both `YYYY-MM-DD`
- `active` true or false
- For income: `income_type`, `recovery_category`, `tenant`
- For expense: `category`, `vendor`

When the signed-in dashboard loads, and only then, create the missing rows for each month from `start` through today, and not past `end`. Do not create a future month. The generated row stores `recurring_key` as the rule id plus `YYYY-MM`. A second load must not create the same row again. The row's `status` starts as `outstanding`. The user marks it received or paid by hand.

Put the rule form on the Money section. Deleting a rule does not delete rows already created.

## Step 5. Paid and outstanding

Add the status control to the income form, the expense form, and both tables in `templates/dashboard.html` and `static/js/app.js`.

`POST /api/income`, `PUT /api/income/<id>`, `POST /api/expenses`, and `PUT /api/expenses/<id>` read and save `status`. Reject any other value.

`GET /api/summary` keeps `income`, `expenses`, and `net` as the sum of every row. Add `income_received`, `income_outstanding`, `expenses_paid`, and `expenses_outstanding`.

The profit-and-loss, transaction, and rent-roll exports gain a Status column. Amounts stay in the same rand format.

## Step 6. Tenants and vendors

New routes, all signed in and behind `@uses_data`:

- `GET /api/contacts`
- `POST /api/contacts`
- `PUT /api/contacts/<id>`
- `DELETE /api/contacts/<id>`

The income tenant field, the expense vendor field, and the invoice tenant field list saved contacts and still allow a typed name. Saving a name that is not in the list adds a contact: `Tenant` from income or an invoice, `Vendor` from an expense. If the same name already exists as the other role, set the role to `Both`.

Keep the text fields `tenant` and `vendor` on the old rows. Do not require a contact id. Deleting a contact does not delete income, expenses, or invoices.

Show the list on Settings, under the organisation block.

## Step 7. Download the books

Add `GET /api/backup`, signed in, `@uses_data`. It returns the current JSON file as a download named `nexera-books-YYYY-MM-DD.json`, with `Cache-Control: no-store`.

The file is the same document as `data/rental_data.json`, including `auth`, because a restore has to keep the password. It must not include `SECRET_KEY`, `APP_PASSWORD`, or SMTP values.

Settings gets a button, **Download books**, with the line: this file is the books and the password hash. Keep it private.

## Step 8. Local history

Add `record_activity(data, action, area, label)` and call it immediately before each successful `save_data()` on properties, income, expenses, maintenance, invoices, contacts, recurring rules, settings, and the logo.

Each line is `{id, at, action, area, label}`. `at` is UTC `YYYY-MM-DDTHH:MM:SSZ`. `action` is `add`, `edit`, or `delete`. `label` is a short description such as "Rent, Unit A, R 8,500.00". Never put a password, a reset token, or the password hash in `label`. A password change records "Password changed" and nothing else.

Keep the newest 200 lines. Show the newest 30 on Settings under **History**. This is not the Trust audit log and it is not a second user.

## Step 9. Demo sample

Bump `DEMO_SEED_VERSION` in `demo_data.py` from 2 to 3. The new sample, still fictional, includes:

- the three units and Company Expenses already in the story
- one active recurring rent rule
- one outstanding rent row and one paid expense row
- two contacts, a tenant and a vendor
- no activity lines, so a fresh demo does not show a fake history

`ensure_demo_story()` already replaces an older `demo_seed` and leaves a file that has rent and no `demo_seed` marker alone. Keep that rule. Keep `settings` and `auth` when the sample is refreshed.

## Step 10. Tests

Run `python3 -m unittest tests.test_app -v` on Python 3.11. Add tests in `tests/test_app.py` for all of the following:

- An old file without `contacts`, `recurring`, `activity`, or `status` still loads.
- A recurring rule creates one row for the current month, and a second load does not create another.
- No row is created for a future month.
- An outstanding income row stays inside the existing income total and is also counted in `income_outstanding`.
- A new tenant name creates one contact, and the same name on an expense becomes `Both`.
- `GET /api/backup` is 401 when signed out and a JSON download when signed in.
- Deleting an income row adds one history line, and a password change does not put the password in that line.
- The Premium description and the locked controls are still present.
- `format_zar(8500)` is still `R 8,500.00`.
- `DEMO_MODE=1` still refuses a password reset.

## Step 11. GitHub page

These are the pages GitHub renders. Update them in the same branch.

- `version.py`: `VERSION = "1.6.0"`. The sign-in page and `/health` read this.
- `CHANGELOG.md`: a 1.6.0 section that names the design source as the Figma file URL, then the five additions, and says existing totals still include outstanding rows.
- `README.md`: the five additions in the free-edition list. Premium text unchanged. Replace `docs/screenshots/overview.png`, `money.png`, `invoices.png`, and `settings.png` with shots of the new screens using the fictional demo only. Leave the tour GIF comment as it is.
- `progress.md`: set the date, name the branch, and say the public demo is still the previous image until someone rebuilds it.
- `AGENTS.md`: add `contacts`, `recurring`, and `activity` to the list of keys a save must keep, and state the recurring and status rules in a few lines.

## Step 12. Pull request

Commit on `release/1.6.0`. Push that branch. Open a pull request into `main` titled `1.6.0: Figma layout and five bookkeeping additions`. The description lists the Figma URL, the five additions, the test command, and these limits: no tag, no desktop release, no demo rebuild.

After it is merged, stop. Rebuilding https://demo.nexerav.com is a separate instruction.

---

## Notes added after 2026-12-05

- The "Where the code is" section above says the workbench folder does not exist on the machine it was written on. The workbench now exists on the home server `nexerav` at `~/work/nexera-property-manager`: a clone of GitHub on `main`, no local edits. Its remote is `git@github-pm:nexerav/nexera-property-manager.git`, which uses this repository's own deploy key, `~/.ssh/nexera_pm_github`, and a push from `nexerav` works. A GitHub deploy key serves one repository only, so the older `nexerav_github` key cannot be reused here.
- `/opt/nexera-demo/app` no longer holds only the dirty `Dockerfile` and `requirements.txt` pins. It also holds the theme guessed from the Lochaitis Trust CSS, in `static/css/app.css`, the templates, and its own `progress.md`. Step 2 says not to keep that theme, so do not copy it into the workbench, and do not copy the pins either.
- 2026-12-05: the owner accepted the slate-and-teal theme in `docs/DESIGN-1.6.0.md`, so the Figma gate in step 0 is closed and step 2 is done.
- 2026-12-05: steps 3 to 12 are done as well. Recurring rules, paid and outstanding, contacts, the books download, and the local history are on `main`, the demo sample is `demo_seed` 3, `version.py` says `1.6.0`, and the four screenshots are new. `CHANGELOG.md` carries the 1.6.0 section. No tag was pushed and the demo was not rebuilt.
