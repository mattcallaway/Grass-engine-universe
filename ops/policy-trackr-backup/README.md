# Policy Trackr cold backup (TODO P0 "Backup", checklist 08 §C–§E)

Takes a complete, consistent, encrypted copy of the tracker host, so the API key, accounts and every database survive the hardening work. Nothing here is installed on the server. You copy the script up when you're ready to run it.

| File | Runs where | Purpose |
|---|---|---|
| `backup_policy_trackr.sh` | Server, as root | Dry-run report by default. With `--execute`: stops writer units, archives `DATA_DIR` and configuration, checks every SQLite store, restarts the units, then encrypts. |
| `verify_backup.py` | Your PC (or any host) | Checks the downloaded copy: hashes, manifest, safe extraction, SQLite `quick_check`, row counts, env file present. With `--rehearse` it also runs Policy Trackr's own `tools/rehearse_restore.py`. |
| `tests/test_backup_pipeline.py` | Your PC | End-to-end test on a synthetic host with a stub `systemctl`. Uses no real data and no network. |

## What gets captured

- **`data.tar.gz.gpg`**: all of `DATA_DIR` (default `/srv/policy-trackr/data`) as `data/…`, the layout `rehearse_restore.py` expects. Includes `bills.db`, `jobs.db`, `staff.db`, `legiscan_quota.db`, `users.json` (with any personal API keys), workspaces, uploads, keyword files and the existing `backups/` folder.
- **`config.tar.gz.gpg`**: env file(s) (default `/etc/policy-trackr-improved.env`, which holds the API key), `streamlit.service` and its drop-ins, `policy-trackr-*` units, `staff-dashboard`/`board-dashboard` units, nginx sites, `/etc/cron.d`, user crontabs, and the live release's `.streamlit/`.
- **`MANIFEST.json`**: per-file sha256 and size; SQLite `quick_check`, `user_version` and key row counts; unit states before the backup; release path and revision. **It contains no secret values.**
- **`SHA256SUMS`**: hashes of the three files above, used to check the download.

## Before you run it

1. **Pick the encryption.** Public-key is preferred because no passphrase or private key ever touches the server.
   - **Multiple machines:** repeat `--recipient` once per key, e.g. `--recipient="Backups - desktop" --recipient="Backups - laptop" --recipient="Backups - recovery"`. Any one of those private keys can decrypt every backup, so losing one machine doesn't lock you out. Keep the "recovery" key offline (USB drive or password manager attachment).
   - Create a key on each machine with Git for Windows' `gpg` or Gpg4win: `gpg --quick-gen-key "Backups - desktop" default default never`, then `gpg --armor --export "Backups - desktop" > desktop-pub.asc`. Import each public key on the server as root with `gpg --import desktop-pub.asc`.
   - Or use `--symmetric`, and gpg asks for a passphrase on the server terminal. Store the passphrase in your password manager. It decrypts anywhere.
2. Save the API key separately in your password manager (done already).
3. Choose a short window. The app is down for the time it takes to copy about 52 MB (seconds).

## Run (on the server, as root)

```bash
scp ops/policy-trackr-backup/backup_policy_trackr.sh root@<host>:/root/   # from your PC, when you're ready
bash /root/backup_policy_trackr.sh                                        # DRY RUN: report only
bash /root/backup_policy_trackr.sh --execute --recipient="Policy Trackr backups"   # or --symmetric
```

The dry run lists the units it would stop and their current state, non-regular files in `DATA_DIR`, cron lines that mention the tracker (pause those by hand), and env file permissions.

Behavior to expect:
- Timers stop before services. Afterwards only units that were **active** are started again. A unit stuck in a restart loop (`staff-dashboard.service`) is stopped and **left stopped**. Start it again by hand if you want it back.
- If any check fails, the units are still restarted and no backup directory is published.
- The stuck `bootstrap_corpus` RUNNING row in `jobs.db` is backed up as it is. Fix it only after the backup is verified.

## Copy off the server and verify (on your PC)

```powershell
scp -r root@<host>:/root/policy-trackr-backups/<UTC timestamp> D:\secure-backups\
python ops\policy-trackr-backup\verify_backup.py D:\secure-backups\<UTC timestamp> `
       --rehearse <path to legiscan_private> --python <venv python with its requirements.lock>
```

`PASS` means:
- the copy is complete and undamaged;
- every file matches what was on the server;
- every SQLite store opens cleanly;
- the env file is present;
- the current Policy Trackr release can restore the data and adopt its schema without changing any existing record or private file.

Decrypted files exist only inside a temporary folder that is deleted afterwards. Keep the encrypted directory off-host (an external drive or encrypted cloud storage). Don't put it in OneDrive unencrypted or in any Git repository. Record the timestamp, the `SHA256SUMS` line for `MANIFEST.json`, and the result in checklist 08 §N.

## Test locally

```powershell
$env:LEGISCAN_REPO = "<path to legiscan_private>"   # optional: real schemas and the restore rehearsal
<venv python> -m unittest discover -s ops/policy-trackr-backup/tests -v
```

Covered (7 tests):
- a dry run changes nothing;
- `--execute` refuses to run without an encryption choice;
- a full run verifies, passes the rehearsal, restarts exactly the previously active units in the right order, and leaves other units alone;
- the fake secret never appears in output or the manifest;
- a tampered download is rejected;
- a failed SQLite check still restarts units and publishes nothing;
- a missing `users.json` aborts before anything is stopped;
- public-key encryption to **two** recipient keys round-trips through `verify_backup.py`, and the archive carries both key packets.

Recorded result 2026-12-09, Windows 11 + Git Bash, Python 3.12, `legiscan_private@fcd557a`: **7 passed**.

## Limits

- `ENV_FILES` and `CONFIG_PATHS` are space-separated, so paths with spaces aren't supported (server paths have none).
- Root crontabs are archived when present, but the script can't pause cron. Pause any tracker cron line it reports.
- Nothing is pruned. Remove old backups from `/root/policy-trackr-backups` yourself once copies are verified off-host.
