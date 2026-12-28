"""python -m nzleg {fetch,images,build,update} --repo DIR"""

import argparse
import sys
from pathlib import Path

from .fetch import Blocked, fetch
from .guide import Guide
from .history import build
from .images import fetch_images
from .repo import Repo

INCOMPLETE = 75  # job.sh pushes what is here, and then fails so that someone looks
URL = "https://github.com/joshmcarthur/nz-legislation"


def main():
    parser = argparse.ArgumentParser(description="Keeps New Zealand legislation as git history.")
    parser.add_argument(
        "command",
        choices=("fetch", "images", "build", "update"),
        help="fetch: XML and images to the xml branch. images: only the images. "
        "build: main and guide from it. update: fetch and build.",
    )
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--url", default=URL, help="the repository's web address, for links")
    parser.add_argument("--rebuild", action="store_true", help="make main again from nothing")
    parser.add_argument(
        "--recheck", type=int, default=0, help="look for late versions of this many works"
    )
    args = parser.parse_args()
    repo = Repo(args.repo)
    failures = 0
    try:
        if args.command in ("fetch", "update"):
            failures = fetch(repo, args.recheck)
        if args.command != "build":
            fetch_images(repo)
    except Blocked as error:
        # No build: main can't be corrected later, so it must not miss an image.
        print(f"Blocked: {error}", file=sys.stderr)
        sys.exit(INCOMPLETE)
    if args.command in ("build", "update"):
        if not repo.xml_versions():
            sys.exit("The xml branch has no versions. Run fetch first.")
        count = build(repo, args.url.rstrip("/"), args.rebuild)
        if count or not repo.tip("refs/heads/guide"):
            print(f"{Guide(repo, args.url.rstrip('/')).run()} guide pages")
    if failures:
        sys.exit(INCOMPLETE)


if __name__ == "__main__":
    main()
