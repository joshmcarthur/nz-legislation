import json
import subprocess

import pytest

from nzleg import history
from nzleg.guide import Guide
from nzleg.images import fetch_images
from nzleg.repo import Blobs, Importer, Repo

URL = "https://example.test/law"
NOW = "t <t@example.invalid> 1 +0000"
CRIMES = "act_public_1961_43"
AMENDS = "act_public_2020_5"


def xml(version, title, text, ended="", notes=""):
    year = version.split("_")[2]
    return f"""<act id="ROOT{year}" date.assent="{year}-11-01" date.terminated="{ended}"
      terminated="{'repealed' if ended else ''}"><cover><title>{title}</title></cover><body>
      <prov id="P{year}"><label>1</label><heading>One</heading><prov.body><subprov><label/>
      <para><text>{text}</text></para></subprov></prov.body><notes><history>{notes}</history></notes>
      </prov></body></act>"""


def note(key, day, title="Change Act 2020"):
    return f"""<history-note id="{key}">Section 1: <amending-operation>amended</amending-operation>,
      on <amendment-date>{day}</amendment-date>, by <amending-provision href="P{title[-4:]}">section 1
      </amending-provision> of the <amending-leg>{title}</amending-leg> ({title[-4:]} No 5).</history-note>"""


VERSIONS = {
    f"{CRIMES}_en_1961-11-01": ("Crimes Act 1961", "old"),
    f"{CRIMES}_en_2007-09-03": ("Crimes Act 1961", "base", "", note("N1", "1 May 1990", "Old Act 1990")),
    # The old note has a new id here. It must not count as a change.
    f"{CRIMES}_en_2020-11-01": (
        "Crimes Act 1961", "new", "",
        note("N9", "1 May 1990", "Old Act 1990") + note("N2", "1 November 2020"),
    ),
    f"{AMENDS}_en_2020-11-01": ("Change Act 2020", "amends"),
    f"{AMENDS}_en_2021-03-01": ("Change Act 2020", "amends", "2021-03-01"),
    "act_public_1950_9_en_1950-11-01": ("Dead Act 1950", "dead"),
}


def add(repo, versions):
    importer = Importer(repo)
    start = repo.tip("refs/heads/xml")
    for version in versions:
        importer.commit("refs/heads/xml", NOW, NOW, version + "\n", start)
        start = None
        importer.write(f"M 100644 inline {version.split('_en_')[0].replace('_', '/')}.xml\n")
        importer.data(xml(version, *VERSIONS[version]))
    works = [
        {"work_id": work, "in_force": "1950" not in work, "status": "in_force", "agencies": ["Justice"]}
        for work in sorted({version.split("_en_")[0] for version in VERSIONS})
    ]
    importer.commit("refs/heads/xml", NOW, NOW, "works\n")
    importer.write("M 100644 inline works.jsonl\n")
    importer.data("\n".join(map(json.dumps, works)) + "\n")
    importer.close()


@pytest.fixture
def repo(tmp_path):
    subprocess.run(["git", "init", "-q", "-b", "main", tmp_path], check=True)
    return Repo(tmp_path)


def log(repo, form="%ad %s"):
    out = repo.git("log", "--reverse", "--date=short", f"--format={form}", "main").decode()
    return [line for line in out.splitlines() if line]


def names(repo):
    return repo.git("ls-tree", "-r", "--name-only", "main").decode().split()


def test_history_is_in_date_order_and_main_holds_the_law_in_force(repo):
    add(repo, VERSIONS)
    history.build(repo, URL)
    assert log(repo) == [
        "1970-01-01 Add .gitattributes",
        "1970-01-01 Add README.md",
        "1970-01-01 Dead Act 1950: enacted 1 November 1950",
        "1970-01-01 Crimes Act 1961: enacted 1 November 1961",
        "2007-09-03 Crimes Act 1961: as at 3 September 2007",
        "2007-09-03 Remove 1 works that ended before 3 September 2007",
        "2020-11-01 Change Act 2020: enacted 1 November 2020",
        "2020-11-01 Crimes Act 1961: as at 1 November 2020",
        "2021-03-01 Change Act 2020: repealed 1 March 2021",
    ]
    assert names(repo) == [".gitattributes", "README.md", "act/public/1961/43-crimes-act-1961.md"]
    changed = "%(trailers:key=Amended-By,valueonly)"
    assert log(repo, changed) == ["Old Act 1990", "act/public/2020/5 Change Act 2020"]
    repo.git("fsck", "--strict")


def test_a_rebuild_gives_the_same_commits(repo):
    add(repo, VERSIONS)
    history.build(repo, URL)
    first = repo.git("for-each-ref", "refs/heads/main", "refs/tags", "refs/works")
    history.build(repo, URL, rebuild=True)
    assert repo.git("for-each-ref", "refs/heads/main", "refs/tags", "refs/works") == first


def test_a_version_with_the_same_xml_as_the_one_before_is_kept(repo, monkeypatch):
    again = f"{CRIMES}_en_2020-11-01B"
    monkeypatch.setitem(VERSIONS, again, VERSIONS[f"{CRIMES}_en_2020-11-01"])
    add(repo, sorted(VERSIONS))
    assert set(repo.xml_versions()) == set(VERSIONS)
    history.build(repo, URL)
    assert "2020-11-01 Crimes Act 1961: as at 1 November 2020 (version B)" in log(repo)


