"""Fixture tests for the Policy Trackr hardening kit. No real server, keys or network.

A fake root tree mirrors what the 2026-12-09 read-only scan observed (inline API_KEY in streamlit.service,
0.0.0.0 bind in the unit and drop-ins, certbot-style nginx site that also proxies on port 80, password SSH,
crash-looping staff-dashboard). systemctl / nginx / sshd are stubs that log calls.

Run:  python -m unittest discover -s ops/policy-trackr-hardening/tests -v
"""
import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parent
HARDEN = TOOL / "harden_policy_trackr.sh"
ROLLBACK = TOOL / "rollback_policy_trackr_hardening.sh"
UNIT_KEY = "UNITKEY-fixture-0000000000000000"
ENV_KEY = "ENVKEY-fixture-11111111111111111"
NEW_KEY = "NEWKEY-fixture-22222222222222222"
POSIX_MODES = os.name != "nt"  # NTFS under Git Bash cannot hold Unix modes


def bash_exe():
    if os.environ.get("BASH_EXE"):
        return os.environ["BASH_EXE"]
    if os.name == "nt":
        for c in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe"):
            if os.path.isfile(c):
                return c
        return None
    return shutil.which("bash")


def to_bash(path):
    text = str(path)
    if os.name == "nt" and len(text) > 1 and text[1] == ":":
        return "/" + text[0].lower() + text[2:].replace("\\", "/")
    return text


STUB = r"""#!/usr/bin/env bash
set -u
echo "$(basename "$0") $*" >> "$STUB_LOG"
case "${1:-}" in
  is-active) s=$(grep -E "^active:$2=" "$STUB_STATE" | tail -1 | cut -d= -f2); echo "${s:-inactive}"; [[ "$s" == active ]] ;;
  is-enabled) s=$(grep -E "^enabled:$2=" "$STUB_STATE" | tail -1 | cut -d= -f2); echo "${s:-disabled}"; [[ "$s" == enabled ]] ;;
  disable) u=${@: -1}; echo "active:$u=inactive" >> "$STUB_STATE"; echo "enabled:$u=disabled" >> "$STUB_STATE" ;;
  enable) u=${@: -1}; echo "active:$u=active" >> "$STUB_STATE"; echo "enabled:$u=enabled" >> "$STUB_STATE" ;;
  -t) [[ "${STUB_FAIL_TEST:-0}" != 1 ]] ;;
  *) exit 0 ;;
esac
"""

