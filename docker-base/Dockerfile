FROM mcr.microsoft.com/playwright/python:v1.52.0-jammy

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/core/src \
    PRICE_TRACKER_RUNTIME_DIR=/app/core/runtime \
    PRICE_TRACKER_DB_URL=sqlite:////app/core/data/price_tracker.db \
    DISPLAY=:99 \
    STREAMLIT_LOGGER_LEVEL=error \
    STREAMLIT_CLIENT_SHOW_ERROR_DETAILS=false \
    STREAMLIT_TELEMETRY_OPT_OUT=true

WORKDIR /app

RUN export DEBIAN_FRONTEND=noninteractive \
    && apt-get update \
    && apt-get install -y --no-install-recommends xvfb x11-utils x11vnc novnc \
    && rm -rf /var/lib/apt/lists/*

COPY docker-base/requirements.txt /tmp/requirements.txt
RUN python -m pip install --upgrade pip \
    && python -m pip install -r /tmp/requirements.txt

COPY docker-base/entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

COPY . /app
RUN mkdir -p /app/core/data /app/core/runtime

EXPOSE 8501

ENTRYPOINT ["/app/entrypoint.sh"]