def test_version_a_is_the_text_as_enacted_so_it_comes_first(repo, monkeypatch):
    monkeypatch.setitem(VERSIONS, f"{CRIMES}_en_1961-11-01A", ("Crimes Bill 1961", "enacted"))
    for version in (f"{CRIMES}_en_2007-09-03", f"{CRIMES}_en_2020-11-01"):
        monkeypatch.delitem(VERSIONS, version)
    add(repo, sorted(VERSIONS))
    history.build(repo, URL)
    path = "act/public/1961/43-crimes-bill-1961.md"  # named after its first title
    assert b"old" in repo.read("main", path)
    assert b"enacted" in repo.read("refs/tags/enacted/act/public/1961/43", path)
    assert Guide(repo, URL).titles["act/public/1961/43"] == "Crimes Act 1961"


def test_a_link_to_law_that_has_ended_goes_to_its_guide_page(repo, monkeypatch):
    text = "<extref href='P1950'>dead</extref> and <extref href='P1961'>live</extref>"
    monkeypatch.setitem(VERSIONS, f"{AMENDS}_en_2020-11-01", ("Change Act 2020", text))
    monkeypatch.delitem(VERSIONS, f"{AMENDS}_en_2021-03-01")
    add(repo, VERSIONS)
    history.build(repo, URL)
    page = repo.read("main", "act/public/2020/5-change-act-2020.md").decode()
    assert f"[dead]({URL}/blob/guide/act/public/1950/9-dead-act-1950.md)" in page
    assert "[live](../1961/43-crimes-act-1961.md#P1961)" in page


def test_new_and_late_versions_are_added_on_top(repo):
    late = f"{CRIMES}_en_2007-09-03"
    newest = f"{AMENDS}_en_2021-03-01"
    add(repo, [version for version in VERSIONS if version not in (late, newest)])
    history.build(repo, URL)
    published = repo.tip("main")
    add(repo, [late, newest])
    history.build(repo, URL)
    repo.git("merge-base", "--is-ancestor", published, "main")
    # The late text is recorded with its true date, but does not replace the newer text.
    assert "2007-09-03 Crimes Act 1961: as at 3 September 2007" in log(repo)
    assert b"new" in repo.read("main", "act/public/1961/43-crimes-act-1961.md")
    assert "act/public/2020/5-change-act-2020.md" not in names(repo)
    times = [int(when) for when in log(repo, "%ct")]
    assert times == sorted(times)
    assert history.build(repo, URL) == 0


def test_a_reader_ends_its_git_process(repo):
    blobs = Blobs(repo)
    process = blobs.process
    del blobs
    # A build starts hundreds. Left open, they used all the memory of a small computer.
    assert process.returncode is not None


class Site:
    """Has the JPEG of the newest version only, under the upper-case ending."""

    def __init__(self):
        self.asked = []

    def get(self, url, final=()):
        self.asked.append(url)
        if url.endswith("/2007-09-03/images/Map%281%29.JPG"):
            return b"\xff\xd8\xff map", {}
        raise OSError("HTTP 500")


def test_images_are_beside_the_law_while_it_uses_them(repo, monkeypatch):
    picture = "map <graphic fileref='images/Map(1).svg'/>"
    for day in ("1961-11-01", "2007-09-03"):
        version = f"{CRIMES}_en_{day}"
        old = VERSIONS[version]
        monkeypatch.setitem(VERSIONS, version, (old[0], picture + day, *old[2:]))
    add(repo, VERSIONS)
    site = Site()
    assert fetch_images(repo, site) == 1
    asked = len(site.asked)
    assert fetch_images(repo, site) == 0 and len(site.asked) == asked
    history.build(repo, URL)

    page, image = "act/public/1961/43-crimes-act-1961.md", "act/public/1961/43-crimes-act-1961/map(1).jpg"
    added = repo.git("log", "--format=", "--name-status", "main", "--", image).decode().split()
    assert added == ["D", image, "A", image]
    assert names(repo) == [".gitattributes", "README.md", page]  # the 2020 version has no image
    first = repo.git("rev-list", "--max-parents=0", "refs/works/act/public/1961/43").decode().strip()
    assert repo.read(first, "43-crimes-act-1961/map(1).jpg") == b"\xff\xd8\xff map"
    assert b"](43-crimes-act-1961/map%281%29.jpg)" in repo.read(first, "43-crimes-act-1961.md")
    # An image is not a law: the next build must not take its folder for one.
    assert sorted(history.paths_on_main(repo)) == ["act/public/1950/9", "act/public/1961/43", "act/public/2020/5"]
    repo.git("fsck", "--strict")


def test_guide_links_versions_to_their_commits(repo, monkeypatch):
    newest = f"{CRIMES}_en_2020-11-01"
    title, text, *rest = VERSIONS[newest]
    picture = "<graphic fileref='images/x.svg'/>"
    monkeypatch.setitem(VERSIONS, newest, (title, text + picture, *rest))
    add(repo, VERSIONS)
    monkeypatch.setattr(Site, "get", lambda *_, **__: (b"\xff\xd8\xff", {}))
    fetch_images(repo, Site())
    history.build(repo, URL)
    Guide(repo, URL).run()
    assert "3 works, 6 versions, 1 work on `main`" in repo.read("guide", "README.md").decode()
    page = repo.read("guide", "act/public/1961/43-crimes-act-1961.md").decode()
    newest = repo.git("log", "-1", "--format=%H", "main", "--", "act/public/1961").decode().strip()
    assert f"[changes]({URL}/commit/{newest})" in page
    assert "[Change Act 2020](../../../act/public/2020/5-change-act-2020.md)" in page
    assert "There is no text between 1 November 1961 and 3 September 2007" in page
    effects = repo.read("guide", "act/public/2020/5-change-act-2020.md").decode()
    assert "## What this law changed (1)" in effects
