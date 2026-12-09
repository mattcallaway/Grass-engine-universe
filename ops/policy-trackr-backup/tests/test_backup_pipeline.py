"""End-to-end test of the cold backup pipeline against a synthetic Policy Trackr host.

No real data, no network, no real systemctl: a stub records stop/start calls.
Run:  python -m unittest discover -s ops/policy-trackr-backup/tests -v
Env:  LEGISCAN_REPO  path to a legiscan_private checkout (enables real schemas and the restore rehearsal)
      BASH_EXE       bash to use (defaults to Git for Windows' bash on Windows, else /bin/bash)
"""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parent
SCRIPT = TOOL / "backup_policy_trackr.sh"
VERIFY = TOOL / "verify_backup.py"
FAKE_SECRET = "FIXTURE-NOT-A-REAL-KEY-7f3a"
LEGISCAN_REPO = os.environ.get("LEGISCAN_REPO")


def bash_exe():
    if os.environ.get("BASH_EXE"):
        return os.environ["BASH_EXE"]
    if os.name == "nt":
        for candidate in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files\Git\usr\bin\bash.exe"):
            if os.path.isfile(candidate):
                return candidate
        return None
    return shutil.which("bash")


def to_bash(path):
    """Windows path -> MSYS path for Git Bash; unchanged elsewhere."""
    text = str(path)
    if os.name == "nt" and len(text) > 1 and text[1] == ":":
        return "/" + text[0].lower() + text[2:].replace("\\", "/")
    return text


def make_base():
    base = Path(tempfile.gettempdir())
    if " " in str(base):  # the script treats ENV_FILES / CONFIG_PATHS as space-separated lists
        base = Path(os.environ.get("PUBLIC", r"C:\Users\Public"))
    return Path(tempfile.mkdtemp(prefix="gr-backup-test-", dir=base))


STUB = r"""#!/usr/bin/env bash
# Minimal systemctl stand-in. State lives in $STUB_STATE (unit=state lines); calls are appended to $STUB_LOG.
set -u
cmd=$1; shift || true
echo "$cmd $*" >> "$STUB_LOG"
get() { grep -E "^$1=" "$STUB_STATE" | tail -1 | cut -d= -f2; }
set_state() { grep -vE "^$1=" "$STUB_STATE" > "$STUB_STATE.tmp" || true; echo "$1=$2" >> "$STUB_STATE.tmp"; mv "$STUB_STATE.tmp" "$STUB_STATE"; }
case "$cmd" in
  list-unit-files) cut -d= -f1 "$STUB_STATE" | sed 's/$/ enabled/' ;;
  is-active) s=$(get "$1"); echo "${s:-inactive}"; [[ "$s" == active ]] ;;
  stop) set_state "$1" inactive ;;
  start) set_state "$1" active ;;
  show) echo "$STUB_WORKDIR" ;;
  *) exit 0 ;;
esac
"""


