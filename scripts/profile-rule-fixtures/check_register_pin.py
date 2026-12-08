"""Check the register pin against an invented history and malformed files."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

checker = Path(__file__).resolve().parents[1] / "check_register_pin.py"
with TemporaryDirectory() as tmp:
    pin = Path(tmp) / "register.sha"

    def git(*args):
        return subprocess.check_output([
            "git", "-C", tmp, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", *args,
        ], text=True).strip()

    def check(label, contents, error=None):
        pin.write_bytes(contents.encode("ascii"))
        result = subprocess.run([sys.executable, "-I", checker, pin, tmp], capture_output=True, text=True)
        if error is None:
            result.check_returncode()
            assert result.stdout == contents.lower()
        else:
            assert result.returncode == 1 and result.stderr.strip() == error, (label, result)
        print(f"PASS: {label}")

    git("init", "-q", "-b", "main")
    git("commit", "--allow-empty", "-qm", "base")
    base = git("rev-parse", "HEAD")
    git("commit", "--allow-empty", "-qm", "main tip")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("checkout", "-q", "--detach", base)
    check("ancestor accepted", base + "\n")
    malformed = "register pin must be one 40-hex line ending in LF"
    check("two lines", (base + "\n") * 2, malformed)
    check("short SHA", base[:7] + "\n", malformed)
    check("non-hex", "z" + base[1:] + "\n", malformed)
    check("missing newline", base, malformed)
    git("commit", "--allow-empty", "-qm", "side tip")
    check("checkout mismatch", base + "\n", "register checkout does not match pin")
    check("off-main commit", git("rev-parse", "HEAD") + "\n", "register pin is not on graph main")
