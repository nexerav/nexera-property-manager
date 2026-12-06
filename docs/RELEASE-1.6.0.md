# Release and demo rebuild, 1.6.0

**Status: done, 2026-12-06.** `v1.6.0` is tagged and released, and https://demo.nexerav.com runs 1.6.0.
This file is the plan and the record of that session. The 1.6.0 work itself is in `docs/PLAN-1.6.0.md`
and `docs/DESIGN-1.6.0.md`.

## Why

`progress.md` said 1.6.0 was merged to `main` but carried two open items: no `v1.6.0` tag or desktop
release, and no demo rebuild. Both waited on the owner's word. On 2026-12-06 the owner answered "both,
in that order".

## Decisions taken by the owner

1. **Keep the pins on the demo.** `/opt/nexera-demo/app` keeps its uncommitted `Dockerfile` (apt upgrade,
   pip and setuptools removed) and `requirements.txt` (`python-dotenv 1.2.2`, `gunicorn 23.0.0`,
   `pillow 13.0.0`). The demo image is therefore hardened but is not byte-identical to the released
   `Dockerfile`. Moving the pins into the repository is still a separate task, as `progress.md` says.
2. **Replace the nightly seed.** The demo's 00:00 cron restores `/opt/nexera-demo/demo/rental_data.json`.
   That file had no `demo_seed` marker, and `ensure_demo_story()` leaves a file with rent and no marker
   alone. Left as it was, every midnight would have reverted the demo to a pre-1.6.0 sample.
3. The guessed Lochaitis Trust theme was **not** kept. The 1.6.0 slate-and-teal screens replace it.

## Part A — tag and release (workbench, `~/work/nexera-property-manager`)

Pre-flight: tree clean, `HEAD` = `origin/main` = remote `main` = `b1fa4b7`, `version.py` says `1.6.0`,
`scripts/release_notes.py` picks the `## 1.6.0` section, and the Tests workflow (run 67) was already green
on `b1fa4b7` including the gitleaks job.

```bash
git tag -a v1.6.0 -m "Nexera Property Manager 1.6.0" b1fa4b7
git push origin v1.6.0
```

- Annotated tag `9215ab5`, same style as `v1.5.0` and `v1.5.1`; it points at `b1fa4b7`.
- Only the tag was pushed. No commit, no history rewrite.
- `release.yml` run 47630242233: `Build mac` success, `Build windows` success, `publish` success.

## Part B — demo rebuild (`/opt/nexera-demo`, never the workbench)

Safety first, before anything changed:

- Previous image kept for rollback: `docker tag nexera-demo-demo:latest nexera-demo-demo:pre-1.6.0`
  (image `e35b1bfaa088`).
- The volume was backed up, and the demo checkout's dirty files were saved two ways, as a patch and a
  stash. Copies live in `/opt/nexera-demo/backups/2026-12-06/` (`volume-data.tgz`, `app-dirty.patch`,
  `static-css-auth.css.guessed-theme`, `build.log`, `demo-seed-3.json`). `git stash list` in
  `/opt/nexera-demo/app` still shows `pre-1.6.0 rebuild 2026-12-06`.
- `static/css/auth.css` was untracked there and 1.6.0 tracks the same path, so it was copied to the
  backup folder and removed before the merge.

Then:

1. `git fetch git@github-pm:nexerav/nexera-property-manager.git main` and
   `git merge --ff-only FETCH_HEAD` in `/opt/nexera-demo/app`. `9d0341c` was verified to be an ancestor of
   `b1fa4b7`, so this was a clean fast-forward to 1.6.0. The guessed theme and its templates left the live
   checkout with that merge.
2. Restored only `Dockerfile` and `requirements.txt` from the stash (`git show 'stash@{0}:<path>'`). The
   stashed `progress.md` and theme files were deliberately not restored.
