"""Check the register pin against an invented history and malformed files."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

checker = Path(__file__).resolve().parents[1] / "check_register_pin.py"
with TemporaryDirectory() as tmp:
    pin = Path(tmp) / "register.sha"
    base_pin = Path(tmp) / "base.sha"

    def git(*args):
        return subprocess.check_output([
            "git", "-C", tmp, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", *args,
        ], text=True).strip()

    def run_checker(program, contents, *base_args):
        pin.write_bytes(contents.encode("ascii"))
        return subprocess.run([sys.executable, "-I", program, pin, tmp, *base_args], capture_output=True, text=True)

    def check(label, contents, error=None, *, base_args=(), notice=None):
        result = run_checker(checker, contents, *base_args)
        if error is None:
            result.check_returncode()
            assert result.stdout == contents.lower()
            if notice:
                assert notice in result.stderr, (label, result)
        else:
            assert result.returncode == 1 and result.stderr.strip() == error, (label, result)
        print(f"PASS: {label}")

    def kill_mutant(label, old, new, contents, *base_args):
        source = checker.read_text()
        assert source.count(old) == 1, label
        mutant = Path(tmp) / "mutant.py"
        mutant.write_text(source.replace(old, new))
        # The real checker rejected this input. Require the weakened one to accept it.
        result = run_checker(mutant, contents, *base_args)
        result.check_returncode()
        assert result.stdout == contents.lower(), (label, result)
        print(f"KILLED: {label}")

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
    side = git("rev-parse", "HEAD")
    git("checkout", "-q", "main")
    git("merge", "-q", "--no-ff", "-m", "merge side", side)
    tip = git("rev-parse", "HEAD")
    git("update-ref", "refs/remotes/origin/main", tip)
    git("checkout", "-q", "--detach", side)
    check("merged side-branch commit", side + "\n", "register pin is not on graph main")
    kill_mutant("walk all parents", '"--first-parent", ', '', side + "\n")

    git("checkout", "-q", "--detach", tip)
    pr = (base_pin,)
    check("no base file skips", tip + "\n", base_args=pr, notice="PR base has no register pin; skipping forward check")
    base_pin.write_text(tip + "\n")
    check("same pin", tip + "\n", base_args=pr)
    git("checkout", "-q", "--detach", base)
    ordering = "base pin is not at or behind the new pin on graph main"
    check("backward pin", base + "\n", ordering, base_args=pr)
    kill_mutant("allow either direction", 'chain[chain.index(sha):]', 'chain', base + "\n", *pr)
    git("checkout", "-q", "--detach", tip)
    base_pin.write_text(base + "\n")
    check("forward pin", tip + "\n", base_args=pr)
    base_pin.write_text(side + "\n")
    check("base pin off the chain", tip + "\n", ordering, base_args=pr)
    base_pin.write_bytes(b"")
    check("empty base pin fails", tip + "\n", malformed, base_args=pr)
