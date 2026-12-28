"""Downloads the images that the versions on the `xml` branch use.

No API key is needed. Each work keeps one copy per image name, because the site
sometimes re-encodes a picture that hasn't changed.
"""

import html
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import batched
from urllib.parse import quote

from .fetch import SITE, WORKERS, Blocked, Client, stamp
from .history import batches, in_parallel, shared, split_version, work_path
from .render import picture_name
from .repo import Blobs, Importer

GRAPHIC = re.compile(
    rb"""<graphic(?:\.inline)?\b(?:[^>"']|"[^"]*"|'[^']*')*?\sfileref=(["'])(.*?)\1"""
)
IMAGES_IN_A_COMMIT = 500


def references_in(batch):
    blobs, found = Blobs(shared["repo"]), []
    for _, versions, _ in batch:
        for version in versions:
            names = set(GRAPHIC.findall(blobs[shared["xml"][version][0]]))
            found += [(version, html.unescape(name.decode())) for _, name in names]
    return found


def references(repo):
    """{path of the image: [(version, name in the XML)]}, oldest version first."""
    xml, by_work, found = repo.xml_versions(), defaultdict(list), defaultdict(list)
    for version in sorted(xml, key=split_version):
        by_work[split_version(version)[0]].append(version)
    shared.update(repo=repo, xml=xml)
    groups = [(work, versions, None) for work, versions in by_work.items()]
    for part in in_parallel(references_in, batches(repo, xml, groups)):
        for version, fileref in part:
            name = picture_name(fileref)
            if name:
                found[f"{work_path(split_version(version)[0])}/{name}"].append((version, fileref))
            else:
                print(f"skipped image: {version}: {fileref!r}")
    return {path: sorted(uses) for path, uses in found.items()}


def download(client, uses):
    """The JPEG from the newest version that has it, or else from the oldest."""
    for version, fileref in dict.fromkeys((uses[-1], uses[0])):
        for ending in (".jpg", ".JPG"):  # the site uses both, and gives 500 for the wrong one
            address = quote(fileref.rpartition(".")[0] + ending)
            try:
                body, _ = client.get(f"{SITE}{version.replace('_', '/')}/{address}", final=(500,))
            except OSError:
                continue
            if body.startswith(b"\xff\xd8\xff"):
                return body
            if body.lstrip().startswith(b"<"):
                raise Blocked(f"a web page in place of an image from {SITE}")
    return None


def fetch_images(repo, client=None):
    client, have = client or Client(None), repo.pictures()
    todo = sorted((path, uses) for path, uses in references(repo).items() if path not in have)
    print(f"{len(todo)} images to download, {len(have)} here", flush=True)
    missing, saved = [], 0
    if not todo:
        return saved
    start, importer = repo.tip("refs/heads/xml"), Importer(repo)
    try:
        with ThreadPoolExecutor(WORKERS) as pool:
            for part in batched(todo, IMAGES_IN_A_COMMIT):
                bodies = list(pool.map(lambda item: download(client, item[1]), part))
                good = [(path, body) for (path, _), body in zip(part, bodies) if body]
                missing += [path for (path, _), body in zip(part, bodies) if not body]
                if good:
                    now = stamp()
                    importer.commit("refs/heads/xml", *now, f"Add {len(good)} images\n", start)
                    start = None
                    for path, body in good:
                        importer.write(f"M 100644 inline {path}\n")
                        importer.data(body)
                    importer.write("checkpoint\n")
                    saved += len(good)
                print(f"{saved} images saved, {len(missing)} not found", flush=True)
    finally:  # keep what is here if the site blocks us
        importer.close()
    for path in missing:
        print(f"image not found: {path}")
    return saved
