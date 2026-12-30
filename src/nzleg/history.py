"""Builds `main`: one Markdown commit for each version, in date order."""

import hashlib
import multiprocessing
import os
import posixpath
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from datetime import UTC, date, datetime, timedelta, timezone
from importlib.resources import files
from pathlib import Path
from urllib.parse import quote

from .fetch import BASELINE, BOT, SITE, read_works
from .render import (
    ATIDLM,
    long_date,
    parse,
    picture_name,
    plain,
    real,
    render,
    title_of,
)
from .repo import Blobs, Importer

MAIN = "refs/heads/main"
# Noon in New Zealand is the same calendar day in New Zealand and in UTC.
NOON = timezone(timedelta(hours=12))
# Elements that get a link anchor. render.py puts one above each heading.
ANCHORED = re.compile(
    rb"<(?:act|regulation|prov|schedule|part|subpart|form|preamble|conv|head\d"
    rb"|schedule\.amendments\.group\d)\b[^>]*?\sid=\"([^\"]+)\""
)
ISO_DATE = re.compile(r"\d{4}-\d\d-\d\d")
BATCH_BYTES = 60_000_000
FIRST_YEAR_TAG = 2007


def split_version(version):
    """act_public_1961_43_en_2025-11-27B -> (act_public_1961_43, 2025-11-27, B)"""
    work, _, day = version.partition("_en_")
    return work, day[:10], day[10:]


def version_order(version):
    """Oldest first. On one date, A is the text as enacted, so it goes before no letter."""
    work, day, letter = split_version(version)
    return work, day, letter != "A", letter


def work_path(work):
    return work.replace("_", "/")


def slug(title):
    text = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text.replace("'", "")).strip("-")
    return text if len(text) <= 80 else text[:80].rsplit("-", 1)[0]


def timestamp(iso):
    """Seconds since 1970. Git has no valid date before that, so older law gets 0."""
    noon = datetime.combine(date.fromisoformat(iso), datetime.min.time(), NOON)
    return max(0, int(noon.timestamp()) + 12 * 3600)


# -- reading the XML, in several processes ---------------------------------

shared = {}


def ids_in(batch):
    repo, items = shared["repo"], batch
    blobs, found = Blobs(repo), {}
    for work, versions, _ in items:
        for version in versions:
            for match in ANCHORED.findall(blobs[shared["xml"][version][0]]):
                found.setdefault(match.decode(), work)
    return found


def linker(work):
    here = posixpath.dirname(shared["paths"][work])

    def link(target):
        other = shared["ids"].get(target)
        if other == work:
            return f"#{target}"
        if other is None:
            return None
        if other in shared["ended"]:  # not on main, but the guide has a page for it
            return f"{shared['url']}/blob/guide/{shared['paths'][other]}"
        return f"{posixpath.relpath(shared['paths'][other], here)}#{target}"

    return link


def imager(work, used):
    """Gives the address of an image, and puts its file in `used`."""
    folder = posixpath.basename(shared["paths"][work])[:-3]

    def image(fileref):
        name = picture_name(fileref)
        blob = shared["pictures"].get(f"{work_path(work)}/{name}")
        if blob is None:
            return None
        used[name] = blob
        return quote(f"{folder}/{name}")

    return image


def notes_of(root):
    return {note.get("id") or plain(note): note for note in root.iter("history-note")}


def note_date(note):
    words = re.search(r"(\d{1,2}) ([A-Z][a-z]+) (\d{4})", plain(note.find("amendment-date")))
    try:
        return datetime.strptime(" ".join(words.groups()), "%d %B %Y").date().isoformat()
    except (AttributeError, ValueError):
        return None


