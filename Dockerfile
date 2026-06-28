# ── Etapa 1: dependencias ─────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /app

# Instalar uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copiar archivos de dependencias primero (mejor cache de Docker)
COPY pyproject.toml uv.lock ./

# Instalar dependencias sin el proyecto mismo
RUN uv sync --frozen --no-install-project

# ── Etapa 2: imagen final ─────────────────────────────────────────────────────
FROM python:3.12-slim

WORKDIR /app

# Usuario no-root por seguridad (buena práctica DevSecOps)
RUN adduser --disabled-password --gecos "" appuser

# Copiar el entorno virtual desde el builder
COPY --from=builder /app/.venv /app/.venv

# Copiar el código
COPY src/ ./src/
COPY api/ ./api/

# Activar el entorno virtual
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Cambiar al usuario no-root
USER appuser

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]