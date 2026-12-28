"""python -m nzleg fetch --repo DIR"""

import argparse
from pathlib import Path

from .fetch import fetch
from .repo import Repo


def main():
    parser = argparse.ArgumentParser(description="Keeps New Zealand legislation as git history.")
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("fetch", help="download new versions to the xml branch")
    one.add_argument("--repo", type=Path, required=True)
    one.add_argument(
        "--recheck", type=int, default=0, help="also look for late versions of this many works"
    )
    args = parser.parse_args()
    fetch(Repo(args.repo), args.recheck)


if __name__ == "__main__":
    main()
