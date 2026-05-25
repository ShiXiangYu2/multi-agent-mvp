# backend/Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system deps (gcc/g++ needed for building some RAG native extensions)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency metadata
COPY pyproject.toml .

# Install core runtime deps (no RAG — too large for some networks)
# RAG extras (chromadb, sentence-transformers, rank-bm25) can be added
# via: pip install -e ".[rag]" or using --build-arg INSTALL_RAG=1
ARG INSTALL_RAG=0
RUN pip install --no-cache-dir -e "." \
    && if [ "$INSTALL_RAG" = "1" ]; then pip install --no-cache-dir -e ".[rag]"; fi

# Copy application code
COPY src/ src/

# Expose backend port
EXPOSE 8000

# Start uvicorn
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
