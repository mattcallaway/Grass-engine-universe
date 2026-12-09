#!/usr/bin/env bash
# Cold, complete, encrypted backup of a Policy Trackr host. Runs ON the server as root.
#
# Default is a DRY RUN: it only reports what it would stop, archive and check.
# Pass --execute to stop writers, archive, verify, encrypt and restart.
#
# Output (mode 0700): $OUT_ROOT/<UTC timestamp>/
#   data.tar.gz.gpg      DATA_DIR as data/... (layout accepted by legiscan_private/tools/rehearse_restore.py)
#   config.tar.gz.gpg    env file(s), systemd units and drop-ins, crontabs, nginx sites, .streamlit/
#   MANIFEST.json        per-file sha256/size, SQLite checks and row counts, unit states, release info. No secret values.
#   SHA256SUMS           hashes of the encrypted files and the manifest (for checking after download)
#
# Encryption (required unless --no-encrypt is given for a local fixture test):
#   --recipient KEYID    public-key encryption (no secret ever stored on the server). Repeat it to encrypt
#                        to several keys (e.g. each workstation plus an offline recovery key); any one decrypts.
#   --symmetric          gpg prompts for a passphrase on the terminal.
#
# Overridable for testing: DATA_DIR, ENV_FILES, OUT_ROOT, RELEASE_DIR_HINT, CONFIG_PATHS, UNIT_PATTERN,
#   SYSTEMCTL (command used for systemctl), PYTHON, SKIP_ROOT_CHECK=1, SKIP_OPEN_FILE_CHECK=1.
set -Eeuo pipefail
umask 077

DATA_DIR=${DATA_DIR:-/srv/policy-trackr/data}
ENV_FILES=${ENV_FILES:-/etc/policy-trackr-improved.env}
OUT_ROOT=${OUT_ROOT:-/root/policy-trackr-backups}
CONFIG_PATHS=${CONFIG_PATHS:-"/etc/systemd/system/streamlit.service /etc/systemd/system/streamlit.service.d /etc/systemd/system/policy-trackr-* /etc/systemd/system/staff-dashboard.service /etc/systemd/system/board-dashboard.service /etc/nginx/sites-available /etc/nginx/sites-enabled /etc/cron.d /var/spool/cron/crontabs"}
UNIT_PATTERN=${UNIT_PATTERN:-'^(streamlit|policy-trackr.*|staff-dashboard|board-dashboard|uftw.*)\.(service|timer)$'}
SYSTEMCTL=${SYSTEMCTL:-systemctl}
PYTHON=${PYTHON:-python3}

mode=dry-run
encrypt=""
recipients=()
for arg in "$@"; do
    case "$arg" in
        --execute) mode=execute ;;
        --symmetric) encrypt=symmetric ;;
        --recipient=*) encrypt=recipient; recipients+=(-r "${arg#--recipient=}") ;;
        --no-encrypt) encrypt=none ;;
        -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
        *) echo "Unknown argument: $arg" >&2; exit 2 ;;
    esac
done

log() { printf '[%s] %s\n' "$(date -u +%H:%M:%SZ)" "$*"; }
fail() { printf 'BACKUP FAILED: %s\n' "$*" >&2; exit 1; }

[[ "${SKIP_ROOT_CHECK:-0}" == 1 || "$EUID" == 0 ]] || fail "run as root (sudo) so every file and crontab can be read"
[[ -d "$DATA_DIR" ]] || fail "DATA_DIR not found: $DATA_DIR"
for required in users.json bills.db staff.db jobs.db; do
    [[ -f "$DATA_DIR/$required" ]] || fail "DATA_DIR is missing $required"
done
command -v "$PYTHON" >/dev/null || fail "python3 is required for SQLite checks"
if [[ "$mode" == execute ]]; then
    [[ -n "$encrypt" ]] || fail "choose --recipient=KEYID or --symmetric (or --no-encrypt for a local fixture test)"
    [[ "$encrypt" == none ]] || command -v gpg >/dev/null || fail "gpg is required for encryption"
fi

# --- 1. Discover writer units and their current state -------------------------------------------
mapfile -t units < <($SYSTEMCTL list-unit-files --no-legend --type=service --type=timer 2>/dev/null \
    | awk '{print $1}' | grep -E "$UNIT_PATTERN" || true)
declare -A was_active=()
for unit in "${units[@]}"; do
    state=$($SYSTEMCTL is-active "$unit" 2>/dev/null || true)
    was_active[$unit]=$state
