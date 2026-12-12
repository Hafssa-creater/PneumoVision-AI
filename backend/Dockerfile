# Image API PneumoVision AI (M3) — CPU, utilisateur non-root, aucune donnee ni poids.
# Contexte de build : racine du depot (voir docker-compose.yml).
ARG PYTHON_IMAGE=python:3.13-slim-bookworm
FROM ${PYTHON_IMAGE}

ARG SERVE_LOCK=requirements/locks/linux-api-cpu.txt
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# 1. Dependances verrouillees avec empreintes : pip ne resout rien hors du lock.
COPY ${SERVE_LOCK} /tmp/serve.lock
RUN python -m pip install --require-hashes --no-deps -r /tmp/serve.lock && rm /tmp/serve.lock

# 2. Code du service uniquement (pas de donnees, pas d'artefacts, pas d'entrainement).
COPY backend/__init__.py backend/__init__.py
COPY backend/app/ backend/app/

RUN groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app
USER 10001:10001

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4).close()"]
CMD ["python", "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-server-header"]
