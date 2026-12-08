"""Print the register pin; with a checkout, also verify its revision and ancestry."""

import re
import subprocess
from argparse import ArgumentParser
from pathlib import Path

parser = ArgumentParser(description=__doc__)
parser.add_argument("pin", type=Path)
parser.add_argument("checkout", nargs="?")
args = parser.parse_args()
raw = args.pin.read_bytes()
if not re.fullmatch(rb"[0-9A-Fa-f]{40}\n", raw):
    raise SystemExit("register pin must be one 40-hex line ending in LF")
sha = raw[:-1].decode("ascii").lower()
if args.checkout:
    git = ["git", "-C", args.checkout]
    if subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != sha:
        raise SystemExit("register checkout does not match pin")
    result = subprocess.run([*git, "merge-base", "--is-ancestor", sha, "refs/remotes/origin/main"])
    if result.returncode == 1:
        raise SystemExit("register pin is not on graph main")
    result.check_returncode()
print(sha)
