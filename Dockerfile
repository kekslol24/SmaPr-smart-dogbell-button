FROM python:3.11-slim-bullseye

ENV PYTHONUNBUFFERED=1

RUN groupadd -r app && \
    useradd --no-log-init -r -g app app

COPY requirements.txt .
RUN pip install --root-user-action=ignore --no-cache-dir -r requirements.txt && \
    rm requirements.txt

COPY mock_signal.py /app/mock_signal.py

RUN chown -R app:app /app && \
    chmod -R 775 /app

USER app
WORKDIR /app

CMD ["python", "mock_signal.py"]
