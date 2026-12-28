"""Downloads every version that the `xml` branch doesn't have yet.

The list comes from the developer API, which needs LEGISLATION_API_KEY. The XML
comes from the website, which doesn't. A run that was stopped picks up where it
left off.
"""

import gzip
import json
import os
import queue
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

from lxml import etree

from .repo import Importer

API = "https://api.legislation.govt.nz/v0/works/"
SITE = "https://www.legislation.govt.nz/"
SEARCHES = (
    {"legislation_type": "act"},
    {"legislation_type": "secondary_legislation", "publisher": "Parliamentary Counsel Office"},
)
BASELINE = "2007-09-03"
# These ids become file paths. "~" marks an id that the API can change later.
VERSION_ID = re.compile(r"[a-z-]+_[a-z-]+_\d{4}_\d+[A-Za-z-]*_en_\d{4}-\d\d-\d\d[A-Z]*")
# The limit is 2,000 requests in five minutes, which is 6.6 a second.
SECONDS_BETWEEN_REQUESTS = 0.2
API_CALLS_KEPT_BACK = 100
WORKERS = 12
# The site is behind CloudFront. Its firewall adds this header to a challenge page.
CHALLENGE = "x-amzn-waf-action"
BOT = "NZ Legislation bot <bot@nz-legislation.invalid>"
PARSER = {"resolve_entities": False, "no_network": True, "huge_tree": True}


class QuotaUsed(Exception):
    pass


class Blocked(Exception):
    """The site's firewall refuses this computer. More requests won't help."""


class Client:
    def __init__(self, key):
        self.key = key
        self.lock = threading.Lock()
        self.next_time = 0.0
        self.calls_left = None
        self.blocked = None

    def block(self, reason, url):
        self.blocked = self.blocked or f"{reason} from {url.partition('?')[0]}"
        raise Blocked(self.blocked)

    def wait(self):
        with self.lock:
            at = max(time.monotonic(), self.next_time)
            self.next_time = at + SECONDS_BETWEEN_REQUESTS
        time.sleep(max(0.0, at - time.monotonic()))

    def get(self, url, key=None, final=()):
        """Tries again after an error, but not for the HTTP codes in `final`."""
        request = urllib.request.Request(
            url, headers={"User-Agent": "nzleg/0.1", "Accept-Encoding": "gzip"}
        )
        if key:
            request.add_unredirected_header("X-Api-Key", key)
        refused = False
        for attempt in range(4):
            self.wait()
            if self.blocked:
                raise Blocked(self.blocked)
            try:
                with urllib.request.urlopen(request, timeout=120) as response:
                    if response.headers.get(CHALLENGE):
                        self.block("a firewall challenge", url)
                    body = response.read()
                    if response.headers.get("Content-Encoding") == "gzip":
                        body = gzip.decompress(body)
                    return body, response.headers
            except urllib.error.HTTPError as error:
                if error.headers.get(CHALLENGE):
                    self.block("a firewall challenge", url)
                if error.code == 429 and key:
                    raise QuotaUsed from error
                if error.code in (403, 429):  # the limit for one IP address, or a block
                    if refused:
                        self.block(f"HTTP {error.code} twice, five minutes apart,", url)
                    refused = True
                    with self.lock:
                        self.next_time = max(self.next_time, time.monotonic() + 310)
                elif error.code < 500 or error.code in final:
                    raise
                failure = error
            except OSError as error:
                failure = error
            time.sleep(2**attempt)
        raise failure

    def api(self, path):
        if self.calls_left is not None and self.calls_left <= API_CALLS_KEPT_BACK:
            raise QuotaUsed
        body, headers = self.get(API + path, self.key)
        self.calls_left = int(headers.get("X-RateLimit-Remaining", 10**6))
        return json.loads(body)


def list_works(client):
    works = {}
    for search in SEARCHES:
        page, seen = 1, 0
        while True:
            query = urllib.parse.urlencode(
                dict(search, per_page=100, page=page, sort_by="year_asc")
            )
            body = client.api("?" + query)
            for work in body["results"]:
                latest = work["latest_matching_version"]
                if not VERSION_ID.fullmatch(latest["version_id"]):
                    print(f"skipped: {latest['version_id']}")
                    continue
                works[work["work_id"]] = {
                    "work_id": work["work_id"],
                    "title": latest["title"],
                    "latest": latest["version_id"],
                    "in_force": work["legislation_status"] == "in_force",
                    "status": work.get("act_status") or work.get("instrument_status"),
                    "classification": work.get("act_classification")
                    or work.get("instrument_classification"),
                    "agencies": sorted(work.get("administering_agencies") or []),
                }
            seen += len(body["results"])
            if not body["results"] or seen >= body["total"]:
                break
            page += 1
        print(f"{search['legislation_type']}: {seen} of {body['total']} listed", flush=True)
    return works


def list_versions(client, work_id):
    found, page = [], 1
    while True:
        body = client.api(f"{work_id}/versions?per_page=100&sort=asc&page={page}")
        found += [version["version_id"] for version in body["results"]]
        if not body["results"] or len(found) >= body["total"]:
            return [version for version in found if VERSION_ID.fullmatch(version)]
        page += 1