def amendments(notes, after):
    """Who changed this version, and how: ([(work or None, title)], {operation: count}).

    A note from before the last version is not news: PCO sometimes gives old
    notes new ids. A note with no clear date counts."""
    who, how = {}, Counter()
    for note in notes:
        if (note_date(note) or after) < after:
            continue
        operation = plain(note.find("amending-operation")).lower()
        if operation:
            how[operation] += 1
        if "editorial" in operation:
            continue
        title = plain(note.find("amending-leg"))
        if not title:
            continue
        target = note.find("amending-provision")
        target = target.get("href") if target is not None else None
        if target is None:
            pair = note.find(f".//{ATIDLM}resourcepair")
            target = pair.get(ATIDLM + "targetXmlId") if pair is not None else None
        who.setdefault(title, None)
        number = re.search(r"\((\d{4}) No (\d+)\)", plain(note))
        named = f"act_public_{number[1]}_{number[2]}" if number else None
        who[title] = (
            who[title] or shared["ids"].get(target) or (named if named in shared["paths"] else None)
        )
    return [(work, title) for title, work in who.items()], dict(how)


def facts_of(root, work):
    """The parts of the top-level tag that say something about this work."""
    get = lambda name: real(root.get(name))  # noqa: E731
    year, number = work.split("_")[2:4]
    if root.tag == "act":
        return {"Number": f"{year} No {number}", "Assent": get("date.assent")}
    series = {
        "statutory-regulation": "SR",
        "legislative-instrument": "LI",
        "secondary-legislation": "SL",
    }.get(root.get("series"), "SR" if int(year) < 2013 else "LI" if int(year) < 2021 else "SL")
    return {
        "Number": f"{series} {year}/{number}",
        "Made": get("date.signed"),
        "Gazetted": get("date.gazetted"),
    }


def page_links(work, path, version):
    base = shared["url"]
    return [
        f"[All versions]({base}/blob/guide/{path})",
        f"[History]({base}/commits/main/{path})",
        f"[Blame]({base}/blame/main/{path})",
        f"[Official version]({SITE}{version.replace('_', '/')}/)",
        f"[How to use this]({base}#readme)",
    ]


def render_batch(batch):
    """Writes the Markdown blobs. Returns what the commits need to say."""
    repo, blobs, out = shared["repo"], Blobs(shared["repo"]), []
    importer = Importer(repo)
    for work, versions, before in batch:
        path = shared["paths"][work]
        old = notes_of(parse(blobs[shared["xml"][before][0]])) if before else None
        old_day = split_version(before)[1] if before else ""
        for version in versions:
            root = parse(blobs[shared["xml"][version][0]])
            title, facts = title_of(root), facts_of(root, work)
            constant = {"title": title, "work": work_path(work)}
            constant |= {name.lower(): value for name, value in facts.items() if value}
            pictures = {}
            page = render(
                root,
                constant.items(),
                page_links(work, path, version),
                linker(work),
                imager(work, pictures),
            ).encode()
            importer.blob(page)
            notes = notes_of(root)
            new = [note for key, note in notes.items() if old is not None and key not in old]
            who, how = amendments(new, old_day)
            ended = real(root.get("date.terminated"))
            if ended and not (ISO_DATE.fullmatch(ended) and ended <= split_version(version)[1]):
                ended = None  # an end that is still in the future
            out.append(
                {
                    "version": version,
                    "blob": hashlib.sha1(b"blob %d\0" % len(page) + page).hexdigest(),
                    "pictures": pictures,
                    "title": title,
                    "facts": facts
                    | {
                        "Xml-Id": root.get("id"),
                        "First-Valid": real(root.get("date.first.valid")),
                        "Instructing-Office": real(root.get("instructing.office")),
                    },
                    "ended": ended,
                    "ending": root.get("terminated") or None,
                    "amended_by": who,
                    "changes": how,
                    "known_amendments": len(notes),
                }
            )
            old, old_day = notes, split_version(version)[1]
    importer.close()
    return out


def batches(repo, xml, groups):
    """Splits [(work, versions, version before)] into tasks of about equal size."""
    names = [version for _, versions, _ in groups for version in versions]
    listing = repo.git(
        "cat-file", "--batch-check", data="".join(xml[v][0] + "\n" for v in names).encode()
    )
    sizes = dict(zip(names, (int(line.split()[2]) for line in listing.splitlines())))
    tasks, task, total = [], [], 0
    for work, versions, before in groups:
        part = []
        for version in versions:
            if total and total + sizes[version] > BATCH_BYTES:
                if part:
                    task.append((work, part, before))
                    before = part[-1]
                tasks.append(task)
                task, part, total = [], [], 0
            part.append(version)
            total += sizes[version]
        task.append((work, part, before))
    return tasks + [task] if task else tasks


