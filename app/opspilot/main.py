"""HTTP API. Alertmanager posts alerts to /webhook/alertmanager; humans can POST /diagnose."""
import logging

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel

from .agent import IncidentAgent
from .metrics import ALERTS_RECEIVED

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
app = FastAPI(title="OpsPilot", version="0.1.0")
agent = IncidentAgent()


class Alert(BaseModel):
    alertname: str
    namespace: str = "default"
    pod: str | None = None
    severity: str = "warning"
    description: str = ""


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/diagnose")
def diagnose(alert: Alert) -> dict:
    ALERTS_RECEIVED.labels(alertname=alert.alertname).inc()
    return agent.diagnose(alert.model_dump())


@app.post("/webhook/alertmanager")
def alertmanager(payload: dict) -> dict:
    """Alertmanager webhook format: {"alerts": [{"labels": {...}, "annotations": {...}}]}"""
    results = []
    for a in payload.get("alerts", [])[:5]:
        labels, ann = a.get("labels", {}), a.get("annotations", {})
        alert = Alert(alertname=labels.get("alertname", "unknown"), namespace=labels.get("namespace", "default"),
                      pod=labels.get("pod"), severity=labels.get("severity", "warning"),
                      description=ann.get("description", ann.get("summary", "")))
        ALERTS_RECEIVED.labels(alertname=alert.alertname).inc()
        results.append({"alert": alert.alertname, **agent.diagnose(alert.model_dump())})
    return {"results": results}
