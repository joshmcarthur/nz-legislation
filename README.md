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

`compose.yml` runs the job on a host with Docker Compose. Its one container does an update as soon as it starts and then every day at 05:23 New Zealand time, so the host doesn't need cron. Each update fetches what's new, builds it and pushes it.

Push the repository to GitHub before you start. If the job finds an empty one, it begins the whole download again, which takes days.

1. Clone this branch.

   ```bash
   git clone -b code --single-branch https://github.com/joshmcarthur/nz-legislation.git nzleg
   cd nzleg
   ```

2. Make a deploy key, which gives access to this repository only.

   ```bash
   ssh-keygen -t ecdsa -b 384 -N '' -C nzleg -f deploy_key
   ```

   On GitHub, add the contents of `deploy_key.pub` under Settings → Deploy keys and tick "Allow write access". The program runs as user 1000 in the container, and SSH needs that user to own the private key. If `id -u` gives you another number, run `sudo chown 1000 deploy_key`.

3. Put these settings in a file called `.env`, then run `chmod 600 .env`.

   ```
   LEGISLATION_API_KEY=your-key
   REMOTE=git@github.com:joshmcarthur/nz-legislation.git
   ```

4. Build it and start it.

   ```bash
   CODE_COMMIT=$(git rev-parse HEAD) docker compose up -d --build
   ```

5. Follow the first run with `docker compose logs -f`. It clones the repository to a volume (allow a few gigabytes), and later runs only fetch what changed. It worked if you see `exit 0` and the time of the next run.

The job doesn't update itself. When the program changes, run `git pull` and then step 4 again.

A run that fails is in the logs with its exit code, and the container tries again the next day. Restarting the container also starts a run, which does no harm. You don't lose anything if the host is off for a few days, because the next run collects every version it missed.

In a trial with four cores, the first run took nine minutes and used up to 2.3 GB of memory. Most of that time goes on listing the laws from the API, which every run has to do.

If you'd rather use a token than a deploy key, set `REMOTE=https://TOKEN@github.com/joshmcarthur/nz-legislation.git` and take both `secrets` parts out of `compose.yml`. Give the token write access to this repository's contents and nothing else.

### If the site blocks the job

The website is behind a firewall that turns away some cloud addresses. On 29 December 2026 it challenged every request from GitHub Actions, so the job can't run there. The API did accept the same machines, but it only links to the XML on the website. Before you rely on a new host, run this on it:

```bash
curl -sSI https://www.legislation.govt.nz/act/public/1977/61/en/2026-06-06.xml
```

The answer should be 200. A 202 or 403 means that the firewall has blocked the host.

The job counts itself as blocked if it gets a challenge page, or if the same request is refused twice (403 or 429), five minutes apart. A 429 from the API is different: it means the day's calls have run out, which isn't an error.

When it's blocked, the job pushes what it has on `xml`, leaves `main` and `guide` alone, and fails with exit code 75. If only some files failed, it builds and pushes as usual before it fails with the same code. Files that the site lists but doesn't have (404) don't count as failures.

## Test it

```bash
uv run pytest
```

To check a folder of XML files for lost words:

```bash
NZLEG_CORPUS=path/to/xml uv run pytest -k corpus
```

## Licence

The program has an [MIT licence](LICENSE). The legislation itself has no copyright.
