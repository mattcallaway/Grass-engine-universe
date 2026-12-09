#!/usr/bin/env bash
# Undo one harden_policy_trackr.sh --apply run, using the state directory it printed.
#   bash rollback_policy_trackr_hardening.sh /root/policy-trackr-hardening/<UTC timestamp>
# Restores every saved file byte for byte, removes files the run created, restores file modes,
# re-enables units it disabled, then reloads systemd, restarts Streamlit and reloads nginx/ssh if they were touched.
# Same testing overrides as the hardening script (ROOT_PREFIX is not needed: paths in the record are absolute).
set -Eeuo pipefail
state=${1:?usage: rollback_policy_trackr_hardening.sh <state directory>}
SYSTEMCTL=${SYSTEMCTL:-systemctl}
NGINX_TEST=${NGINX_TEST:-nginx -t}
NGINX_RELOAD=${NGINX_RELOAD:-systemctl reload nginx}
SSHD_TEST=${SSHD_TEST:-sshd -t}
SSH_RELOAD=${SSH_RELOAD:-systemctl reload ssh}
[[ "${SKIP_ROOT_CHECK:-0}" == 1 || "$EUID" == 0 ]] || { echo "run as root" >&2; exit 1; }
log="$state/changes.log"
[[ -f "$log" ]] || { echo "no changes.log in $state" >&2; exit 1; }

touched_units=0; touched_nginx=0; touched_ssh=0
# Undo in reverse order of the record.
tac "$log" 2>/dev/null > "$state/.reverse" || awk '{a[NR]=$0} END{for(i=NR;i>0;i--)print a[i]}' "$log" > "$state/.reverse"
while IFS= read -r line; do
    kind=${line%% *}; rest=${line#* }
    case "$kind" in
        saved)
            cp -p "$state/files$rest" "$rest"; echo "restored $rest" ;;
        created)
            rm -f "$rest"; echo "removed $rest" ;;
        mode)
            m=${rest%% *}; f=${rest#* }; chmod "$m" "$f"; echo "mode $m $f" ;;
        unit)
            u=${rest%% *}; was=${rest#* }
            if [[ "$was" == enabled ]]; then $SYSTEMCTL enable --now "$u" || echo "WARNING: could not re-enable $u"; echo "re-enabled $u"; fi ;;
        reload|restart) : ;;
    esac
    case "$rest" in
        */systemd/system/*) touched_units=1 ;;
        */nginx/*) touched_nginx=1 ;;
        */ssh/*) touched_ssh=1 ;;
        */policy-trackr-improved.env) touched_units=1 ;;
    esac
done < "$state/.reverse"
rm -f "$state/.reverse"

if (( touched_units )); then $SYSTEMCTL daemon-reload; $SYSTEMCTL restart streamlit.service; echo "streamlit restarted"; fi
if (( touched_nginx )); then $NGINX_TEST >/dev/null 2>&1 && $NGINX_RELOAD && echo "nginx reloaded" || echo "WARNING: nginx -t failed after restore; check manually"; fi
if (( touched_ssh )); then $SSHD_TEST >/dev/null 2>&1 && $SSH_RELOAD && echo "ssh reloaded" || echo "WARNING: sshd -t failed after restore; check manually"; fi
mv "$log" "$state/changes.log.rolled-back"
echo "rollback complete"
