# AGENTS.md

Free self-hosted property manager. Flask serves the pages and the JSON file is the books. **Read `progress.md` first** for what is live, then `docs/PLAN-1.6.0.md` when the task is 1.6.0. GitHub is `nexerav/nexera-property-manager`. The public pages are the [README](README.md). This file is where to edit.

This is not the Lochaitis Trust ledger (`lt.nexerav.com`, `dev.nexerav.com`), not the Nexera P/L (`pl.nexerav.com`), and not NxtDoor. Do not apply their rules or edit their folders from here. The ledger moves last.

## Where to work

The Cloud VM is the rented server `lochaitistrust.co.za` at `156.155.253.123`. This name means that rented machine, not the computer at the house. It is being cancelled. Do not keep code, books, or the only copy of a site on it.

The machine that stays is the home server `nexerav` (`192.168.68.100`). Edit there. GitHub is the sync. The directory to start Grok in is:

```text
~/work/nexera-property-manager
```

on `nexerav`. **A push from `nexerav` works, through this repository's own key.** The other keys in `~/.ssh` are deploy keys bound to one repository each: `nexerav_github` answers as `nexerav/nexerav.com`, `github-pl` as `nexerav/nexera-pl-manager`, and so on. A GitHub deploy key serves one repository only, so a key already used elsewhere cannot be added here: GitHub answers "key already in use". Plain `git@github.com` has no key on that machine.

This repository's key is `~/.ssh/nexera_pm_github`, and the `github-pm` host alias in `~/.ssh/config` uses it. `origin` is `git@github-pm:nexerav/nexera-property-manager.git`, and `ssh -T git@github-pm` answers `Hi nexerav/nexera-property-manager!`. The key has write access. To replace it, make a new key, add the `.pub` under Settings, Deploy keys, tick **Allow write access**, and point the alias at it. A push updates GitHub. A push does not restart the demo.

The workbench clone is on `nexerav` at `~/work/nexera-property-manager`. Do not copy another machine's private key onto the home server.

## Where the running copies are

These are on the home server `nexerav` (`192.168.68.100`). Cloudflare Tunnel `nexerav-home` publishes the names. Do not start a coding session in these directories. Do not commit in them; the workbench above is the only place a commit comes from.

| What | Public name | Directory on the home server |
|---|---|---|
| This app, the public demo | https://demo.nexerav.com | `/opt/nexera-demo` (code in `/opt/nexera-demo/app`, compose file `docker-compose.demo.yml`) |
| Website | https://nexerav.com, https://www.nexerav.com, https://home.nexerav.com | `/var/www/nexerav` |
| Waitlist used by the website | the form on the website | `/opt/nexera-waitlist` |

The demo container is `nexera-demo`, bound to `127.0.0.1:5090`. Nginx on `127.0.0.1:8081` proxies the public name to it. The demo data volume is `nexera-demo_nexera-demo-data`. The website is Nginx on `127.0.0.1:8080` with that docroot. The waitlist is `nexera-waitlist.service` on `127.0.0.1:5095`, and the website proxies its form there.

The website and the waitlist are not in this repository. Figma and Buffer are outside services. Keeping these public names keeps their links valid. There is nothing to host for them here.

The rented server still has the same three paths. Those are the old copies. The live site is the home server.

## Other tools use the home server too

Start every session with `git status`, `git log --oneline -5`, and `git fetch` in the workbench. If files are modified that you did not touch, or there are commits you did not make, stop and ask the owner.

Never run `git checkout -- <file>`, `git reset --hard`, `git restore`, or `git stash drop` on a file you did not change.

## The books file

`data/rental_data.json` is the books. `normalize()` keeps every key that is already there and fills in the ones it needs, and `save_data()` writes the whole document. Reading a file never rewrites it.

Keys a save must keep: `properties`, `income`, `expenses`, `maintenance`, `invoices`, `contacts`, `recurring`, `activity`, `settings`, `auth`, and `demo_seed`.

- Income has `status` `received` or `outstanding`; an expense has `paid` or `outstanding`. A row written before 1.6.0 has no status and counts as received or paid. Outstanding money stays inside every existing total; the received and outstanding figures sit beside it.
- `recurring` holds rules, not transactions. `apply_recurring()` runs on the signed-in dashboard only. It creates the missing months up to today, stores `<rule id>:<YYYY-MM>` in `recurring_key`, and never creates a future month.
- `contacts` holds `{id, name, role, phone, email, notes}` with role `Tenant`, `Vendor`, or `Both`. A typed tenant or vendor name is saved by itself.
- `activity` is the newest 200 changes, shown newest first. It never holds a password, a reset token, or a hash.

## Commands

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest tests.test_app -v
```

On `nexerav`, `python3` has no `pip` and no `venv` module, so those two lines run in CI. To run the suite on that machine, use the image the demo already has:

```bash
docker run --rm --entrypoint python -v "$PWD":/app:ro -w /app \
  nexera-demo-demo:latest -m unittest tests.test_app -v
```

That image has no `node`, so `test_last_year_plain_categories_and_demo_seed` errors on it; an untouched checkout errors the same way. The container `nexera-demo` itself is not touched by this.

CI runs the tests and a gitleaks scan on every push and pull request. One Gunicorn worker. Do not expose port 5000 to the internet.

## Hard rules

- Never commit `.env`, `data/rental_data.json`, or real tenant books. Sample data in the repo is fictional.
- Do not print or paste `.env`. Never run `docker compose config`.
- Do not edit the live demo, the website docroot, or the waitlist as the working copy.
- Do not force-push or rewrite history.
- A plan belongs in this repository. If a session writes a plan, put it in `docs/` before the session ends. The 1.6.0 plan lived only in a chat for a day because nobody wrote it down.
- Do not push a tag without the owner's word. A `v*` tag starts `.github/workflows/release.yml` and builds the Mac and Windows downloads.
