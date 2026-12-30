"""Builds `guide`: pages that help a reader move between works and versions.

They're on their own branch because they contain commit ids of `main`.
"""

import re
import time
import unicodedata
from collections import defaultdict
from urllib.parse import quote

from .fetch import BASELINE, BOT, SITE, read_works
from .history import MAIN, long_date, paths_on_main, slug, version_order
from .repo import Importer

GUIDE = "refs/heads/guide"
KEYS = ("Work", "Title", "Version-Date", "Version-Id", "Ended", "Number")
KINDS = {
    "act/public": "Public Acts",
    "act/private": "Private Acts",
    "act/local": "Local Acts",
    "act/imperial": "Imperial Acts",
    "act/provincial": "Provincial Acts",
    "secondary-legislation/pco-drafted": "Regulations and other secondary legislation",
}


def read_log(repo, *refs):
    """One dict for each version commit, oldest first."""
    fields = [f"%(trailers:key={key},valueonly,separator=%x1e)" for key in (*KEYS, "Amended-By")]
    form = "%x00" + "%x1f".join(["%H", "%P", "%s", *fields])
    log = repo.git("log", "--reverse", "--topo-order", f"--format={form}", *refs).decode()
    commits = []
    for entry in log.split("\0")[1:]:
        commit, parent, subject, *values, amended_by = entry.rstrip("\n").split("\x1f")
        item = dict(zip(KEYS, values), commit=commit, parent=parent, subject=subject)
        item["Amended-By"] = [value for value in amended_by.split("\x1e") if value]
        if item["Version-Id"]:
            commits.append(item)
    return commits


def cell(text):
    return text.replace("|", "\\|")


def plural(count, noun):
    return f"{count:,} {noun}{'' if count == 1 else 's'}"


