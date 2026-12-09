#!/usr/bin/env bash
# Policy Trackr server hardening (TODO P0 "Server security"). Runs ON the server as root.
#
# Default is REPORT mode: shows what each step would change (with diffs) and changes nothing.
#   --apply                 make the changes. Every touched file is saved first; a rollback record is written.
#   --only=a,b              limit to steps: apikey,bind,https,ssh,perms,crashloop  (default: all)
#   --rotate-key            with apikey: prompt (hidden) for a NEW LegiScan key and store it in the env file
#   --ssh-key-user=NAME     required for the ssh step: an account that already logs in with a key and has sudo
#                           (or "root" if root has an authorized key). Prevents locking yourself out.
#
# Scope: Policy Trackr only (streamlit.service, its drop-ins, the leg.policy-trackr.org nginx site, sshd, the
# tracker DATA_DIR, staff-dashboard.service). Other sites on the host are reported, never modified.
#
# Testing overrides: ROOT_PREFIX (prefix for every absolute path), SYSTEMCTL, NGINX_TEST, NGINX_RELOAD,
#   SSHD_TEST, SSH_RELOAD, ID_GROUPS (command printing a user's groups), SKIP_ROOT_CHECK=1, SKIP_LIVE_CHECKS=1,
#   STATE_ROOT, CHOWN (command used for ownership changes).
set -Eeuo pipefail
umask 077

P=${ROOT_PREFIX:-}
UNIT=$P/etc/systemd/system/streamlit.service
DROPINS=$P/etc/systemd/system/streamlit.service.d
ENV_FILE=$P/etc/policy-trackr-improved.env
SITE=$P/etc/nginx/sites-available/leg.policy-trackr.org
SITE_NAME=leg.policy-trackr.org
SSHD_DROPIN=$P/etc/ssh/sshd_config.d/00-policy-trackr-hardening.conf
DATA_DIR=$P/srv/policy-trackr/data
CRASH_UNIT=staff-dashboard.service
STATE_ROOT=${STATE_ROOT:-$P/root/policy-trackr-hardening}
SYSTEMCTL=${SYSTEMCTL:-systemctl}
NGINX_TEST=${NGINX_TEST:-nginx -t}
NGINX_RELOAD=${NGINX_RELOAD:-systemctl reload nginx}
SSHD_TEST=${SSHD_TEST:-sshd -t}
SSH_RELOAD=${SSH_RELOAD:-systemctl reload ssh}
ID_GROUPS=${ID_GROUPS:-id -nG}
CHOWN=${CHOWN:-chown}

mode=report; only="apikey,bind,https,ssh,perms,crashloop"; rotate=0; ssh_user=""
for arg in "$@"; do
    case "$arg" in
        --apply) mode=apply ;;
        --only=*) only=${arg#--only=} ;;
        --rotate-key) rotate=1 ;;
        --ssh-key-user=*) ssh_user=${arg#--ssh-key-user=} ;;
        -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
        *) echo "Unknown argument: $arg" >&2; exit 2 ;;
    esac
done
want() { [[ ",$only," == *",$1,"* ]]; }
log() { printf '%s\n' "$*"; }
warn() { printf 'WARNING: %s\n' "$*"; }
fail() { printf 'HARDENING STOPPED: %s\n' "$*" >&2; exit 1; }
[[ "${SKIP_ROOT_CHECK:-0}" == 1 || "$EUID" == 0 ]] || fail "run as root"

stamp=$(date -u +%Y%m%dT%H%M%SZ)
state="$STATE_ROOT/$stamp"
changed=0
if [[ "$mode" == apply ]]; then
    mkdir -p "$state/files"
    chmod 0700 "$STATE_ROOT" "$state" 2>/dev/null || true
    : > "$state/changes.log"
fi

