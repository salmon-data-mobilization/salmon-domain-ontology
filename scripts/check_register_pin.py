"""Print the register pin; verify its checkout, main history and optional PR base pin."""

import re
import subprocess
import sys
from argparse import ArgumentParser
from pathlib import Path

def read_pin(path):
    raw = path.read_bytes()
    if not re.fullmatch(rb"[0-9A-Fa-f]{40}\n", raw):
        raise SystemExit("register pin must be one 40-hex line ending in LF")
    return raw[:-1].decode("ascii").lower()


parser = ArgumentParser(description=__doc__)
parser.add_argument("pin", type=Path)
parser.add_argument("checkout", nargs="?")
parser.add_argument("base_pin", nargs="?", type=Path, help="PR base pin file (absent before introduction)")
args = parser.parse_args()
sha = read_pin(args.pin)
if args.checkout:
    git = ["git", "-C", args.checkout]
    if subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != sha:
        raise SystemExit("register checkout does not match pin")
    chain = subprocess.check_output([*git, "rev-list", "--first-parent", "refs/remotes/origin/main"], text=True).splitlines()
    if sha not in chain:
        raise SystemExit("register pin is not on graph main")
    if args.base_pin is not None:
        try:
            base_sha = read_pin(args.base_pin)
        except FileNotFoundError:
            print("PR base has no register pin; skipping forward check", file=sys.stderr)
        else:
            # rev-list is newest first; include the new pin to allow an unchanged pin.
            if base_sha not in chain[chain.index(sha):]:
                raise SystemExit("base pin is not at or behind the new pin on graph main")
print(sha)
