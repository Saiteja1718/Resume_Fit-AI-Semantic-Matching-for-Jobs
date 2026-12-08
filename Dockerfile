FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    RESUME_FIT_EMBEDDING_BACKEND=onnx \
    FASTEMBED_CACHE_PATH=/opt/models \
    RESUME_FIT_STORAGE_DIR=/tmp/resume-fit \
    TOKENIZERS_PARALLELISM=false \
    OMP_NUM_THREADS=1

RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements-cloud.txt ./
RUN pip install --no-cache-dir -r requirements-cloud.txt
# Bake the model into the image so first-use matching needs no download.
RUN python -c "from fastembed import TextEmbedding; list(TextEmbedding(model_name='sentence-transformers/all-MiniLM-L6-v2', threads=1, providers=['CPUExecutionProvider']).embed(['warmup']))"
COPY backend/*.py ./backend/
WORKDIR /app/backend
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
