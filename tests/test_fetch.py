import json
import urllib.error
import urllib.request
from email.message import Message
from io import BytesIO

import pytest

from nzleg import fetch
from nzleg.repo import Repo

WORK = "act_public_2020_5"
VERSION = f"{WORK}_en_2020-11-01"


class Reply(BytesIO):
    def __init__(self, body, **headers):
        super().__init__(body)
        self.headers = headers


@pytest.fixture
def site(monkeypatch):
    """Answers with `site["xml"]`, or raises it. Time passes at once."""
    clock, site = [0.0], {"asked": 0, "clock": lambda: clock[0]}
    monkeypatch.setattr(fetch.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(fetch.time, "sleep", lambda s: clock.__setitem__(0, clock[0] + s))
    monkeypatch.setattr(fetch, "WORKERS", 1)

    def urlopen(request, timeout):
        url = request.full_url
        if url.startswith(fetch.API):
            if "/versions" in url:
                results = [{"version_id": VERSION}]
            elif "type=act" in url:
                latest = {"version_id": VERSION, "title": "Change Act 2020"}
                results = [
                    {"work_id": WORK, "latest_matching_version": latest, "legislation_status": "in_force"}
                ]
            else:
                results = []
            return Reply(json.dumps({"results": results, "total": len(results)}).encode())
        site["asked"] += 1
        if isinstance(site["xml"], int):
            raise urllib.error.HTTPError(url, site["xml"], "no", Message(), None)
        return site["xml"]

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    return site


@pytest.fixture
def run(site, tmp_path):
    repo = Repo(tmp_path)
    repo.git("init", "-q")
    return repo, fetch.Fetch(fetch.Client("key"), repo).run


def test_a_block_stops_the_run_after_one_wait(site, run):
    site["xml"] = 403
    with pytest.raises(fetch.Blocked, match="403"):
        run[1]()
    assert site["asked"] == 2
    assert 310 <= site["clock"]() < 400


@pytest.mark.parametrize(
    ("answer", "failures", "saved"),
    [
        (Reply(b"<act/>"), 0, True),
        (Reply(b"<html><body>Are you a robot?</body></html>"), 1, False),
        (404, 0, False),  # the source has a few of these, and they never go away
    ],
)
def test_only_legislation_is_saved(site, run, answer, failures, saved):
    site["xml"] = answer
    repo, start = run
    assert start() == failures
    assert (VERSION in repo.xml_versions()) == saved


def test_a_firewall_challenge_is_a_block(site, run):
    site["xml"] = Reply(b"", **{fetch.CHALLENGE: "challenge"})
    with pytest.raises(fetch.Blocked, match="challenge"):
        run[1]()
    assert site["asked"] == 1