done
# Stop timers before services so nothing is retriggered mid-backup.
stop_order=()
for unit in "${units[@]}"; do [[ "$unit" == *.timer ]] && stop_order+=("$unit"); done
for unit in "${units[@]}"; do [[ "$unit" == *.service ]] && stop_order+=("$unit"); done

# --- 2. Preflight report ----------------------------------------------------------------------------
log "mode: $mode"
log "DATA_DIR: $DATA_DIR ($(du -sh "$DATA_DIR" 2>/dev/null | cut -f1))"
for unit in "${stop_order[@]}"; do log "unit: $unit is ${was_active[$unit]:-unknown}"; done
specials=$(find "$DATA_DIR" ! -type f ! -type d 2>/dev/null | sed "s|^$DATA_DIR/||" || true)
if [[ -n "$specials" ]]; then
    log "WARNING: non-regular entries in DATA_DIR (not archivable by rehearse_restore.py):"
    printf '    %s\n' $specials
fi
cron_hits=$(grep -rlsE 'policy-trackr|cli\.py|legiscan' /var/spool/cron/crontabs /etc/cron.d /etc/crontab 2>/dev/null || true)
[[ -n "$cron_hits" ]] && log "cron entries mention the tracker (pause them manually during the window): $cron_hits"
for path in $ENV_FILES; do [[ -f "$path" ]] && log "env file: $path ($(stat -c '%a %U' "$path" 2>/dev/null || echo '?'))"; done

if [[ "$mode" != execute ]]; then
    log "DRY RUN complete. Nothing was stopped or written. Re-run with --execute and an encryption option."
    exit 0
fi
[[ -z "$specials" ]] || fail "resolve the non-regular entries listed above before taking a restorable backup"

# --- 3. Quiesce, with guaranteed restart -------------------------------------------------------------
stamp=$(date -u +%Y%m%dT%H%M%SZ)
out="$OUT_ROOT/$stamp"
work=$(mktemp -d)
restarted=0
restart_units() {
    (( restarted )) && return 0
    restarted=1
    # Restart services first, then timers, restoring only what was active before.
    for unit in "${stop_order[@]}"; do
        [[ "$unit" == *.service && "${was_active[$unit]}" == active ]] && { $SYSTEMCTL start "$unit" || log "WARNING: could not start $unit"; }
    done
    for unit in "${stop_order[@]}"; do
        [[ "$unit" == *.timer && "${was_active[$unit]}" == active ]] && { $SYSTEMCTL start "$unit" || log "WARNING: could not start $unit"; }
    done
    log "writer units restored to their previous state"
}
cleanup() { local rc=$?; restart_units; rm -rf "$work"; exit $rc; }
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

for unit in "${stop_order[@]}"; do
    [[ "${was_active[$unit]}" == active || "${was_active[$unit]}" == activating ]] && { log "stopping $unit"; $SYSTEMCTL stop "$unit"; }
done
sleep "${QUIESCE_SECONDS:-3}"
if [[ "${SKIP_OPEN_FILE_CHECK:-0}" != 1 ]]; then
    open=$(find /proc/[0-9]*/fd -lname "$DATA_DIR/*" 2>/dev/null | head -5 || true)
    [[ -z "$open" ]] || fail "files under DATA_DIR are still open by running processes; stop them first"
fi

# --- 4. Archive ------------------------------------------------------------------------------------
log "archiving data"
tar -C "$(dirname "$DATA_DIR")" --transform "s|^$(basename "$DATA_DIR")|data|" \
    -cpzf "$work/data.tar.gz" "$(basename "$DATA_DIR")"
log "archiving configuration"
config_list="$work/config-paths.txt"
: > "$config_list"
for path in $ENV_FILES $CONFIG_PATHS; do [[ -e "$path" ]] && printf '%s\n' "$path" >> "$config_list"; done
release_dir=""
for unit in "${stop_order[@]}"; do
    [[ "$unit" == streamlit.service ]] && release_dir=$($SYSTEMCTL show "$unit" -p WorkingDirectory --value 2>/dev/null || true)
done
release_dir=${release_dir:-${RELEASE_DIR_HINT:-}}
[[ -n "$release_dir" && -d "$release_dir/.streamlit" ]] && printf '%s\n' "$release_dir/.streamlit" >> "$config_list"
tar -cpzf "$work/config.tar.gz" --absolute-names -T "$config_list" 2>/dev/null || \
    tar -cpzf "$work/config.tar.gz" -T "$config_list"

