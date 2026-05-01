FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DEFAULT_TIMEOUT=100

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir \
    --default-timeout=100 \
    --retries 3 \
    -i https://pypi.org/simple/ \
    -r requirements.txt

COPY . .

RUN mkdir -p /app/results

# Create a non-root user for running the app
RUN groupadd -r app && useradd -r -g app -d /app -s /sbin/nologin app || true
RUN chown -R app:app /app

EXPOSE 8501

USER app

CMD ["sh", "-c", "streamlit run app.py --server.port=8501 --server.address=0.0.0.0"]