3. `docker compose -f docker-compose.demo.yml up -d --build`. The apt and pip layers were cached, so only
   the code layer rebuilt. New image `f47fa2fadb6d`.
4. First start refreshed the volume from `demo_seed` 2 to 3, keeping `settings` and `auth`, so the demo
   login in the compose file still works.
5. Exported the generated `/data/rental_data.json`, removed its `auth` block (the seed never carried one,
   and the compose `APP_PASSWORD` governs the demo password), and installed it as
   `/opt/nexera-demo/demo/rental_data.json`. The old seed is kept as `rental_data.json.bak-2026-12-06`.
6. Ran `/opt/nexera-demo/reset-demo.sh` by hand, the exact body of the 00:00 cron, to prove the cycle.

## Verification

| Check | Result |
|---|---|
| `http://127.0.0.1:5090/health` | `{"status":"ok","version":"1.6.0"}` |
| `https://demo.nexerav.com/health` | `{"status":"ok","version":"1.6.0"}` |
| Sign-in page | reads `Version 1.6.0`; no `1.5.1`, no `oss-1.1` |
| Books after the reset | `demo_seed` 3; keys include `contacts`, `recurring`, `activity`; 45 income rows (44 received, 1 outstanding), 49 expenses, 1 recurring rule, 2 contacts, 0 activity lines |
| Overview | `Received R 253,820.00 · Outstanding R 8,500.00`; expenses `Paid R 76,790.00 · Outstanding R 0.00` |
| Money | section `Recurring rent and expenses` with one rule (Unit A, R 8,500.00, day 1); Status column with exactly 1 Outstanding |
| Settings | `Tenants and vendors` with 2 contacts; `Download books` returns `nexera-books-2026-12-06.json` (HTTP 200); history section present |
| Theme | app bar white, active tab and buttons `#0f766e`, background `#f1f5f9`; a computed-style scan found zero uses of the old `#13254f` or `#ff8a00` |
| Release | latest is `v1.6.0`, not a draft or prerelease; assets `Nexera-Property-Manager-mac.zip` (20,632,574 bytes) and `Nexera-Property-Manager-windows.zip` (20,128,646 bytes); body is the install text plus the `## 1.6.0` section, with no `## 1.5.1` |
| CI | Tests on the tag: success (tests plus gitleaks) |

Screenshots from headless Chrome against the public demo are in
`/home/costa/work/ux-evidence/nexera-pm-1.6.0/1.6.0/`, outside this repository on purpose. No JavaScript
console errors on any screen.

## Rollback

- Demo code: `docker tag nexera-demo-demo:pre-1.6.0 nexera-demo-demo:latest` then
  `docker compose -f docker-compose.demo.yml up -d`. The dirty files come back with
  `git -C /opt/nexera-demo/app stash apply`, and the old books with
  `docker run --rm -v nexera-demo_nexera-demo-data:/data -v /opt/nexera-demo/backups/2026-12-06:/b alpine sh -c 'tar xzf /b/volume-data.tgz -C /data'`.
- Release: the tag stays. Deleting or re-pushing a tag rewrites published history, so that needs the
  owner's word; a broken build is fixed forward with a patch release.

## Follow-ups noticed during verification

1 to 3 were fixed in `docs/RELEASE-1.6.1.md` on the same day; 4 is still open.

1. On the demo sign-in page the "Public demo" banner is a flex sibling of the card rather than a block
   above it, so the card sits right of centre at 1440px. Cosmetic, but it is the first screen a visitor
   sees.
2. A freshly reset demo shows `Nothing recorded yet.` in the Settings history, because the sample writes
   no activity lines. That is by design in `CHANGELOG.md` and the empty state is honest, but it means the
   history feature is invisible to a demo visitor until they change something.
3. The recurring-rule form on the Money tab shows a Category dropdown and a pre-filled End date.
4. `/opt/nexera-demo/app` remains dirty by exactly two files, the pins. A future session that touches it
   should re-read decision 1 above.
