# nzleg

Keeps New Zealand legislation as git history. This branch (`code`) holds the program. The law itself is on `main`, along with a [README for readers](src/nzleg/main/README.md).

## How it works

| Step | Module | Result |
| --- | --- | --- |
| Fetch | `fetch.py` | Every version as raw XML on the `xml` branch, which is the only stored state |
| Images | `images.py` | One JPEG for each image name in each law, also on `xml` |
| Render | `render.py` | Markdown with one paragraph per line and every word kept |
| History | `history.py` | `main` in date order, the tags, and a short history for each law in `refs/works` |
| Guide | `guide.py` | Version pages and indexes on the `guide` branch |

## Run it

You need [uv](https://docs.astral.sh/uv/), git, and a [developer API](https://www.legislation.govt.nz/learn-more/legislation-data/developer-api/) key in `LEGISLATION_API_KEY`.

```bash
uv run python -m nzleg update --repo ../nz-legislation
```

`update` runs `fetch`, which downloads the XML and images, and then `build`, which makes `main` and `guide` from them. You can also run either one alone. `images` downloads only the missing images and doesn't need a key.

| Option | Effect |
| --- | --- |
| `--repo` | The repository's folder. Its checked-out files don't change, so if `main` is checked out there, run `git reset --hard` after a build (this discards any uncommitted work in it). |
| `--url` | The web address used in links. The default is `https://github.com/joshmcarthur/nz-legislation`. |
| `--recheck 300` | Also looks for late versions of the 300 works that have gone longest without a check |
| `--rebuild` | Makes `main` again from nothing. Every commit id can change, so don't use it once `main` is public. |

The API allows 10,000 calls a day. If they run out, the fetch gets the newest version of each remaining law and stops, and the next day's run picks up the rest.

If the site doesn't have an image, the text shows `[Image: …]` in its place. Each run tries again.

## The scheduled job

The container does one update and exits, so any scheduler can start it.

```bash
docker build --build-arg CODE_COMMIT="$(git rev-parse HEAD)" -t nzleg .
```

```bash
docker run --rm -v nzleg:/data -e LEGISLATION_API_KEY -e REMOTE=https://TOKEN@github.com/joshmcarthur/nz-legislation.git nzleg
```

In cron, a daily run at 5 am looks like `0 5 * * * docker run --rm …`.

`REMOTE` needs write access to this repository only. A deploy key works too, if you mount it and use an SSH address. Don't let two jobs run at once.

### On GitHub Actions

GitHub only runs schedules from the default branch, so the build puts [`update.yml`](src/nzleg/main/update.yml) on `main`. It runs this container at 5:23 am New Zealand time each day, and you can also start it from the Actions tab. It needs two repository secrets:

| Secret | Value |
| --- | --- |
| `LEGISLATION_API_KEY` | The developer API key |
| `HEARTBEAT_URL` | Optional. An address from a monitoring service, which gets a request after each run that works. |

GitHub turns off schedules in a public repository after 60 days without activity, and a schedule that has stopped can't report that itself. The monitor can, because the requests stop. A pause loses nothing, since the next run collects every version it missed.

The build only adds `update.yml` if `main` doesn't have one, because GitHub refuses a push from a workflow that changes a workflow. To change it later, commit to `main` yourself and copy the change here.

### If the site blocks the job

The website and the API are behind a firewall, and cloud addresses such as GitHub's are more likely to be blocked. The job treats two 403 or 429 answers to the same request, five minutes apart, as a block, and a challenge page as a block straight away. The API's own 429 means the daily calls have run out, which isn't an error.

After a block the job pushes what it has on `xml`, leaves `main` and `guide` alone, and fails with exit code 75. If only some files failed, it builds and pushes as usual and then fails with the same code. Files that the site lists but doesn't have (404) don't count as failures.

If GitHub stays blocked, run the same container somewhere else. It still pushes here.

## Test it

```bash
uv run pytest
```

To check a folder of XML files for lost words:

```bash
NZLEG_CORPUS=path/to/xml uv run pytest -k corpus
```

## Decisions

The reasons behind the design are in git-lore: `git show refs/lore/legislation-as-git:decisions.md`.