class Guide:
    def __init__(self, repo, url):
        self.repo, self.url = repo, url
        self.works = {w["work_id"].replace("_", "/"): w for w in read_works(repo).values()}
        self.paths = paths_on_main(repo)
        self.live = set(repo.git("ls-tree", "-r", "--name-only", MAIN).decode().splitlines())
        self.versions = defaultdict(list)
        self.effects = defaultdict(list)
        self.log = read_log(repo, MAIN)
        self.order = {item["commit"]: i for i, item in enumerate(self.log)}
        for item in self.log:
            self.versions[item["Work"]].append(item)
            for by in item["Amended-By"]:
                self.effects[by.split(" ")[0]].append(item)
        self.short = {i["Version-Id"]: i["commit"] for i in read_log(repo, "--glob=refs/works/*")}
        self.titles = {}
        for work, versions in self.versions.items():
            versions.sort(key=lambda item: version_order(item["Version-Id"]))
            self.titles[work] = versions[-1]["Title"]
        self.pages = {}

    def link(self, work, depth):
        """A link to a work's version page, from a page `depth` folders down."""
        return f"[{cell(self.titles[work])}]({'../' * depth}{self.paths[work]})"

    def changed_by(self, item, depth):
        names = []
        for by in item["Amended-By"]:
            work, _, title = by.partition(" ")
            names.append(self.link(work, depth) if work in self.titles else cell(by))
        extra = len(names) - 5
        return "<br>".join(names[:5]) + (f"<br>and {extra} more" if extra > 0 else "")

    def work_page(self, work):
        versions, path = self.versions[work], self.paths[work]
        latest, live = versions[-1], path in self.live
        depth = path.count("/")
        meta = self.works.get(work, {})
        state = "On `main`" if live else "Not on `main`"
        if latest["Ended"]:
            state = f"Ended on {long_date(latest['Ended'])}. {state}"
        elif meta.get("status"):
            state = f"{meta['status'].replace('_', ' ').capitalize()}. {state}"
        main = f"{self.url}/blob/main/{path}"
        last_text = f"{self.url}/blob/{self.short[latest['Version-Id']]}/{path.split('/')[-1]}"
        out = [
            f"# {latest['Title']}",
            " · ".join(
                [
                    f"[Read the {'current' if live else 'last'} text]({main if live else last_text})",
                    f"[History]({self.url}/commits/main/{path})",
                    *([f"[Blame]({self.url}/blame/main/{path})"] if live else []),
                    f"[Official version]({SITE}{work}/en/latest/)",
                    f"[All legislation]({'../' * depth}README.md)",
                ]
            ),
            f"**{latest['Number']}** · {state}"
            + (f" · {', '.join(meta['agencies'])}" if meta.get("agencies") else ""),
            f"## {plural(len(versions), 'version')}",
        ]
        if len(versions) > 1 and versions[0]["Version-Date"] < BASELINE <= versions[1]["Version-Date"]:
            out.append(
                f"> There is no text between {long_date(versions[0]['Version-Date'])} and "
                f"{long_date(versions[1]['Version-Date'])}, so the changes made in that time show up as one."
            )
        rows = ["| Version | Changed by | Read | What changed | Compare with latest |"]
        rows.append("| --- | --- | --- | --- | --- |")
        for i, item in reversed(list(enumerate(versions))):
            letter = item["Version-Id"][-1] if item["Version-Id"][-1].isalpha() else ""
            short = self.short[item["Version-Id"]]
            text = f"{self.url}/blob/{item['commit']}/{path}"
            if item["Ended"] or i + 1 < len(versions) and self.order[versions[i + 1]["commit"]] < self.order[item["commit"]]:
                text = f"{self.url}/blob/{short}/{path.split('/')[-1]}"  # not on main
            compare = f"[compare]({self.url}/compare/{short}..{self.short[latest['Version-Id']]})"
            rows.append(
                f"| {long_date(item['Version-Date'])}{' ' + letter if letter else ''}"
                f" | {self.changed_by(item, depth)}"
                f" | [text]({text})"
                f" | {f'[changes]({self.url}/commit/{item['commit']})' if i else 'first version'}"
                f" | {compare if item is not latest else ''} |"
            )
        out.append("\n".join(rows))
        effects = self.effects.get(work)
        if effects:
            out.append(f"## What this law changed ({len(effects):,})")
            lines = [
                f"- {long_date(item['Version-Date'])}: {self.link(item['Work'], depth)}"
                f" ([changes]({self.url}/commit/{item['commit']}))"
                for item in effects[:1000]
            ]
            out.append("\n".join(lines))
            if len(effects) > 1000:
                out.append(f"Only the first 1,000 of {len(effects):,} are listed.")
        self.pages[path] = "\n\n".join(out) + "\n"

    def listing(self, name, title, works, depth):
        rows = ["| Title | Number | Versions | Latest | On main |", "| --- | --- | --- | --- | --- |"]
        for work in works:
            last = self.versions[work][-1]
            rows.append(
                f"| {self.link(work, depth)} | {last['Number']} | {len(self.versions[work])}"
                f" | {last['Version-Date']} | {'yes' if self.paths[work] in self.live else ''} |"
            )
        up = f"[All legislation]({'../' * depth}README.md)"
        self.pages[name] = f"# {title}\n\n{up}\n\n" + "\n".join(rows) + "\n"

    def indexes(self):
        groups = {"title": defaultdict(list), "year": defaultdict(list), "agency": defaultdict(list)}

        def plain_title(work):
            text = unicodedata.normalize("NFKD", self.titles[work])
            return "".join(c for c in text if not unicodedata.combining(c)).casefold(), work

        for work in sorted(self.titles, key=plain_title):
            first = plain_title(work)[0][:1]
            groups["title"][first if first.isascii() and first.isalpha() else "0-9"].append(work)
            kind, subtype, year, _ = work.split("/")
            groups["year"][f"{kind}/{subtype}", year].append(work)
            for agency in self.works.get(work, {}).get("agencies", []):
                groups["agency"][agency].append(work)

        out = [
            "# Guide to New Zealand legislation in git",
            f"[How to use this repository]({self.url}#readme) · A program writes this branch, so don't edit it by hand.",
            f"{plural(len(self.titles), 'work')}, {plural(len(self.log), 'version')}, "
            f"{plural(sum(self.paths[work] in self.live for work in self.titles), 'work')} on `main`. "
            f"Newest version: {long_date(max(i['Version-Date'] for i in self.log))}.",
            "## By title",
        ]
        letters = []
        for letter, works in sorted(groups["title"].items()):
            self.listing(f"by-title/{letter}.md", f"Titles: {letter.upper()}", works, 1)
            letters.append(f"[{letter.upper()}](by-title/{letter}.md)")
        out += [" · ".join(letters), "## By year"]
        for kind, name in KINDS.items():
            years = []
            for (this, year), works in sorted(groups["year"].items()):
                if this == kind:
                    works.sort(key=lambda w: (int(re.match(r"\d*", w.split("/")[3])[0] or 0), w))
                    page = f"by-year/{kind.replace('/', '-')}/{year}.md"
                    self.listing(page, f"{name}: {year}", works, 2)
                    years.append(f"[{year}]({page})")
            if years:
                out.append(f"**{name}**\n\n{' · '.join(years)}")
        out.append("## By date of change")
        months = defaultdict(list)
        for item in self.log:
            months[item["Version-Date"][:7]].append(item)
        by_year = defaultdict(list)
        for month, items in sorted(months.items()):
            if month < BASELINE[:7]:
                continue
            lines = [
                f"| {i['Version-Date']} | [{cell(i['subject'])}]({self.url}/commit/{i['commit']})"
                f" | {self.changed_by(i, 1)} |"
                for i in items
            ]
            self.pages[f"changes/{month}.md"] = (
                f"# Changes in {month}\n\n[All legislation](../README.md)\n\n"
                "| Date | Change | Changed by |\n| --- | --- | --- |\n" + "\n".join(lines) + "\n"
            )
            by_year[month[:4]].append(f"[{month[5:]}](changes/{month}.md)")
        out.append("\n".join(f"- {y}: {' · '.join(m)}" for y, m in sorted(by_year.items(), reverse=True)))
        out.append("## By agency")
        lines = []
        for agency, works in sorted(groups["agency"].items()):
            name = f"by-agency/{slug(agency)}.md"
            self.listing(name, agency, works, 1)
            lines.append(f"- [{agency}]({quote(name)}) ({len(works):,})")
        out.append("\n".join(lines))
        self.pages["README.md"] = "\n\n".join(out) + "\n"

    def run(self):
        for work in self.titles:
            self.work_page(work)
        self.indexes()
        before = self.repo.tip(GUIDE)
        importer = Importer(self.repo)
        now = f"{BOT} {int(time.time())} +0000"
        mark = importer.commit(GUIDE, now, now, "Update the guide\n", before)
        importer.write("deleteall\n")
        for name, page in self.pages.items():
            importer.write(f"M 100644 inline {name}\n")
            importer.data(page)
        importer.write("\n")
        importer.close()
        if before and self.repo.git("rev-parse", f"{before}^{{tree}}") == self.repo.git(
            "rev-parse", f"{GUIDE}^{{tree}}"
        ):
            self.repo.git("update-ref", GUIDE, before)
        return len(self.pages)
