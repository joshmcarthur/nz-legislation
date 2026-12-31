FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends git openssh-client \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src src
RUN uv sync --frozen --no-dev --no-editable && useradd --uid 1000 --create-home bot \
    && mkdir /data && chown bot /data
COPY job.sh /usr/local/bin/job
# GitHub's host key, as published at https://api.github.com/meta
RUN echo "github.com ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQCj7ndNxQowgcQnjshcLrqPEiiphnt+VTTvDP6mHBL9j1aNUkY4Ue1gvwnGLVlOhGeYrnZaMgRK6+PKCUXaDbC7qtbW8gIkhL7aGCsOr/C56SJMy/BCZfxd1nWzAOxSDPgVsmerOBYfNqltV9/hWCqBywINIR+5dIg6JTJ72pcEpEjcYgXkE2YEFXV1JHnsKgbLWNlhScqb2UmyRkQyytRLtL+38TGxkxCflmO+5Z8CSSNY7GidjMIZ7Q4zMjA2n1nGrlTDkzwDCsw+wqFPGQA179cnfGWOWRVruj16z6XyvxvjJwbz0wQZ75XK5tKSb7FNyeIEs4TT4jk+S4dhPeAUC5y+bDYirYgM4GC7uEnztnZyaVWQ7B381AK4Qdrwt51ZqExKbQpTUNn+EjqoTwvqNj4kqx5QUCI0ThS/YkOxJCXmPUWZbhjpCg56i+2aB6CmK2JGhn57K5mj0MNdBXA4/WnwH6XoPWJzK5Nyu2zB3nAZp+S5hpQs+p1vN1/wsjk=" \
    > /etc/ssh/ssh_known_hosts
# Only used if REMOTE is an SSH address.
ENV GIT_SSH_COMMAND="ssh -i /run/deploy_key -o IdentitiesOnly=yes -o BatchMode=yes"
ARG CODE_COMMIT
# Every law commit records this id, so don't build without it.
RUN test -n "$CODE_COMMIT"
ENV NZLEG_CODE_COMMIT=$CODE_COMMIT PATH=/app/.venv/bin:$PATH
USER bot
ENTRYPOINT ["sh", "/usr/local/bin/job"]
CMD ["update", "--recheck", "300"]
