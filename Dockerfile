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
RUN echo "github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl" \
    > /etc/ssh/ssh_known_hosts
# Only used if REMOTE is an SSH address.
ENV GIT_SSH_COMMAND="ssh -i /run/deploy_key -o IdentitiesOnly=yes -o BatchMode=yes"
ARG CODE_COMMIT
ENV NZLEG_CODE_COMMIT=$CODE_COMMIT PATH=/app/.venv/bin:$PATH
USER bot
ENTRYPOINT ["sh", "/usr/local/bin/job"]
CMD ["update", "--recheck", "300"]
