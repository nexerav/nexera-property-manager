# progress.md

Current state of the Nexera property manager, for the next person or LLM. Read this, then `AGENTS.md`. If the task is 1.6.0, then `docs/PLAN-1.6.0.md`. **Updated: 2026-12-06.** If the date here is old, check `git log` before trusting it.

## What this is

The free self-hosted app in this repository. The public demo and the marketing website run on the home server `nexerav`. GitHub is `nexerav/nexera-property-manager` and is the sync for the code. The rented server `lochaitistrust.co.za` (`156.155.253.123`) is the Cloud VM. It is being cancelled.

| | Where it runs |
|---|---|
| Workbench, start Grok here | Home server `nexerav`, `~/work/nexera-property-manager` |
| Demo | Home server, `/opt/nexera-demo`, https://demo.nexerav.com |
| Website | Home server, `/var/www/nexerav` |
| Waitlist | Home server, `/opt/nexera-waitlist` |

`lt.nexerav.com` and `dev.nexerav.com` are the private ledger. They still answer from the rented server. This repo does not deploy them.

## 1.6.0

**Version 1.6.0 is released.** `version.py` says `1.6.0`, the tag `v1.6.0` sits on `b1fa4b7`, and the GitHub
release carries the Mac and Windows downloads. The five additions are recurring rent and expenses, paid or
outstanding on each row, saved tenants and vendors, a books download in Settings, and a short local
history. The screens follow `docs/DESIGN-1.6.0.md`, which replaced the Figma gate that step 0 of the plan
asked for. `docs/RELEASE-1.6.0.md` records the tag, the release, and the demo rebuild.

**The public demo runs 1.6.0.** https://demo.nexerav.com answers `1.6.0` on `/health` and shows
`Version 1.6.0` on the sign-in page. The nightly 00:00 sample in `/opt/nexera-demo/demo/rental_data.json` is
now a `demo_seed` 3 file, so a reset no longer reverts the demo to a pre-1.6.0 sample. That seed is static:
its dates age, and regenerating it is a manual step. Running the reset by hand proved the cycle.

## State at the last update

- **The workbench is on the home server.** `~/work/nexera-property-manager` on `nexerav` is a clone of
  `origin/main`, on 1.6.0 since 2026-12-05 and at `b1fa4b7`. The remote is
  `git@github-pm:nexerav/nexera-property-manager.git`: the `github-pm` host alias uses this repository's own
  deploy key, `~/.ssh/nexera_pm_github`, added 2026-12-05 with write access. `ssh -T git@github-pm` answers
  `Hi nexerav/nexera-property-manager!` and pushes from `nexerav` work, including the `v1.6.0` tag on
  2026-12-06. That key cannot be reused on another repository, and `nexerav_github` stays bound to
  `nexerav/nexerav.com`. The older clone on the rented server is no longer needed.
- **The public names already answer from the home server.** `https://www.nexerav.com/`, `https://nexerav.com/`,
  and `https://demo.nexerav.com/login` returned 200. Cloudflare fronts them.
- **The demo checkout is still not this workbench.** `/opt/nexera-demo/app` is now a fast-forward of
  `origin/main` to `b1fa4b7`, so it holds 1.6.0. It is dirty by exactly two files: the `Dockerfile` (apt
  upgrade, pip and setuptools removed) and `requirements.txt` (`python-dotenv 1.2.2`, `gunicorn 23.0.0`,
  `pillow 13.0.0`). The owner chose to keep those pins on the demo on 2026-12-06; moving them into the
  repository is still a separate task. Do not copy them into the workbench as a side effect of another
  change.
- **The guessed Lochaitis theme is gone from the demo.** The 1.6.0 fast-forward replaced `static/css/app.css`
  and the templates, and the untracked `static/css/auth.css` was set aside. The old files survive in
  `git stash list` in `/opt/nexera-demo/app` and in `/opt/nexera-demo/backups/2026-12-06/`, with the old
  image kept as `nexera-demo-demo:pre-1.6.0` for rollback.
- **The website and the waitlist have no GitHub repo.** Their files exist only in the live directories above,
  and in the old copies at the same paths on the Cloud VM.
- **Figma and Buffer** are outside this repo. The public names did not change.