def in_parallel(function, tasks):
    with multiprocessing.get_context("fork").Pool() as pool:
        yield from pool.imap(function, tasks)


# -- commit messages -------------------------------------------------------


def message(item, work, day, letter, first, sources):
    enacted = item["facts"].get("Assent") or item["facts"].get("Made")
    is_act = work.startswith("act_")
    if item["ended"]:
        event = f"{item['ending'] or ('repealed' if is_act else 'revoked')} {long_date(item['ended'])}"
    elif first and day < BASELINE or first and enacted and day[:4] == enacted[:4]:
        event = f"{'enacted' if is_act else 'made'} {long_date(day)}"
    else:
        event = f"as at {long_date(day)}"
    lines = [f"{item['title']}: {event}" + (f" (version {letter})" if letter else ""), ""]
    if day == BASELINE and not first:
        lines += [
            "This is the first consolidated text published online, so it includes every change",
            f"made since the version before it. Its notes list {item['known_amendments']} amendments.",
            "",
        ]
    trailers = [("Work", work_path(work)), ("Title", item["title"]), *item["facts"].items()]
    trailers += [
        ("Version-Date", day),
        ("Version-Id", item["version"]),
        ("Ended", item["ended"]),
        *(
            ("Amended-By", f"{work_path(by)} {title}" if by else title)
            for by, title in item["amended_by"]
        ),
        ("Changes", ", ".join(f"{name} {n}" for name, n in sorted(item["changes"].items()))),
        ("Official-Url", f"{SITE}{item['version'].replace('_', '/')}/"),
        *sources,
    ]
    lines += [f"{name}: {value}" for name, value in trailers if value]
    return "\n".join(lines) + "\n"