# Record a file before it is modified (once per run). Lines: "saved <path>" or "created <path>".
save() {
    local path=$1
    [[ "$mode" == apply ]] || return 0
    grep -qxF "saved $path" "$state/changes.log" 2>/dev/null && return 0
    grep -qxF "created $path" "$state/changes.log" 2>/dev/null && return 0
    if [[ -e "$path" ]]; then
        mkdir -p "$state/files$(dirname "$path")"
        cp -p "$path" "$state/files$path"
        echo "saved $path" >> "$state/changes.log"
    else
        echo "created $path" >> "$state/changes.log"
    fi
}
note() { [[ "$mode" == apply ]] && echo "$1" >> "$state/changes.log"; return 0; }
show_diff() {
    diff -u --label "current: $1" --label "proposed: $1" "$1" "$2" 2>/dev/null \
        | sed -E 's/((API_)?KEY|TOKEN|SECRET|PASSWORD)=[^" ]*/\1=<redacted>/Ig; s/^/    /' || true
}
# Replace $1 with candidate $2 if different. Returns 0 when a change was (or would be) made.
replace_file() {
    local target=$1 candidate=$2 file_mode=${3:-}
    if [[ -f "$target" ]] && cmp -s "$target" "$candidate"; then return 1; fi
    show_diff "$target" "$candidate"
    if [[ "$mode" == apply ]]; then
        save "$target"
        mkdir -p "$(dirname "$target")"
        cat "$candidate" > "$target"
        [[ -n "$file_mode" ]] && chmod "$file_mode" "$target" 2>/dev/null || true
    fi
    changed=1
    return 0
}
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
need_restart=0

log "== Policy Trackr hardening: $mode mode (steps: $only)"

