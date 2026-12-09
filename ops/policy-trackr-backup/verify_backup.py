"""Verify a Policy Trackr cold backup after it has been copied off the server.

Checks, without printing any secret value:
  1. SHA256SUMS matches the downloaded files (detects a damaged or incomplete copy).
  2. MANIFEST.json reports no SQLite failures and no files missing from the archive.
  3. The data archive is safe to extract (regular files under data/ only) and every manifest file is
     present with the recorded sha256.
  4. Each SQLite store re-opened from the archive passes quick_check, and row counts match the manifest.
  5. The config archive holds the environment file(s) and unit files (names only are reported).
  6. Optional --rehearse: runs legiscan_private/tools/rehearse_restore.py against the data archive,
     which restores into a temp dir, applies the current release's schema adoption, and proves
     existing records and private files are unchanged.

Encrypted archives (*.gpg) are decrypted into a temporary directory with the local `gpg`
(it prompts for the passphrase or uses your private key) and deleted afterwards.
"""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
from contextlib import closing
from pathlib import Path, PurePosixPath


class VerifyError(Exception):
    pass


def sha256_path(path):
    digest = hashlib.sha256()
    with open(path, "rb") as source:
        for block in iter(lambda: source.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check_sums(backup):
    sums = backup / "SHA256SUMS"
    if not sums.is_file():
        raise VerifyError("SHA256SUMS is missing")
    checked = []
    for line in sums.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, name = line.split(None, 1)
        name = name.lstrip("*").strip()
        target = backup / name
        if not target.is_file():
            raise VerifyError(f"{name} listed in SHA256SUMS is missing")
        if sha256_path(target) != expected:
            raise VerifyError(f"{name} does not match SHA256SUMS (damaged or incomplete copy)")
        checked.append(name)
    for required in ("MANIFEST.json",):
        if required not in checked:
            raise VerifyError(f"SHA256SUMS does not cover {required}")
    return checked


def gpg_binary():
    found = shutil.which("gpg")
    if found:
        return found
    for candidate in (r"C:\Program Files\Git\usr\bin\gpg.exe", r"C:\Program Files (x86)\GnuPG\bin\gpg.exe",
                      r"C:\Program Files\GnuPG\bin\gpg.exe"):
        if os.path.isfile(candidate):
            return candidate
    return None


def materialize(backup, name, scratch):
    """Return a plaintext path for data.tar.gz / config.tar.gz, decrypting into scratch if needed."""
    plain = backup / name
    if plain.is_file():
        return plain
    encrypted = backup / f"{name}.gpg"
    if not encrypted.is_file():
        raise VerifyError(f"neither {name} nor {name}.gpg is present")
    gpg = gpg_binary()
    if not gpg:
        raise VerifyError("gpg is not installed; install Gpg4win or use Git for Windows' gpg to decrypt")
    out = scratch / name
    result = subprocess.run([gpg, "--quiet", "--yes", "-o", str(out), "-d", str(encrypted)])
    if result.returncode != 0 or not out.is_file():
        raise VerifyError(f"could not decrypt {name}.gpg")
    return out


def safe_members(archive):
    with tarfile.open(archive, "r:*") as backup:
        members = backup.getmembers()
    seen = set()
    for member in members:
        path = PurePosixPath(member.name)
        if (not path.parts or path.parts[0] != "data" or ".." in path.parts or "\\" in member.name
                or ":" in member.name or not (member.isfile() or member.isdir())):
            raise VerifyError("data archive contains an entry outside data/ or a non-regular file")
        key = path.as_posix().casefold()
        if key in seen:
            raise VerifyError("data archive contains duplicate paths")
        seen.add(key)
    return members


def verify_data(archive, manifest, scratch):
    safe_members(archive)
    root = scratch / "restore"
    root.mkdir()
    with tarfile.open(archive, "r:*") as backup:
        backup.extractall(root, filter="data")
    data = root / "data"
    problems = []
    for relative, meta in manifest["data_files"].items():
        path = data / relative
        if not path.is_file():
            problems.append(f"missing: {relative}")
        elif sha256_path(path) != meta["sha256"]:
            problems.append(f"hash differs: {relative}")
    for required in ("users.json", "bills.db", "staff.db", "jobs.db"):
        if not (data / required).is_file():
            problems.append(f"required file absent: {required}")
    sqlite_report = {}
    for name, recorded in manifest.get("sqlite", {}).items():
        path = data / name
        if not path.is_file():
            continue
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as connection:
            entry = {"quick_check": connection.execute("PRAGMA quick_check").fetchone()[0]}
            for table, count in (recorded.get("rows") or {}).items():
                if count is None:
                    continue
                actual = connection.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
                if actual != count:
                    problems.append(f"row count differs: {name}.{table} {actual} != {count}")
                entry.setdefault("rows", {})[table] = actual
        if entry["quick_check"] != "ok":
            problems.append(f"quick_check failed: {name}")
        sqlite_report[name] = entry
    return problems, sqlite_report, len(manifest["data_files"])


def verify_config(archive, manifest):
    with tarfile.open(archive, "r:*") as config:
        names = [m.name for m in config.getmembers() if m.isfile()]
    recorded = {entry["path"] for entry in manifest.get("config_files", [])}
    problems = [f"config file listed in manifest but absent: {n}" for n in sorted(recorded - set(names))]
    env_files = [n for n in names if n.rstrip("/").endswith(".env")]
    units = [n for n in names if n.endswith((".service", ".timer", ".conf"))]
    if not env_files:
        problems.append("no environment (.env) file in the config archive: the API key would not be preserved")
    return problems, {"files": len(names), "env_files": env_files, "unit_files": len(units)}


def rehearse(repo, archive, python):
    script = Path(repo) / "tools" / "rehearse_restore.py"
    if not script.is_file():
        raise VerifyError(f"rehearse_restore.py not found under {repo}")
    env = {**os.environ, "API_KEY": "", "LEGISCAN_BACKGROUND_JOBS": "0", "NOTIFICATION_DATABASE_URL": ""}
    with tempfile.TemporaryDirectory(prefix="rehearsal-datadir-") as data_dir:
        env["DATA_DIR"] = data_dir  # keeps config.py from creating a stray store (AUD-0008)
        result = subprocess.run([python, str(script), str(archive)], cwd=repo, env=env,
                                capture_output=True, text=True)
    output = (result.stdout or "") + (result.stderr or "")
    try:
        parsed = json.loads(result.stdout)
    except ValueError:
        parsed = None
    return result.returncode, parsed, output.strip()[-2000:]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("backup_dir", type=Path)
    parser.add_argument("--rehearse", metavar="LEGISCAN_REPO", help="path to a legiscan_private checkout")
    parser.add_argument("--python", default=sys.executable, help="python with legiscan_private requirements")
    args = parser.parse_args()
    backup = args.backup_dir.resolve()
    report = {"backup_dir": backup.name}
    try:
        report["sha256sums_checked"] = check_sums(backup)
        manifest = json.loads((backup / "MANIFEST.json").read_text(encoding="utf-8"))
        if manifest.get("format") != "policy-trackr-cold-backup/1":
            raise VerifyError("unexpected manifest format")
        report["created_utc"] = manifest["created_utc"]
        report["release_revision"] = manifest.get("release_revision")
        report["units_before"] = manifest.get("units_before")
        problems = [f"server-side check: {p}" for p in manifest["checks"]["sqlite_failures"]]
        problems += [f"server-side missing: {p}" for p in manifest["checks"]["files_missing_from_archive"]]
        with tempfile.TemporaryDirectory(prefix="backup-verify-") as directory:
            scratch = Path(directory)
            data_archive = materialize(backup, "data.tar.gz", scratch)
            config_archive = materialize(backup, "config.tar.gz", scratch)
            for name, path in (("data.tar.gz", data_archive), ("config.tar.gz", config_archive)):
                if sha256_path(path) != manifest["archives"][name]["sha256"]:
                    problems.append(f"{name} differs from the archive hash recorded on the server")
            data_problems, report["sqlite"], report["data_files"] = verify_data(data_archive, manifest, scratch)
            config_problems, report["config"] = verify_config(config_archive, manifest)
            problems += data_problems + config_problems
            if args.rehearse:
                code, parsed, tail = rehearse(args.rehearse, data_archive, args.python)
                report["rehearsal"] = parsed if parsed is not None else {"exit_code": code, "output_tail": tail}
                if code != 0:
                    problems.append(f"rehearse_restore.py exited {code}")
        report["problems"] = problems
    except (VerifyError, OSError, ValueError, KeyError, tarfile.TarError, sqlite3.Error) as error:
        report["problems"] = [f"{type(error).__name__}: {error}"]
    report["result"] = "PASS" if not report["problems"] else "FAIL"
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
