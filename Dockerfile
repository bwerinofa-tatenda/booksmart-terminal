FROM python:3.11-slim

WORKDIR /app

# System deps for asyncpg, lxml, scipy
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential libpq-dev libxml2-dev libxslt1-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps
COPY pyproject.toml .
RUN pip install --no-cache-dir -e ".[dev]" 2>/dev/null || true

# Copy source
COPY src/ src/
COPY alembic/ alembic/
COPY alembic.ini .
COPY skills/ skills/
COPY config/ config/

# Install the package
RUN pip install --no-cache-dir -e .

# Operational scripts, so `docker compose exec booksmart python /app/scripts/...`
# resolves. Last, and after the install, so editing one does not invalidate the
# layer above it. Local scratch under scripts/_* is excluded in .dockerignore.
COPY scripts/ scripts/

EXPOSE 8765

CMD ["python", "-m", "booksmart"]
