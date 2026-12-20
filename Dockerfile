FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HF_HUB_DISABLE_TELEMETRY=1 GRADIO_ANALYTICS_ENABLED=False \
    MODEL_DIR=/opt/model PORT=7860
WORKDIR /app
RUN useradd -m -u 1000 appuser && mkdir -p /opt/model && chown appuser:appuser /app /opt/model
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY download_model.py .
RUN python download_model.py && chown -R appuser:appuser /opt/model
COPY app.py logic.py smoke_test.py ./
COPY tests/ tests/
ENV HF_HUB_OFFLINE=1
USER appuser
EXPOSE 7860
HEALTHCHECK --interval=30s --timeout=5s --start-period=90s \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '7860') + '/', timeout=4)"
CMD ["python", "app.py"]
