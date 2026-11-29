FROM python:3.13-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /bin/

# Application working directory
WORKDIR /app

# Python runtime configuration
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH"

# Install project dependencies
COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev --no-install-project --python /usr/local/bin/python

# Copy application source code
COPY . .

# Create a non-root application user
RUN groupadd --gid 10001 appuser && \
    useradd --uid 10001 --gid 10001 --create-home appuser && \
    mkdir -p /app/data && \
    chown -R appuser:appuser /app/data

# Run application without root privileges
USER appuser

# MCP server port
EXPOSE 8001

# Default startup command
CMD ["python", "-m", "mcp_server.server"]