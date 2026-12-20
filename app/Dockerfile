# ---- build stage: install dependencies into a virtualenv ----
FROM python:3.12-slim AS build
WORKDIR /app
COPY requirements.txt .
RUN python -m venv /venv && /venv/bin/pip install --no-cache-dir -r requirements.txt

# ---- runtime stage: small image, non-root user ----
FROM python:3.12-slim
RUN useradd --uid 10001 --create-home opspilot
WORKDIR /app
COPY --from=build /venv /venv
COPY opspilot ./opspilot
COPY runbooks ./runbooks
ENV PATH="/venv/bin:$PATH" RUNBOOK_DIR=/app/runbooks PYTHONUNBUFFERED=1
USER 10001
EXPOSE 8080
HEALTHCHECK CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8080/healthz')"
CMD ["uvicorn", "opspilot.main:app", "--host", "0.0.0.0", "--port", "8080"]
