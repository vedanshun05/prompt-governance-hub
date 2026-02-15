FROM python:3.11-slim

WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY app/ ./app/

# Install dependencies
RUN pip install --no-cache-dir mcp fastmcp
RUN pip install --no-cache-dir -e .

# Expose SSE port
EXPOSE 8000

# Run in SSE mode
CMD ["python", "app/main.py", "--sse"]
