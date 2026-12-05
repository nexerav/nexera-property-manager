# Agent log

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
