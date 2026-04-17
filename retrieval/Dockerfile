FROM python:3.10-slim
WORKDIR /app
RUN pip install fastapi uvicorn qdrant-client sentence-transformers torch --no-cache-dir
COPY . .
EXPOSE 8001
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]