# ---------------------------------------------------------------------------------------------------
# 1. API key: keep it only in the 0600 env file; strip Environment=API_KEY from world-readable units.
# ---------------------------------------------------------------------------------------------------
if want apikey; then
    log "-- [apikey] server LegiScan key location"
    [[ -f "$UNIT" ]] || fail "missing $UNIT"
    mapfile -t unit_files < <(printf '%s\n' "$UNIT"; ls "$DROPINS"/*.conf 2>/dev/null || true)
    inline_value=""
    for f in "${unit_files[@]}"; do
        [[ -f "$f" ]] || continue
        if grep -qE '^[[:space:]]*Environment=.*API_KEY=' "$f"; then
            log "   $f (mode $(stat -c %a "$f")) contains an inline API_KEY"
            v=$(grep -E '^[[:space:]]*Environment=.*API_KEY=' "$f" | tail -1 | sed -E 's/.*API_KEY=([^" ]*).*/\1/')
            [[ -n "$v" ]] && inline_value=$v
            grep -vE '^[[:space:]]*Environment=("?)API_KEY=[^ ]*$' "$f" > "$tmp/unit.new" || true
            if grep -qE '^[[:space:]]*Environment=.*API_KEY=' "$tmp/unit.new"; then
                fail "$f sets API_KEY together with other variables on one line; edit it by hand"
            fi
            replace_file "$f" "$tmp/unit.new" >/dev/null && need_restart=1
        fi
    done
    env_value=""
    [[ -f "$ENV_FILE" ]] && env_value=$(grep -E '^API_KEY=' "$ENV_FILE" | tail -1 | cut -d= -f2- | tr -d '"' || true)
    if (( rotate )); then
        if [[ "$mode" == apply ]]; then
            printf 'Paste the NEW LegiScan API key (input hidden): ' >&2
            IFS= read -rs new_key || true; echo >&2
            new_key=${new_key%$'\r'}
            [[ ${#new_key} -ge 16 && "$new_key" != *[[:space:]]* ]] || fail "that does not look like an API key"
            env_value=$new_key
            log "   env file will hold the new key (prefix ${new_key:0:4}…)"
        else
            log "   --rotate-key: would prompt for a new key and store it in $ENV_FILE"
        fi
    elif [[ -z "$env_value" && -n "$inline_value" ]]; then
        env_value=$inline_value
        log "   env file has no API_KEY: the inline key will be moved into it"
    elif [[ -n "$env_value" && -n "$inline_value" && "$env_value" != "$inline_value" ]]; then
        warn "the env file and the unit file hold DIFFERENT keys; the env file's key (the one systemd applies last) is kept"
    fi
    [[ -n "$env_value" ]] || fail "no API key found in $ENV_FILE or the unit files; nothing to preserve"
    { [[ -f "$ENV_FILE" ]] && grep -vE '^API_KEY=' "$ENV_FILE" || true; printf 'API_KEY=%s\n' "$env_value"; } > "$tmp/env.new"
    if [[ -f "$ENV_FILE" ]] && cmp -s "$ENV_FILE" "$tmp/env.new"; then :; else
        log "   update $ENV_FILE (value not shown)"
        if [[ "$mode" == apply ]]; then save "$ENV_FILE"; cat "$tmp/env.new" > "$ENV_FILE"; fi
        changed=1; need_restart=1
    fi
    perm=$( [[ -f "$ENV_FILE" ]] && stat -c %a "$ENV_FILE" || echo none)
    if [[ "$perm" != 600 ]]; then
        log "   chmod 0600 $ENV_FILE (now $perm)"
        if [[ "$mode" == apply ]]; then save "$ENV_FILE"; chmod 0600 "$ENV_FILE"; $CHOWN root:root "$ENV_FILE" 2>/dev/null || true; fi
        changed=1
    fi
    grep -qE "EnvironmentFile=-?$ENV_FILE|EnvironmentFile=-?${ENV_FILE#$P}" "$UNIT" "$DROPINS"/*.conf 2>/dev/null \
        || warn "no unit references $ENV_FILE via EnvironmentFile=; add it before applying"
fi

# ---------------------------------------------------------------------------------------------------
# 2. Bind Streamlit to loopback; nginx already proxies to localhost:8501.
# ---------------------------------------------------------------------------------------------------
if want bind; then
    log "-- [bind] Streamlit listen address"
    for f in "$UNIT" "$DROPINS"/*.conf; do
        [[ -f "$f" ]] || continue
        if grep -q -- '--server.address=0.0.0.0' "$f"; then
            sed 's/--server\.address=0\.0\.0\.0/--server.address=127.0.0.1/g' "$f" > "$tmp/bind.new"
            replace_file "$f" "$tmp/bind.new" && need_restart=1
        fi
    done
    grep -q 'localhost:8501\|127.0.0.1:8501' "$SITE" 2>/dev/null || warn "$SITE does not proxy to port 8501 on loopback"
    log "   note: tools/deploy_tracker_vps.sh in legiscan_private writes 0.0.0.0 into new releases (AUD-0065); fix it there too"
fi

# ---------------------------------------------------------------------------------------------------
# 3. nginx: HTTPS only for the tracker site (80 -> 301), HSTS, WebSocket-safe proxy to loopback.
#    The site file is regenerated from the existing certificate lines; review the diff in report mode.
# ---------------------------------------------------------------------------------------------------
if want https; then
    log "-- [https] $SITE_NAME nginx site"
    [[ -f "$SITE" ]] || fail "missing $SITE"
    cert=$(grep -m1 -E '^[[:space:]]*ssl_certificate[[:space:]]' "$SITE" | sed -E 's/^[[:space:]]+//')
    key=$(grep -m1 -E '^[[:space:]]*ssl_certificate_key[[:space:]]' "$SITE" | sed -E 's/^[[:space:]]+//')
    [[ -n "$cert" && -n "$key" ]] || fail "could not find ssl_certificate lines in $SITE; not regenerating"
    extras=$(grep -E '^[[:space:]]*(include[[:space:]]+[^;]*letsencrypt[^;]*;|ssl_dhparam[[:space:]]|client_max_body_size[[:space:]])' "$SITE" \
             | sed -E 's/^[[:space:]]+//' | sort -u || true)
    {
        echo "# Managed by Grass Engine ops/policy-trackr-hardening (original saved in the hardening state directory)."
        echo "server {"
        echo "    listen 443 ssl;"
        echo "    listen [::]:443 ssl ipv6only=on;"
        echo "    server_name $SITE_NAME;"
        echo "    $cert"
        echo "    $key"
        while IFS= read -r line; do [[ -n "$line" ]] && echo "    $line"; done <<< "$extras"
        echo "    add_header Strict-Transport-Security \"max-age=31536000\" always;"
        echo "    location / {"
        echo "        proxy_pass         http://127.0.0.1:8501/;"
        echo "        proxy_http_version 1.1;"
        echo "        proxy_set_header   Upgrade \$http_upgrade;"
        echo "        proxy_set_header   Connection \"upgrade\";"
        echo "        proxy_set_header   Host \$host;"
        echo "        proxy_set_header   X-Real-IP \$remote_addr;"
        echo "        proxy_set_header   X-Forwarded-For \$proxy_add_x_forwarded_for;"
        echo "        proxy_set_header   X-Forwarded-Proto \$scheme;"
        echo "        proxy_read_timeout 86400;"
        echo "    }"
        echo "}"
        echo "server {"
        echo "    listen 80;"
        echo "    listen [::]:80;"
        echo "    server_name $SITE_NAME;"
        echo "    return 301 https://\$host\$request_uri;"
        echo "}"
    } > "$tmp/site.new"
    if replace_file "$SITE" "$tmp/site.new"; then
        if [[ "$mode" == apply ]]; then
            if ! $NGINX_TEST >/dev/null 2>&1; then
                cp -p "$state/files$SITE" "$SITE"
                sed -i "\|^saved $SITE\$|d" "$state/changes.log"
                fail "nginx -t rejected the new site; original restored, nginx not reloaded"
            fi
            note "reload nginx"
            $NGINX_RELOAD
        fi
    else
        log "   already in the hardened form"
    fi
    for other in "$P"/etc/nginx/sites-enabled/*; do
        [[ "$(basename "$other")" == "$SITE_NAME" ]] && continue
        [[ -e "$other" ]] && log "   left untouched: $(basename "$other")"
    done
fi

# ---------------------------------------------------------------------------------------------------
# 4. SSH: keys only, no root password login. Refuses unless a key-based admin path exists.
# ---------------------------------------------------------------------------------------------------
if want ssh; then
    log "-- [ssh] sshd authentication"
    current=$(grep -hEi '^[[:space:]]*(PasswordAuthentication|PermitRootLogin|KbdInteractiveAuthentication)' \
              "$P"/etc/ssh/sshd_config "$P"/etc/ssh/sshd_config.d/*.conf 2>/dev/null | sed -E 's/^[[:space:]]+//' | sort -u || true)
    [[ -n "$current" ]] && printf '   current: %s\n' $(printf '%s' "$current" | tr ' ' '=')
    printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin prohibit-password\n' > "$tmp/sshd.new"
    if [[ -f "$SSHD_DROPIN" ]] && cmp -s "$SSHD_DROPIN" "$tmp/sshd.new"; then
        log "   already hardened"
    else
        safe=0
        if [[ -n "$ssh_user" ]]; then
            if [[ "$ssh_user" == root ]]; then home=$P/root; else home=$(getent passwd "$ssh_user" 2>/dev/null | cut -d: -f6 || true); home=${P}${home:-/home/$ssh_user}; fi
            keys=$(grep -cE '^(ssh-|ecdsa-|sk-)' "$home/.ssh/authorized_keys" 2>/dev/null || true)
            groups=$( [[ "$ssh_user" == root ]] && echo root || $ID_GROUPS "$ssh_user" 2>/dev/null || true)
            if [[ "${keys:-0}" -ge 1 && ( "$ssh_user" == root || " $groups " == *" sudo "* || " $groups " == *" admin "* ) ]]; then
                safe=1; log "   key-based admin path: $ssh_user ($keys key(s), groups: $groups)"
            else
                log "   $ssh_user is not a safe path (keys: ${keys:-0}, groups: ${groups:-none})"
            fi
        fi
        if (( ! safe )); then
            log "   would write $SSHD_DROPIN, but SKIPPED: pass --ssh-key-user=NAME for an account with an authorized key and sudo"
            [[ "$mode" == apply ]] && warn "ssh step not applied (no verified key-based admin login)"
        else
            if replace_file "$SSHD_DROPIN" "$tmp/sshd.new" 0644 && [[ "$mode" == apply ]]; then
                if ! $SSHD_TEST >/dev/null 2>&1; then
                    rm -f "$SSHD_DROPIN"; sed -i "\|^created $SSHD_DROPIN\$|d" "$state/changes.log"
                    fail "sshd -t rejected the configuration; drop-in removed, ssh not reloaded"
                fi
                note "reload ssh"
                $SSH_RELOAD
                log "   KEEP THIS SESSION OPEN and confirm a new key login works before disconnecting"
            fi
        fi
    fi
fi

# ---------------------------------------------------------------------------------------------------
# 5. Data file permissions: no world access to databases, account store and keyword data.
# ---------------------------------------------------------------------------------------------------
if want perms; then
    log "-- [perms] $DATA_DIR files"
    if [[ -d "$DATA_DIR" ]]; then
        while IFS= read -r f; do
            m=$(stat -c %a "$f")
            [[ "${m: -1}" == 0 ]] && continue
            log "   chmod o-rwx $(basename "$f") (now $m)"
            if [[ "$mode" == apply ]]; then echo "mode $m $f" >> "$state/changes.log"; chmod o-rwx "$f"; fi
            changed=1
        done < <(find "$DATA_DIR" -maxdepth 1 -type f \( -name '*.db' -o -name '*.db-wal' -o -name '*.db-shm' \
                 -o -name '*.sqlite3' -o -name 'users.json' -o -name '*.csv' -o -name 'legiscan_cache.json' -o -name '*.json' \) | sort)
        log "   directories are not changed (nginx may read $DATA_DIR/calendar via www-data)"
    else
        warn "$DATA_DIR not found"
    fi
fi

# ---------------------------------------------------------------------------------------------------
# 6. Stop the staff-dashboard restart loop.
# ---------------------------------------------------------------------------------------------------
if want crashloop; then
    log "-- [crashloop] $CRASH_UNIT"
    st=$($SYSTEMCTL is-active "$CRASH_UNIT" 2>/dev/null || true)
    en=$($SYSTEMCTL is-enabled "$CRASH_UNIT" 2>/dev/null || true)
    if [[ "$st" == inactive && "$en" != enabled ]]; then
        log "   already stopped and not enabled"
    else
        log "   state: $st, enabled: $en → disable --now"
        if [[ "$mode" == apply ]]; then
            echo "unit $CRASH_UNIT $en" >> "$state/changes.log"
            $SYSTEMCTL disable --now "$CRASH_UNIT"
        fi
        changed=1
    fi
fi

# ---------------------------------------------------------------------------------------------------
if [[ "$mode" == apply && $need_restart == 1 ]]; then
    note "restart streamlit.service"
    $SYSTEMCTL daemon-reload
    $SYSTEMCTL restart streamlit.service
    if [[ "${SKIP_LIVE_CHECKS:-0}" != 1 ]]; then
        sleep 3
        pid=$($SYSTEMCTL show -p MainPID --value streamlit.service)
        tr '\0' '\n' < "/proc/$pid/environ" | grep -qE '^API_KEY=.{8,}' || warn "running app has no API_KEY; run the rollback"
        ss -ltn | grep -q '127.0.0.1:8501' || warn "Streamlit is not listening on 127.0.0.1:8501"
        ss -ltn | grep -q '0.0.0.0:8501' && warn "Streamlit still listens on 0.0.0.0:8501"
        curl -fsS --max-time 5 http://127.0.0.1:8501/_stcore/health >/dev/null || warn "health check failed; run the rollback"
    fi
fi
if [[ "$mode" == apply ]]; then
    if (( changed )); then log "== applied. Rollback: bash rollback_policy_trackr_hardening.sh $state"
    else rm -rf "$state"; log "== nothing to change"; fi
else
    (( changed )) && log "== REPORT only. Re-run with --apply to make these changes." || log "== nothing to change"
fi