def build_fixture(base):
    data = base / "srv" / "data"
    data.mkdir(parents=True)
    if LEGISCAN_REPO:
        sys.path.insert(0, LEGISCAN_REPO)
        os.environ.setdefault("DATA_DIR", str(base / "unused-datadir"))
        from corpus_manager import CorpusManager
        from job_manager import JobManager
        from staff_manager import StaffManager
        CorpusManager(str(data / "bills.db"), "").close()
        StaffManager(str(data / "staff.db"))
        JobManager(str(data / "jobs.db"))
    else:
        for name, ddl in (("bills.db", "CREATE TABLE bills(bill_id INTEGER PRIMARY KEY, title TEXT)"),
                          ("staff.db", "CREATE TABLE legislators(legislator_id TEXT PRIMARY KEY)"),
                          ("jobs.db", "CREATE TABLE system_jobs(job_id TEXT PRIMARY KEY, status TEXT)")):
            with sqlite3.connect(data / name) as c:
                c.execute(ddl)
    with sqlite3.connect(data / "bills.db") as c:
        c.execute("INSERT INTO bills (bill_id, title) VALUES (1, 'Synthetic CEQA bill')")
    with sqlite3.connect(data / "jobs.db") as c:
        c.execute("INSERT INTO system_jobs (job_id, status) VALUES ('j1', 'SUCCESS')") if not LEGISCAN_REPO else \
            c.execute("INSERT INTO system_jobs (job_id, job_type, status, start_time) VALUES ('j1','incremental_refresh','SUCCESS','2026-01-01')")
    (data / "users.json").write_text(json.dumps({"fixture_user": {"role": "admin", "password": "x"}}), encoding="utf-8")
    ws = data / "users" / "fixture_user"
    ws.mkdir(parents=True)
    (ws / "tracked_bills.json").write_text("[\"1\"]", encoding="utf-8")
    (ws / "bill_notes.json").write_text("{}", encoding="utf-8")
    etc = base / "etc"
    (etc / "systemd").mkdir(parents=True)
    env_file = etc / "policy-trackr-improved.env"
    env_file.write_text(f"API_KEY={FAKE_SECRET}\n", encoding="utf-8")
    (etc / "systemd" / "streamlit.service").write_text("[Service]\nUser=streamlit\n", encoding="utf-8")
    release = base / "release" / ".streamlit"
    release.mkdir(parents=True)
    (release / "config.toml").write_text("[server]\nheadless = true\n", encoding="utf-8")
    stub = base / "systemctl-stub.sh"
    stub.write_text(STUB, encoding="utf-8", newline="\n")
    state = base / "units.state"
    state.write_text("streamlit.service=active\npolicy-trackr-staff-sync.timer=active\n"
                     "policy-trackr-staff-sync.service=inactive\nunrelated.service=active\n", encoding="utf-8")
    return {"data": data, "env": env_file, "etc": etc, "release": base / "release", "stub": stub,
            "state": state, "log": base / "systemctl.log", "out": base / "out"}