def order(work):
    """Law in force first. Works that ended before the baseline last."""
    early = work["latest"].split("_en_")[1] < BASELINE
    return (early, not work["in_force"], work["work_id"])


def xml_path(version_id):
    return version_id.split("_en_")[0].replace("_", "/") + ".xml"


def read_works(repo):
    lines = (repo.read("refs/heads/xml", "works.jsonl") or b"").decode().splitlines()
    return {work["work_id"]: work for work in map(json.loads, lines)}


def stamp():
    now = f"{BOT} {int(time.time())} +0000"
    return now, now


class Fetch:
    def __init__(self, client, repo, recheck=0):
        self.client = client
        self.repo = repo
        self.have = set(repo.xml_versions())
        old = read_works(repo)
        self.works = list_works(client)
        for work_id, work in self.works.items():
            work["checked"] = old.get(work_id, {}).get("checked")
            work["checked_on"] = old.get(work_id, {}).get("checked_on")
        # A work that leaves the API's list stays in ours. Its history is still true.
        self.works = {**old, **self.works}
        self.failures = []
        self.missing = []  # the site lists these versions but has no XML for them
        self.queue = queue.Queue(maxsize=WORKERS)
        done = [w for w in self.works.values() if w["checked"] == w["latest"]]
        again = {
            w["work_id"] for w in sorted(done, key=lambda w: w["checked_on"] or "")[:recheck]
        }
        self.todo = iter(
            sorted(
                (
                    w
                    for w in self.works.values()
                    if w["checked"] != w["latest"] or w["work_id"] in again
                ),
                key=order,
            )
        )
        self.lock = threading.Lock()

    def worker(self):
        while True:
            with self.lock:
                work = next(self.todo, None)
            if work is None:
                break
            try:
                self.fetch_work(work)
            except Blocked:
                break
            except Exception as error:  # one bad work must not stop the others
                self.failures.append((work["work_id"], repr(error)))
        self.queue.put(None)

    def fetch_work(self, work):
        try:
            versions, complete = list_versions(self.client, work["work_id"]), True
        except QuotaUsed:
            versions, complete = [work["latest"]], False
        for version in versions:
            if version in self.have:
                continue
            url = SITE + version.replace("_", "/") + ".xml"
            try:
                body, _ = self.client.get(url)
                root = etree.fromstring(body, etree.XMLParser(**PARSER))
                if root.tag not in ("act", "regulation"):
                    raise ValueError(f"not legislation: <{root.tag}>")
            except (OSError, ValueError, etree.XMLSyntaxError) as error:
                gone = getattr(error, "code", None) == 404
                (self.missing if gone else self.failures).append((version, repr(error)))
                complete = False
                continue
            self.queue.put((version, body))
        if complete:
            self.queue.put(work)

    def save_works(self, importer, now):
        lines = (
            json.dumps(self.works[key], ensure_ascii=False, sort_keys=True)
            for key in sorted(self.works)
        )
        importer.commit("refs/heads/xml", *now, "Update the list of works", self.start)
        self.start = None
        importer.write("M 100644 inline works.jsonl\n")
        importer.data("\n".join(lines) + "\n")
        importer.write("checkpoint\n")

    def run(self):
        importer = Importer(self.repo)
        self.start = self.repo.tip("refs/heads/xml")
        self.save_works(importer, stamp())
        threads = [threading.Thread(target=self.worker, daemon=True) for _ in range(WORKERS)]
        for thread in threads:
            thread.start()
        running, saved, last = len(threads), 0, time.monotonic()
        while running:
            item = self.queue.get()
            if item is None:
                running -= 1
            elif isinstance(item, dict):
                item["checked"] = item["latest"]
                item["checked_on"] = date.today().isoformat()
            else:
                version, body = item
                importer.commit("refs/heads/xml", *stamp(), version + "\n")
                importer.write(f"M 100644 inline {xml_path(version)}\n")
                importer.data(body)
                saved += 1
            if time.monotonic() - last > 300:
                last = time.monotonic()
                self.save_works(importer, stamp())
                self.report(saved)
        self.save_works(importer, stamp())
        importer.close()
        self.report(saved)
        for name, reason in self.failures:
            print(f"failed: {name}: {reason}")
        for name, _ in self.missing:
            print(f"no XML at the source: {name}")
        if self.client.blocked:
            raise Blocked(self.client.blocked)
        return len(self.failures)

    def report(self, saved):
        left = sum(w["checked"] != w["latest"] for w in self.works.values())
        print(
            f"{time.strftime('%H:%M')} {saved} versions saved, {left} works not complete, "
            f"{len(self.failures)} failed, {self.client.calls_left} API calls left",
            flush=True,
        )


def fetch(repo, recheck=0):
    """Returns the number of failures that need a look."""
    key = os.environ.get("LEGISLATION_API_KEY")
    if not key:
        sys.exit("Set LEGISLATION_API_KEY")
    return Fetch(Client(key), repo, recheck).run()