# --- 5. Manifest and SQLite checks (while still quiesced) --------------------------------------------
log "verifying archives and SQLite stores"
release_rev=""
[[ -n "$release_dir" ]] && release_rev=$(git -c safe.directory='*' -C "$release_dir" rev-parse HEAD 2>/dev/null || true)
units_json=$(for unit in "${stop_order[@]}"; do printf '%s=%s\n' "$unit" "${was_active[$unit]}"; done)
"$PYTHON" - "$DATA_DIR" "$work" "$stamp" "$release_dir" "$release_rev" "$units_json" <<'PY'
import hashlib, json, os, platform, sqlite3, sys, tarfile
data_dir, work, stamp, release_dir, release_rev, units = sys.argv[1:7]
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()
files = {}
for root, _, names in os.walk(data_dir):
    for name in names:
        p = os.path.join(root, name)
        files[os.path.relpath(p, data_dir).replace(os.sep, "/")] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
stores = {}
counts_sql = {
    "bills.db": ["bills", "sessions", "roll_calls", "legislator_votes", "people", "people_mapping"],
    "jobs.db": ["system_jobs"], "staff.db": ["legislators", "member_service_terms"],
}
def is_store(n):
    top = "/" not in n and n.endswith((".db", ".sqlite3"))
    return top or n.endswith(".bill-workspace.sqlite3")
for name in sorted(n for n in files if is_store(n)):
    path = os.path.join(data_dir, name)
    try:
        c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        entry = {"quick_check": c.execute("PRAGMA quick_check").fetchone()[0],
                 "user_version": c.execute("PRAGMA user_version").fetchone()[0]}
        for table in counts_sql.get(name, []):
            try:
                entry.setdefault("rows", {})[table] = c.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
            except sqlite3.Error:
                entry.setdefault("rows", {})[table] = None
        if name == "jobs.db":
            entry["running_jobs"] = c.execute("SELECT count(*) FROM system_jobs WHERE status='RUNNING'").fetchone()[0]
        c.close()
    except sqlite3.Error as e:
        entry = {"error": type(e).__name__}
    stores[name] = entry
bad = [n for n, e in stores.items() if e.get("quick_check") not in ("ok", None) or "error" in e]
with tarfile.open(os.path.join(work, "data.tar.gz")) as t:
    members = {m.name[len("data/"):]: m.size for m in t.getmembers() if m.isfile()}
missing = sorted(set(files) - set(members))
with tarfile.open(os.path.join(work, "config.tar.gz")) as t:
    config = [{"path": m.name, "bytes": m.size} for m in t.getmembers() if m.isfile()]
manifest = {
    "format": "policy-trackr-cold-backup/1", "created_utc": stamp, "host": platform.node(),
    "data_dir": data_dir, "release_dir": release_dir or None, "release_revision": release_rev or None,
    "units_before": dict(line.split("=", 1) for line in units.splitlines() if "=" in line),
    "data_files": files, "sqlite": stores, "config_files": config,
    "archives": {n: {"sha256": sha(os.path.join(work, n)), "bytes": os.path.getsize(os.path.join(work, n))}
                 for n in ("data.tar.gz", "config.tar.gz")},
    "checks": {"sqlite_failures": bad, "files_missing_from_archive": missing},
}
json.dump(manifest, open(os.path.join(work, "MANIFEST.json"), "w"), indent=2, sort_keys=True)
print(f"files={len(files)} sqlite={len(stores)} sqlite_failures={len(bad)} missing={len(missing)} config_files={len(config)}")
sys.exit(1 if bad or missing else 0)
PY

# --- 6. Restart writers as soon as the copy is consistent -------------------------------------------
restart_units

# --- 7. Encrypt and publish into the output directory ------------------------------------------------
secure_mode() {  # NTFS under Git Bash cannot chmod; only a test may opt out
    chmod "$1" "${@:2}" 2>/dev/null || [[ "${ALLOW_CHMOD_FAILURE:-0}" == 1 ]] || fail "could not set mode $1"
}
mkdir -p "$out"
secure_mode 0700 "$out"
for name in data.tar.gz config.tar.gz; do
    case "$encrypt" in
        recipient) gpg --batch --yes --trust-model always "${recipients[@]}" -o "$out/$name.gpg" -e "$work/$name" ;;
        symmetric) gpg --yes --symmetric --cipher-algo AES256 -o "$out/$name.gpg" "$work/$name" ;;
        none) cp "$work/$name" "$out/$name" ;;
    esac
done
cp "$work/MANIFEST.json" "$out/MANIFEST.json"
( cd "$out" && sha256sum -- * | grep -v ' SHA256SUMS$' > SHA256SUMS )
secure_mode 0600 "$out"/*
log "backup written to $out"
log "next: copy the whole directory off-host, then run verify_backup.py against it (see README)"
