# progress.md

Current state of the Nexera property manager, for the next person or LLM. Read this, then `AGENTS.md`. If the task is 1.6.0, then `docs/PLAN-1.6.0.md`. **Updated: 2026-12-05.** If the date here is old, check `git log` before trusting it.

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

**Version 1.6.0 is merged to `main`.** `version.py` says `1.6.0`; the latest tag is still `v1.5.1`. The five additions are recurring rent and expenses, paid or outstanding on each row, saved tenants and vendors, a books download in Settings, and a short local history. The screens follow `docs/DESIGN-1.6.0.md`, which replaced the Figma gate that step 0 of the plan asked for.

The public demo still runs the previous image. Rebuilding https://demo.nexerav.com is a separate instruction. When it is rebuilt, `DEMO_MODE=1` refreshes a file that carries the old `demo_seed` and leaves a file with rent and no marker alone. No `v1.6.0` tag is pushed until the owner asks.

## State at the last update

- **The workbench is on the home server.** `~/work/nexera-property-manager` on `nexerav` is a clone of `origin/main`, on 1.6.0 since 2026-12-05. The remote is `git@github-pm:nexerav/nexera-property-manager.git`: the `github-pm` host alias uses this repository's own deploy key, `~/.ssh/nexera_pm_github`, added 2026-12-05 with write access. `ssh -T git@github-pm` answers `Hi nexerav/nexera-property-manager!` and a push from `nexerav` works. That key cannot be reused on another repository, and `nexerav_github` stays bound to `nexerav/nexerav.com`. The older clone on the rented server is no longer needed.
- **The public names already answer from the home server.** `https://www.nexerav.com/`, `https://nexerav.com/`, and `https://demo.nexerav.com/login` returned 200. Cloudflare fronts them.
- **The running demo checkout is not this workbench.** `/opt/nexera-demo/app` is commit `9d0341c`, with uncommitted edits: the `Dockerfile` and `requirements.txt` pins, and a theme guessed from the Lochaitis Trust CSS in `static/css/app.css`, the templates, and its own `progress.md`. The pins are a separate task. The guessed theme is not the Figma design and 1.6.0 must not keep it. Do not copy either into the workbench as a side effect of another change.
- **The website and the waitlist have no GitHub repo.** Their files exist only in the live directories above, and in the old copies at the same paths on the Cloud VM.
- **Figma and Buffer** are outside this repo. The public names did not change.