@unittest.skipUnless(bash_exe(), "bash not available")
class BackupPipelineTest(unittest.TestCase):
    def setUp(self):
        self.base = make_base()
        self.fx = build_fixture(self.base)
        self.fx["log"].write_text("", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.base, ignore_errors=True)

    def run_backup(self, *args, data_dir=None):
        fx = self.fx
        env = {**os.environ,
               "DATA_DIR": to_bash(data_dir or fx["data"]), "ENV_FILES": to_bash(fx["env"]),
               "OUT_ROOT": to_bash(fx["out"]), "CONFIG_PATHS": to_bash(fx["etc"] / "systemd"),
               "SYSTEMCTL": f"bash {to_bash(fx['stub'])}", "PYTHON": to_bash(sys.executable),
               "STUB_STATE": to_bash(fx["state"]), "STUB_LOG": to_bash(fx["log"]),
               "STUB_WORKDIR": to_bash(fx["release"]), "UNIT_PATTERN": r"^(streamlit|policy-trackr.*)\.(service|timer)$",
               "SKIP_ROOT_CHECK": "1", "SKIP_OPEN_FILE_CHECK": "1", "QUIESCE_SECONDS": "0",
               "ALLOW_CHMOD_FAILURE": "1" if os.name == "nt" else "0",
               "MSYS2_ARG_CONV_EXCL": ""}
        return subprocess.run([bash_exe(), to_bash(SCRIPT), *args], env=env, capture_output=True, text=True)

    def states(self):
        return dict(line.split("=", 1) for line in self.fx["state"].read_text().split() if "=" in line)

    def verify(self, backup_dir, *extra):
        cmd = [sys.executable, str(VERIFY), str(backup_dir), *extra]
        return subprocess.run(cmd, capture_output=True, text=True)

    def test_dry_run_changes_nothing(self):
        result = self.run_backup()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("DRY RUN complete", result.stdout)
        calls = self.fx["log"].read_text()
        self.assertNotIn("stop ", calls)
        self.assertFalse(self.fx["out"].exists())
        self.assertNotIn(FAKE_SECRET, result.stdout + result.stderr)

    def test_execute_requires_an_encryption_choice(self):
        result = self.run_backup("--execute")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("choose --recipient", result.stderr)
        self.assertNotIn("stop ", self.fx["log"].read_text())

    def test_full_backup_verifies_and_restores_unit_state(self):
        result = self.run_backup("--execute", "--no-encrypt")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        calls = self.fx["log"].read_text().splitlines()
        stops = [c for c in calls if c.startswith("stop ")]
        starts = [c for c in calls if c.startswith("start ")]
        self.assertEqual(stops, ["stop policy-trackr-staff-sync.timer", "stop streamlit.service"])
        self.assertEqual(starts, ["start streamlit.service", "start policy-trackr-staff-sync.timer"])
        self.assertEqual(self.states()["policy-trackr-staff-sync.service"], "inactive")
        self.assertEqual(self.states()["unrelated.service"], "active")
        self.assertNotIn("stop unrelated.service", calls)
        [backup] = list(self.fx["out"].iterdir())
        manifest_text = (backup / "MANIFEST.json").read_text()
        self.assertNotIn(FAKE_SECRET, manifest_text + result.stdout + result.stderr)
        manifest = json.loads(manifest_text)
        self.assertEqual(manifest["checks"], {"files_missing_from_archive": [], "sqlite_failures": []})
        self.assertEqual(manifest["sqlite"]["bills.db"]["rows"]["bills"], 1)
        extra = ["--rehearse", LEGISCAN_REPO] if LEGISCAN_REPO else []
        verified = self.verify(backup, *extra)
        self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
        report = json.loads(verified.stdout)
        self.assertEqual(report["result"], "PASS")
        self.assertTrue(any(name.endswith(".env") for name in report["config"]["env_files"]))
        self.assertNotIn(FAKE_SECRET, verified.stdout + verified.stderr)
        if LEGISCAN_REPO:
            self.assertEqual(report["rehearsal"]["accounts"], 1)

    def test_public_key_encryption_round_trip(self):
        sys.path.insert(0, str(TOOL))
        from verify_backup import gpg_binary
        gpg = gpg_binary()
        if not gpg:
            self.skipTest("gpg not available")
        home = self.base / "gnupg"
        home.mkdir()
        genv = {**os.environ, "GNUPGHOME": to_bash(home) if "Git" in gpg else str(home)}
        for uid in ("backup-test@example.invalid", "second-machine@example.invalid"):
            made = subprocess.run([gpg, "--batch", "--passphrase", "", "--quick-gen-key", uid,
                                   "default", "default", "1d"], env=genv, capture_output=True, text=True)
            self.assertEqual(made.returncode, 0, made.stderr)
        os.environ["GNUPGHOME"] = genv["GNUPGHOME"]
        try:
            result = self.run_backup("--execute", "--recipient=backup-test@example.invalid",
                                     "--recipient=second-machine@example.invalid")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            [backup] = list(self.fx["out"].iterdir())
            self.assertTrue((backup / "data.tar.gz.gpg").is_file())
            self.assertFalse((backup / "data.tar.gz").exists())
            self.assertNotIn(FAKE_SECRET.encode(), (backup / "config.tar.gz.gpg").read_bytes())
            packets = subprocess.run([gpg, "--batch", "--list-packets", "--list-only", str(backup / "data.tar.gz.gpg")],
                                     env=genv, capture_output=True, text=True)
            self.assertEqual((packets.stdout + packets.stderr).count(":pubkey enc packet:"), 2,
                             "backup must be decryptable by either recipient key")
            verified = self.verify(backup)
            self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
        finally:
            os.environ.pop("GNUPGHOME", None)

    def test_tampered_download_is_rejected(self):
        self.assertEqual(self.run_backup("--execute", "--no-encrypt").returncode, 0)
        [backup] = list(self.fx["out"].iterdir())
        archive = backup / "data.tar.gz"
        os.chmod(archive, 0o600)
        payload = bytearray(archive.read_bytes())
        payload[len(payload) // 2] ^= 0xFF
        archive.write_bytes(bytes(payload))
        verified = self.verify(backup)
        self.assertEqual(verified.returncode, 1)
        self.assertIn("does not match SHA256SUMS", verified.stdout)

    def test_failed_integrity_check_still_restarts_units(self):
        (self.fx["data"] / "bills.db").write_bytes(b"not a sqlite database" * 100)
        result = self.run_backup("--execute", "--no-encrypt")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.states()["streamlit.service"], "active")
        self.assertEqual(self.states()["policy-trackr-staff-sync.timer"], "active")
        self.assertFalse(self.fx["out"].exists(), "no backup directory may be published after a failed check")

    def test_missing_required_store_fails_before_stopping_anything(self):
        (self.fx["data"] / "users.json").unlink()
        result = self.run_backup("--execute", "--no-encrypt")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("missing users.json", result.stderr)
        self.assertNotIn("stop ", self.fx["log"].read_text())


if __name__ == "__main__":
    unittest.main()
