FROM mcr.microsoft.com/playwright/python:v1.52.0-jammy

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/core/src \
    PRICE_TRACKER_RUNTIME_DIR=/app/core/runtime \
    PRICE_TRACKER_DB_URL=sqlite:////app/core/data/price_tracker.db \
    DISPLAY=:99

WORKDIR /app

RUN apt-get update && apt-get install -y xvfb x11-utils && rm -rf /var/lib/apt/lists/*

COPY docker-base/requirements.txt /tmp/requirements.txt
RUN python -m pip install --upgrade pip \
    && python -m pip install -r /tmp/requirements.txt

COPY . /app
RUN mkdir -p /app/core/data /app/core/runtime

EXPOSE 8501

CMD ["xvfb-run", "-a", "streamlit", "run", "core/src/price_tracker/app.py", "--server.port=8501", "--server.address=0.0.0.0"]


