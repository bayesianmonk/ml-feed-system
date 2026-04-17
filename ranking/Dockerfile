FROM python:3.10-slim
WORKDIR /app
RUN pip install fastapi uvicorn --no-cache-dir
COPY . .
EXPOSE 8002
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]