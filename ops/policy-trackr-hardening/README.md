# Policy Trackr server hardening (TODO P0 "Server security")

Fixes what the 2026-12-09 read-only scan found on the Policy Trackr host, with a report you review first and a byte-for-byte rollback. Nothing here is installed on the server until you copy it up and run it.

| File | Purpose |
|---|---|
| `harden_policy_trackr.sh` | Report mode by default (shows diffs, changes nothing). `--apply` makes changes, saving every touched file first. |
| `rollback_policy_trackr_hardening.sh` | Undoes one `--apply` run from the state directory it printed. |
| `tests/test_hardening.py` | 8 fixture tests on a fake root filesystem with stub `systemctl`, `nginx` and `sshd`. |

## Steps (select with `--only=…`)

| Step | What it does | Effect on your team |
|---|---|---|
| `apikey` | Removes `Environment="API_KEY=…"` from `streamlit.service` and its drop-ins (world-readable), keeps the key only in `/etc/policy-trackr-improved.env` at mode 0600. If the env file has no key, the inline one is moved there. If both exist and differ, the env file's key is kept (systemd applies it last) and a warning is shown. `--rotate-key` prompts, with hidden input, for a new key. Key values are never printed. | None |
| `bind` | Replaces `--server.address=0.0.0.0` with `127.0.0.1` in the unit and drop-ins, so port 8501 is reachable only through nginx. | Use `https://leg.policy-trackr.org`; `:8501` links stop working |
| `https` | Regenerates the `leg.policy-trackr.org` nginx site: 443 with the existing certificate lines, Let's Encrypt includes and `client_max_body_size`, WebSocket-safe proxy to `127.0.0.1:8501`, HSTS; port 80 only redirects. Runs `nginx -t` and restores the original if it fails. **Review the diff in report mode.** | Plain `http://` redirects to HTTPS |
| `ssh` | Writes `sshd_config.d/00-policy-trackr-hardening.conf`: no password logins, root only with a key. **Refuses** unless `--ssh-key-user=NAME` names an account with an authorized key and sudo (or `root` with a key). Runs `sshd -t` first. | None (app logins are unaffected) |
| `perms` | `chmod o-rwx` on top-level databases, `users.json` and data files in `DATA_DIR`. Directories are unchanged (nginx may read `data/calendar`). | None |
| `crashloop` | `systemctl disable --now staff-dashboard.service` (currently restarting endlessly). | None (`staff.policy-trackr.org` is already down) |

Other nginx sites (timeclock, qr, darts, `policy-trackr.org`) are listed and never modified.

## Before running

1. Take and verify a backup first (`ops/policy-trackr-backup`, TODO "Backup").
2. **For the `ssh` step you need key login with admin rights.** Today you log in as root with a password. Either add your public key to `/root/.ssh/authorized_keys` and use `--ssh-key-user=root`, or create your own account with a key and `sudo` and pass its name. Leave out `ssh` (`--only=apikey,bind,https,perms,crashloop`) until then.
3. If rotating, get the new key from your LegiScan account first.

## Run (on the server, as root)

```bash
bash harden_policy_trackr.sh --ssh-key-user=root                       # REPORT: read the diffs
bash harden_policy_trackr.sh --apply --ssh-key-user=root [--rotate-key] # apply
# keep this SSH session open; from your PC open a NEW session with your key before closing it
bash rollback_policy_trackr_hardening.sh /root/policy-trackr-hardening/<UTC timestamp>   # if anything is wrong
```

After `--apply` the script restarts Streamlit and checks that:
- the running app has an API key (only its presence, never the value);
- it listens on `127.0.0.1:8501`, not `0.0.0.0`;
- the health endpoint answers.

Any failure prints a warning telling you to run the rollback.

Then check from your PC:
- `https://leg.policy-trackr.org` loads and you can sign in;
- `http://leg.policy-trackr.org` redirects to HTTPS;
- `http://172.235.57.92:8501` no longer connects;
- a new SSH login with your key works.

## Known follow-ups (not in this kit)

- `tools/deploy_tracker_vps.sh` in `legiscan_private` writes `0.0.0.0` into each new release (AUD-0065). Fix it there before the next deploy, or the bind change will be undone.
- The OS upgrade from Ubuntu 24.10, and firewall rules (provider or `ufw`).
- Requests to the bare IP on port 80 go to whichever nginx site is the default server, which is not managed here.

## Tests

```powershell
python -m unittest discover -s ops/policy-trackr-hardening/tests -v
```

The 8 tests cover:
- report mode changes no file and shows only redacted values;
- apply-all makes every intended change;
- rollback restores the whole fake tree byte for byte and re-enables the unit;
- a second apply changes no content;
- an inline key moves into an env file that lacks one;
- `--rotate-key` reads hidden input;
- a combined `Environment=` line is refused and nothing is touched;
- a failing `nginx -t` restores the original site and skips the reload;
- the SSH gate refuses no-key and no-sudo accounts and accepts key-plus-sudo.

No key value appears in any output. Recorded result 2026-12-09, Windows 11 + Git Bash, Python 3.12: **8 passed**. NTFS can't hold Unix file modes, so mode assertions run only on Linux/macOS.
