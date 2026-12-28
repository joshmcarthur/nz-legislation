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

GitHub Actions only runs schedules from the default branch, so if you use it, the workflow file has to be on `main`.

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
