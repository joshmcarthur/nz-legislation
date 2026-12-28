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

The container does one update, pushes it and exits, so any scheduler can start it. These steps are for a Linux host with Docker. Run them as root, because they put the secrets in `/etc/nzleg`.

Push the repository to GitHub first. If the job finds an empty one, it starts the whole download again, which takes days.

**1. Make a deploy key.** It works for this repository only.

```bash
install -d -m 755 /etc/nzleg
ssh-keygen -t ed25519 -N '' -C nzleg -f /etc/nzleg/deploy_key
chown 1000 /etc/nzleg/deploy_key
```

Add the contents of `/etc/nzleg/deploy_key.pub` on GitHub under Settings → Deploy keys, and tick "Allow write access". The program runs as user 1000 in the container, so that user has to own the private key.

**2. Write the settings** to `/etc/nzleg/env`, and run `chmod 600` on it.

```
LEGISLATION_API_KEY=your-key
REMOTE=git@github.com:joshmcarthur/nz-legislation.git
```

**3. Build the image** from a checkout of this branch. Do this again whenever the program changes, because the job doesn't update itself.

```bash
docker build --build-arg CODE_COMMIT="$(git rev-parse HEAD)" -t nzleg .
```

**4. Run it once** and check that it ends without an error. The first run clones the repository to the `nzleg` volume, and later runs only fetch what changed.

```bash
docker run --rm --name nzleg --env-file /etc/nzleg/env -v /etc/nzleg/deploy_key:/run/deploy_key:ro -v nzleg:/data nzleg
```

**5. Run it each day** from `/etc/cron.d/nzleg`. Cron uses the host's time zone. The fixed `--name` stops a second job from starting while one is running.

```
23 5 * * * root docker run --rm --name nzleg --env-file /etc/nzleg/env -v /etc/nzleg/deploy_key:/run/deploy_key:ro -v nzleg:/data nzleg >> /var/log/nzleg.log 2>&1 && curl -fsS -o /dev/null https://monitor.example/your-check
```

The `curl` at the end is optional. It tells a monitoring service that the run worked, and the service can warn you when the requests stop. A missed day loses nothing, since the next run collects every version it missed.

In a trial with two cores, a run took under three minutes and 1.5 GB of memory. Allow a few gigabytes of disk for the volume.

You can use a token in place of the key: set `REMOTE=https://TOKEN@github.com/joshmcarthur/nz-legislation.git` and leave out the `deploy_key` mount. The token needs write access to this repository's contents and nothing else.

### If the site blocks the job

The website is behind a firewall that turns away some cloud addresses. On 29 December 2026 it challenged every request from GitHub Actions, so the job can't run there. The API accepted the same machines, but it only links to the XML on the website. Try a new host before you rely on it: `curl -sSI https://www.legislation.govt.nz/act/public/1977/61/en/2026-06-06.xml` should answer 200, not 202 or 403.

The job treats two 403 or 429 answers to the same request, five minutes apart, as a block, and a challenge page as a block straight away. The API's own 429 means the daily calls have run out, which isn't an error.

After a block the job pushes what it has on `xml`, leaves `main` and `guide` alone, and fails with exit code 75. If only some files failed, it builds and pushes as usual and then fails with the same code. Files that the site lists but doesn't have (404) don't count as failures.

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
