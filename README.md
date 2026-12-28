# nzleg

Keeps New Zealand legislation as git history. This branch (`code`) holds the program. The law is on `main`, and its [README](src/nzleg/main/README.md) is for readers.

## How it works

| Step | Module | Result |
| --- | --- | --- |
| Fetch | `fetch.py` | Every version as raw XML on the `xml` branch. This is the only stored state. |
| Images | `images.py` | One JPEG for each image name in each law, also on `xml` |
| Render | `render.py` | Markdown, one paragraph on each line. No word is dropped. |
| History | `history.py` | `main` in date order, tags, and one short history for each law in `refs/works` |
| Guide | `guide.py` | Version pages and indexes on the `guide` branch |

## Run it

You need [uv](https://docs.astral.sh/uv/), git, and a [developer API](https://www.legislation.govt.nz/learn-more/legislation-data/developer-api/) key in `LEGISLATION_API_KEY`.

```bash
uv run python -m nzleg update --repo ../nz-legislation
```

- `fetch` only downloads, and `build` only makes `main` and `guide`. `update` does both. `images` gets only the missing images and needs no key.
- `--rebuild` makes `main` again from nothing. **All commit ids can change, so do not use it after `main` is public.**
- `--recheck 300` also looks for late versions of 300 works that were not checked for the longest time.
- `--url` sets the web address for links. The default is `https://github.com/joshmcarthur/nz-legislation`.
- `--repo` must be the repository's folder. Its checked-out files do not change. Run `git reset --hard` there after a build if `main` is checked out and has no work of yours in it.

The API allows 10,000 calls a day. If they run out, the fetch gets the newest version of each remaining law and stops. The next day's run gets the rest.

An image that the site does not have shows as `[Image: …]`, and each run looks for it again.

## The scheduled job

The container runs one time and stops. Start it from any scheduler.

```bash
docker build --build-arg CODE_COMMIT="$(git rev-parse HEAD)" -t nzleg .
```

```bash
docker run --rm -v nzleg:/data -e LEGISLATION_API_KEY -e REMOTE=https://TOKEN@github.com/joshmcarthur/nz-legislation.git nzleg
```

For example, in cron, each day at 5 am: `0 5 * * * docker run --rm …`

- `REMOTE` needs write access to this repository only. A deploy key also works: mount it and use an SSH address.
- Do not run two jobs at the same time.
- GitHub Actions runs schedules from the default branch only, so a workflow file must be on `main`.

## Test it

```bash
uv run pytest
```

To check a folder of XML files for lost words:

```bash
NZLEG_CORPUS=path/to/xml uv run pytest -k corpus
```

## Decisions

They are in git-lore: `git show refs/lore/legislation-as-git:decisions.md`.