def code_commit():
    """The commit of this program: from the image, or from its own checkout."""
    if os.environ.get("NZLEG_CODE_COMMIT"):
        return os.environ["NZLEG_CODE_COMMIT"]
    done = subprocess.run(
        ["git", "-C", str(Path(__file__).parent), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
    )
    return done.stdout.strip() or None


def put(path, item):
    """The file changes that make `path` and its folder of images this version."""
    folder = path[:-3]
    lines = [f"D {folder}", f"M 100644 {item['blob']} {path}"]
    lines += [f"M 100644 {blob} {folder}/{name}" for name, blob in sorted(item["pictures"].items())]
    return "\n".join(lines) + "\n"


def drop(path):
    return f"D {path}\nD {path[:-3]}\n"


# -- the build -------------------------------------------------------------


def versions_on_main(repo):
    if not repo.tip(MAIN):
        return set()
    log = repo.git("log", "--format=%(trailers:key=Version-Id,valueonly)", MAIN)
    return set(log.decode().split())


def paths_on_main(repo):
    """{work path: file path} for every file that was ever on main."""
    if not repo.tip(MAIN):
        return {}
    names = repo.git("log", "--diff-filter=A", "--no-renames", "--name-only", "--format=", MAIN)
    found = {}
    for path in names.decode().splitlines():
        folder, name = posixpath.split(path)
        if folder and name.endswith(".md"):
            found[f"{folder}/{name.partition('-')[0]}"] = path
    return found


def choose_paths(repo, first_versions, xml):
    """A path never changes, so a work that has one keeps it."""
    known, blobs, paths = paths_on_main(repo), Blobs(repo), {}
    for work, version in first_versions.items():
        place = work_path(work)
        if place not in known:
            head = blobs[xml[version][0]]
            title = re.search(rb"<title\b[^>]*>.*?</title>", head, re.S)
            known[place] = f"{place}-{slug(plain(parse(title[0])))}.md"
        paths[work] = known[place]
    return paths


def build(repo, url, rebuild=False):
    rebuild = rebuild or not repo.tip(MAIN)
    xml, works = repo.xml_versions(), read_works(repo)
    done = set() if rebuild else versions_on_main(repo)
    by_work = defaultdict(list)
    for version in sorted(xml, key=version_order):
        by_work[split_version(version)[0]].append(version)
    todo = [
        (work, [version], versions[i - 1] if i else None)
        for work, versions in by_work.items()
        for i, version in enumerate(versions)
        if version not in done
    ]
    if rebuild:  # whole works together, so that git packs them well
        todo = [(work, versions, None) for work, versions in by_work.items()]
    old_refs = repo.git("for-each-ref", "--format=%(refname)", "refs/works", "refs/tags").decode()
    if rebuild:
        repo.git("update-ref", "--stdin", data="".join(
            f"delete {ref}\n" for ref in old_refs.split()
            if ref.startswith(("refs/works/", "refs/tags/enacted/", "refs/tags/in-force/"))
        ).encode())
        if repo.tip(MAIN):
            repo.git("update-ref", "-d", MAIN)
        old_refs = ""

    shared.update(repo=repo, xml=xml, url=url, pictures=repo.pictures())
    shared["paths"] = choose_paths(repo, {w: v[0] for w, v in by_work.items()}, xml)
    shared["ended"] = {
        name
        for name, work in works.items()
        if not work["in_force"] and work["status"] != "not_yet_in_force"
    }
    scan = [(w, v if rebuild else v[-1:], None) for w, v in by_work.items()] if todo else []
    ids = {}
    for found in in_parallel(ids_in, batches(repo, xml, scan)):
        for target, work in found.items():
            ids.setdefault(target, work)
    shared["ids"] = ids
    print(f"{len(ids)} link targets", flush=True)

    items = [item for out in in_parallel(render_batch, batches(repo, xml, todo)) for item in out]
    print(f"{len(items)} versions rendered", flush=True)
    Writer(repo, xml, works, by_work, items, set(old_refs.split())).run()
    return len(items)


class Writer:
    def __init__(self, repo, xml, works, by_work, items, refs):
        self.repo, self.xml, self.works, self.by_work = repo, xml, works, by_work
        self.paths, self.refs = shared["paths"], refs
        self.items = sorted(items, key=self.order)
        self.parent = repo.tip(MAIN)
        self.clock = 0
        self.present = set()
        if self.parent:
            self.clock = int(repo.git("log", "-1", "--format=%ct", MAIN))
            self.present = set(repo.git("ls-tree", "-r", "--name-only", MAIN).decode().split("\n"))
        self.chains = {}
        self.years = [(self.clock, self.parent)] if self.parent else []  # for the yearly tags
        # The new versions of each work that come after all versions on main.
        new = {item["version"] for item in items}
        self.expected = set()
        for versions in by_work.values():
            for version in reversed(versions):
                if version not in new:
                    break
                self.expected.add(version)
        self.code = code_commit()

    def order(self, item):
        """On one date: new law, then the law it changes, then law that ends."""
        work, day, not_a, letter = version_order(item["version"])
        kind, subtype, year, number = work.split("_")[:4]
        first = self.by_work[work][0] == item["version"]
        digits = int(re.match(r"\d+", number)[0]) if number[0].isdigit() else 0
        return day, bool(item["ended"]), not first, kind, int(year), digits, work, not_a, letter

    def commit(self, ref, when, text, parent):
        # The committer date never goes back, so that `git log --before` works.
        self.clock = max(self.clock, when)
        return self.out.commit(
            ref, f"{BOT} {when} +1200", f"{BOT} {self.clock} +1200", text, parent
        )

    def run(self):
        self.out = Importer(self.repo, "--force")
        self.own_files()
        baseline_done = False
        for item in self.items:
            work, day, letter = split_version(item["version"])
            if not baseline_done and day > BASELINE:
                self.end_old_law()
                baseline_done = True
            self.write(item, work, day, letter)
        self.end_old_law()  # for old law that was downloaded after the baseline commit
        self.tag_years()
        self.out.close()
        self.repo.git("pack-refs", "--all")

    def own_files(self):
        """The README and settings, which are the only files that are not law."""
        folder = files("nzleg") / "main"
        for name, source in ((".gitattributes", "gitattributes"), ("README.md", "README.md")):
            content = (folder / source).read_text().replace("{{url}}", shared["url"]).encode()
            old = self.repo.read(MAIN, name) if self.present else None
            if old == content:
                continue
            when = int(datetime.now(UTC).timestamp()) if self.present else 0
            mark = self.commit(MAIN, when, f"{'Update' if old else 'Add'} {name}\n", self.parent)
            self.out.write(f"M 100644 inline {name}\n")
            self.out.data(content)
            self.parent = f":{mark}"

    def write(self, item, work, day, letter):
        path, name = self.paths[work], work_path(work)
        first = self.by_work[work][0] == item["version"]
        sources = [("Source-Commit", self.xml[item["version"]][1]), ("Code-Commit", self.code)]
        text = message(item, work, day, letter, first, sources)
        when = timestamp(day)

        chain = f"refs/works/{name}"
        before = self.chains.get(work) or (chain if chain in self.refs else None)
        clock = self.clock
        mark = self.commit(chain, when, text, before and (before if before[0] == ":" else f"{before}^0"))
        self.clock = clock
        self.out.write(put(posixpath.basename(path), item) + "\n")
        self.chains[work] = f":{mark}"

        newest = self.by_work[work][-1] == item["version"]
        if item["ended"] and path in self.present:
            change = drop(path)
            self.present.discard(path)
        elif first or (newest and not item["ended"]) or path in self.present and not self.late(item):
            change = put(path, item)
            self.present.add(path)
        else:
            # Older than the text on main, or a note on law that has ended. The
            # commit records the version, and refs/works has its text.
            change = ""
        self.main(when, text, change)
        if first and work.startswith("act_") and ": enacted " in text.split("\n", 1)[0]:
            self.tag(f"enacted/{name}", self.parent)
        if first and item["ended"]:
            self.present.discard(path)
            self.main(when, f"{item['title']}: removed because it has ended\n", drop(path))

    def late(self, item):
        """True if main already has a newer version than this one."""
        return item["version"] not in self.expected

    def main(self, when, text, change):
        mark = self.commit(MAIN, when, text, self.parent)
        self.out.write(change + "\n")
        self.parent = f":{mark}"
        self.years.append((self.clock, self.parent))

    def end_old_law(self):
        """Removes law that ended before the baseline. The source gives no date for it."""
        gone = [
            work
            for work, versions in self.by_work.items()
            if self.paths[work] in self.present
            and split_version(versions[-1])[1] < BASELINE
            and work in self.works
            and not self.works[work]["in_force"]
        ]
        if not gone:
            return
        text = (
            f"Remove {len(gone)} works that ended before {long_date(BASELINE)}\n\n"
            "The source says these are no longer in force but doesn't say when they ended.\n"
            "Their text is still in the history before this commit.\n\n"
            f"Version-Date: {BASELINE}\n"
        )
        self.present -= {self.paths[work] for work in gone}
        self.main(timestamp(BASELINE), text, "".join(drop(self.paths[work]) for work in gone))

    def tag(self, name, target):
        if f"refs/tags/{name}" not in self.refs:
            self.out.write(f"reset refs/tags/{name}\nfrom {target}\n\n")

    def tag_years(self):
        for year in range(FIRST_YEAR_TAG, date.today().year):
            name = f"in-force/{year}-12-31"
            end = timestamp(f"{year}-12-31")
            target = [mark for when, mark in self.years if when <= end]
            if target and f"refs/tags/{name}" not in self.refs:
                self.out.write(f"tag {name}\nfrom {target[-1]}\ntagger {BOT} {end} +1200\n")
                self.out.data(f"New Zealand legislation as at 31 December {year}\n")
