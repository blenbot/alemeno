FROM python:3.12-slim-trixie

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

COPY --from=ghcr.io/astral-sh/uv@sha256:2381d6aa60c326b71fd40023f921a0a3b8f91b14d5db6b90402e65a635053709 /uv /uvx /usr/local/bin/

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libc6-dev \
    libpq-dev \
    libjpeg-dev \
    zlib1g-dev \
    libssl-dev \
    libffi-dev \
    python3-venv \
    curl \
    ca-certificates \
    git \
    cmake \
    pkg-config \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*
    
ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never \
    UV_PYTHON=python3.12


RUN mkdir -p /src /opt/venv && chown -R root:root /src /opt/venv

USER root

WORKDIR /src

COPY --chown=root:root pyproject.toml uv.lock ./

RUN --mount=type=cache,target=/home/nonroot/.cache/uv \
    uv venv /opt/venv && \
    . /opt/venv/bin/activate && \
    uv pip install .
COPY --chown=root:root docker-entrypoint.sh /home/root/docker-entrypoint.sh
RUN chmod +x /home/root/docker-entrypoint.sh

ENV PATH="/opt/venv/bin:${PATH}"

ENTRYPOINT ["/home/root/docker-entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]