FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml requirements.txt .
COPY src ./src
RUN pip install --no-cache-dir setuptools==80.9.0 wheel==0.45.1 && pip install --no-cache-dir -r requirements.txt && pip install --no-cache-dir --no-deps .

COPY dashboard.py benchmark.py ./

EXPOSE 8000
CMD ["uvicorn", "src.voiceguard.api:app", "--host", "0.0.0.0", "--port", "8000"]
