FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends git openssh-client \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src src
RUN uv sync --frozen --no-dev --no-editable && useradd --create-home bot \
    && mkdir /data && chown bot /data
COPY job.sh /usr/local/bin/job
ARG CODE_COMMIT
ENV NZLEG_CODE_COMMIT=$CODE_COMMIT PATH=/app/.venv/bin:$PATH
USER bot
ENTRYPOINT ["sh", "/usr/local/bin/job"]
CMD ["update", "--recheck", "300"]