SITE = """server {
    server_name leg.policy-trackr.org;
    client_max_body_size 50M;
    location / {
        proxy_pass         http://localhost:8501/;
    }
    listen [::]:443 ssl ipv6only=on; # managed by Certbot
    listen 443 ssl; # managed by Certbot
    ssl_certificate /etc/letsencrypt/live/leg.policy-trackr.org/fullchain.pem; # managed by Certbot
    ssl_certificate_key /etc/letsencrypt/live/leg.policy-trackr.org/privkey.pem; # managed by Certbot
    include /etc/letsencrypt/options-ssl-nginx.conf; # managed by Certbot
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem; # managed by Certbot
}
server {
    listen 80;
    listen [::]:80;
    server_name leg.policy-trackr.org;
    location / {
        proxy_pass         http://localhost:8501/;
    }
}
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def build(root, *, env_has_key=True, combined_line=False, root_key=True, user_key=True):
    sysd = root / "etc/systemd/system"
    env_line = (f'Environment="DATA_DIR=/srv/policy-trackr/data" "API_KEY={UNIT_KEY}"\n' if combined_line
                else f'Environment="API_KEY={UNIT_KEY}"\n')
    write(sysd / "streamlit.service", "[Service]\nUser=streamlit\nEnvironment=\"DATA_DIR=/srv/policy-trackr/data\"\n"
          + env_line + "ExecStart=/srv/policy-trackr/venv/bin/python -m streamlit run app.py --server.address=0.0.0.0 --server.port=8501\n")
    write(sysd / "streamlit.service.d/90-policy-trackr-improved.conf",
          "[Service]\nEnvironmentFile=/etc/policy-trackr-improved.env\nExecStart=\nExecStart=/srv/r1/.venv/bin/python -m streamlit run app.py --server.address=0.0.0.0 --server.port=8501\n")
    write(sysd / "streamlit.service.d/zz-policy-trackr-release.conf",
          "[Service]\nWorkingDirectory=/srv/r2\nExecStart=\nExecStart=/srv/r2/.venv/bin/python -m streamlit run app.py --server.address=0.0.0.0 --server.port=8501\n")
    write(root / "etc/policy-trackr-improved.env", (f"API_KEY={ENV_KEY}\n" if env_has_key else "") + "RESEND_FROM_EMAIL=x@example.invalid\n")
    write(root / "etc/nginx/sites-available/leg.policy-trackr.org", SITE)
    write(root / "etc/nginx/sites-enabled/leg.policy-trackr.org", SITE)
    write(root / "etc/nginx/sites-enabled/timeclock", "server { listen 443; }\n")
    write(root / "etc/ssh/sshd_config", "Include /etc/ssh/sshd_config.d/*.conf\nPermitRootLogin yes\nPasswordAuthentication yes\n")
    (root / "etc/ssh/sshd_config.d").mkdir(parents=True, exist_ok=True)
    if root_key:
        write(root / "root/.ssh/authorized_keys", "ssh-ed25519 AAAAfixture root@pc\n")
    if user_key:
        write(root / "home/opsadmin/.ssh/authorized_keys", "ssh-ed25519 AAAAfixture ops@pc\n")
        write(root / "home/helper/.ssh/authorized_keys", "ssh-ed25519 AAAAfixture helper@pc\n")
    data = root / "srv/policy-trackr/data"
    for name in ("bills.db", "jobs.db", "staff.db", "users.json", "keywords.json"):
        write(data / name, f"fixture {name}\n")
    (data / "calendar").mkdir(parents=True, exist_ok=True)
    if POSIX_MODES:
        for f in data.iterdir():
            if f.is_file():
                f.chmod(0o644)
        (root / "etc/policy-trackr-improved.env").chmod(0o600)


def tree_hashes(root, skip=("root/policy-trackr-hardening",)):
    out = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and not any(rel.startswith(s) for s in skip):
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest() + (f":{oct(p.stat().st_mode & 0o777)}" if POSIX_MODES else "")
    return out


@unittest.skipUnless(bash_exe(), "bash not available")
class HardeningTest(unittest.TestCase):
    def setUp(self):
        base = Path(tempfile.gettempdir())
        if " " in str(base):
            base = Path(os.environ.get("PUBLIC", r"C:\Users\Public"))
        self.tmp = Path(tempfile.mkdtemp(prefix="gr-harden-test-", dir=base))
        self.root = self.tmp / "root-fs"
        self.stub = self.tmp / "bin"
        self.stub.mkdir()
        for name in ("systemctl", "nginx", "sshd"):
            write(self.stub / name, STUB)
        self.state = self.tmp / "units.state"
        self.state.write_text("active:staff-dashboard.service=activating\nenabled:staff-dashboard.service=enabled\n"
                              "active:streamlit.service=active\n", encoding="utf-8")
        self.calls = self.tmp / "calls.log"
        self.calls.write_text("", encoding="utf-8")
        write(self.stub / "groups", '#!/usr/bin/env bash\ncase "$1" in opsadmin) echo "opsadmin sudo";; *) echo "$1";; esac\n')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def env(self, **extra):
        s = lambda name: f"bash {to_bash(self.stub / name)}"
        return {**os.environ, "ROOT_PREFIX": to_bash(self.root), "SYSTEMCTL": s("systemctl"),
                "NGINX_TEST": s("nginx") + " -t", "NGINX_RELOAD": s("systemctl") + " reload nginx",
                "SSHD_TEST": s("sshd") + " -t", "SSH_RELOAD": s("systemctl") + " reload ssh",
                "ID_GROUPS": s("groups"), "CHOWN": "true", "SKIP_ROOT_CHECK": "1", "SKIP_LIVE_CHECKS": "1",
                "STUB_LOG": to_bash(self.calls), "STUB_STATE": to_bash(self.state), **extra}

    def run_tool(self, script, *args, stdin=None, **extra):
        return subprocess.run([bash_exe(), to_bash(script), *args], env=self.env(**extra), input=stdin,
                              capture_output=True, text=True)

    def assertNoSecrets(self, text):
        for key in (UNIT_KEY, ENV_KEY, NEW_KEY):
            self.assertNotIn(key, text)

    def state_dir(self, output):
        line = [l for l in output.splitlines() if "Rollback:" in l][0]
        path = line.rsplit(" ", 1)[1]
        if os.name == "nt" and path.startswith("/"):
            path = path[1] + ":" + path[2:]
        return path

    def test_report_mode_changes_nothing_and_redacts(self):
        build(self.root)
        before = tree_hashes(self.root)
        r = self.run_tool(HARDEN, "--ssh-key-user=root")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(tree_hashes(self.root), before)
        self.assertNoSecrets(r.stdout + r.stderr)
        self.assertIn("REPORT only", r.stdout)
        self.assertIn("return 301", r.stdout)
        self.assertIn("left untouched: timeclock", r.stdout)
        self.assertNotIn("disable", self.calls.read_text())
        self.assertFalse((self.root / "root/policy-trackr-hardening").exists())

    def test_apply_all_then_rollback_restores_every_byte(self):
        build(self.root)
        before = tree_hashes(self.root)
        r = self.run_tool(HARDEN, "--apply", "--ssh-key-user=root")
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        self.assertNoSecrets(out)
        unit_texts = [p.read_text() for p in (self.root / "etc/systemd/system").rglob("*") if p.is_file()]
        self.assertFalse(any("API_KEY" in t for t in unit_texts))
        self.assertFalse(any("0.0.0.0" in t for t in unit_texts))
        self.assertTrue(all("127.0.0.1" in t for t in unit_texts if "ExecStart=/" in t))
        env_text = (self.root / "etc/policy-trackr-improved.env").read_text()
        self.assertIn(f"API_KEY={ENV_KEY}", env_text)          # env file's key wins
        self.assertIn("RESEND_FROM_EMAIL", env_text)            # other settings preserved
        self.assertIn("DIFFERENT keys", out)
        site = (self.root / "etc/nginx/sites-available/leg.policy-trackr.org").read_text()
        for needle in ("return 301 https://$host$request_uri;", "Strict-Transport-Security",
                       "ssl_certificate /etc/letsencrypt/live/leg.policy-trackr.org/fullchain.pem;",
                       "include /etc/letsencrypt/options-ssl-nginx.conf;", "client_max_body_size 50M;",
                       "proxy_pass         http://127.0.0.1:8501/;", "proxy_set_header   Upgrade $http_upgrade;"):
            self.assertIn(needle, site)
        self.assertEqual(site.count("proxy_pass"), 1)          # port 80 no longer proxies
        sshd = (self.root / "etc/ssh/sshd_config.d/00-policy-trackr-hardening.conf").read_text()
        self.assertIn("PasswordAuthentication no", sshd)
        self.assertIn("PermitRootLogin prohibit-password", sshd)
        calls = self.calls.read_text()
        for call in ("disable --now staff-dashboard.service", "daemon-reload", "restart streamlit.service",
                     "reload nginx", "reload ssh", "nginx -t", "sshd -t"):
            self.assertIn(call, calls)
        if POSIX_MODES:
            self.assertEqual(oct((self.root / "srv/policy-trackr/data/bills.db").stat().st_mode & 0o777), "0o640")
        self.assertEqual((self.root / "etc/nginx/sites-enabled/timeclock").read_text(), "server { listen 443; }\n")

        rb = self.run_tool(ROLLBACK, to_bash(self.state_dir(r.stdout)))
        self.assertEqual(rb.returncode, 0, rb.stdout + rb.stderr)
        self.assertEqual(tree_hashes(self.root), before)
        self.assertIn("enable --now staff-dashboard.service", self.calls.read_text())
        self.assertNoSecrets(rb.stdout + rb.stderr)

    def test_second_apply_changes_no_content(self):
        build(self.root)
        self.assertEqual(self.run_tool(HARDEN, "--apply", "--ssh-key-user=root").returncode, 0)
        after_first = tree_hashes(self.root)
        r = self.run_tool(HARDEN, "--apply", "--ssh-key-user=root")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(tree_hashes(self.root), after_first)
        if POSIX_MODES:
            self.assertIn("nothing to change", r.stdout)

    def test_inline_key_moves_into_env_file_when_missing(self):
        build(self.root, env_has_key=False)
        r = self.run_tool(HARDEN, "--apply", "--only=apikey")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"API_KEY={UNIT_KEY}", (self.root / "etc/policy-trackr-improved.env").read_text())
        self.assertNotIn("API_KEY", (self.root / "etc/systemd/system/streamlit.service").read_text())
        self.assertNoSecrets(r.stdout + r.stderr)

    def test_rotate_key_reads_hidden_input(self):
        build(self.root)
        r = self.run_tool(HARDEN, "--apply", "--only=apikey", "--rotate-key", stdin=NEW_KEY + "\n")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        env_text = (self.root / "etc/policy-trackr-improved.env").read_text()
        self.assertIn(f"API_KEY={NEW_KEY}", env_text)
        self.assertNotIn(ENV_KEY, env_text)
        self.assertNoSecrets(r.stdout + r.stderr)

    def test_combined_environment_line_is_refused_untouched(self):
        build(self.root, combined_line=True)
        before = tree_hashes(self.root)
        r = self.run_tool(HARDEN, "--apply", "--only=apikey")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("edit it by hand", r.stderr)
        self.assertEqual(tree_hashes(self.root), before)
        self.assertNoSecrets(r.stdout + r.stderr)

    def test_nginx_test_failure_restores_site(self):
        build(self.root)
        before = (self.root / "etc/nginx/sites-available/leg.policy-trackr.org").read_bytes()
        r = self.run_tool(HARDEN, "--apply", "--only=https", STUB_FAIL_TEST="1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("original restored", r.stderr)
        self.assertEqual((self.root / "etc/nginx/sites-available/leg.policy-trackr.org").read_bytes(), before)
        self.assertNotIn("reload nginx", self.calls.read_text())

    def test_ssh_gate_requires_key_and_sudo(self):
        build(self.root, root_key=False)
        dropin = self.root / "etc/ssh/sshd_config.d/00-policy-trackr-hardening.conf"
        r = self.run_tool(HARDEN, "--apply", "--only=ssh")
        self.assertIn("ssh step not applied", r.stdout)
        self.assertFalse(dropin.exists())
        r = self.run_tool(HARDEN, "--apply", "--only=ssh", "--ssh-key-user=root")      # root has no key
        self.assertFalse(dropin.exists())
        r = self.run_tool(HARDEN, "--apply", "--only=ssh", "--ssh-key-user=helper")    # key but no sudo
        self.assertFalse(dropin.exists())
        self.assertIn("not a safe path", r.stdout)
        r = self.run_tool(HARDEN, "--apply", "--only=ssh", "--ssh-key-user=opsadmin")  # key + sudo
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(dropin.exists())
        self.assertIn("KEEP THIS SESSION OPEN", r.stdout)


if __name__ == "__main__":
    unittest.main()
