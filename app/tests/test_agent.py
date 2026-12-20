import os

os.environ["MOCK_BEDROCK"] = "true"
os.environ["MOCK_K8S"] = "true"

from fastapi.testclient import TestClient  # noqa: E402

from opspilot.main import app  # noqa: E402

client = TestClient(app)


def test_health():
    assert client.get("/healthz").json() == {"status": "ok"}


def test_diagnose_oom():
    r = client.post("/diagnose", json={"alertname": "KubePodCrashLooping", "pod": "checkout-api",
                                       "description": "Pod is restarting, possible OOMKilled"})
    body = r.json()
    assert r.status_code == 200
    assert "OOMKilled" in body["diagnosis"]
    assert body["steps"][0]["tool"] == "get_pod_logs"
    assert "pod-oomkilled.md" in body["runbooks"]


def test_alertmanager_webhook():
    payload = {"alerts": [{"labels": {"alertname": "KubePodCrashLooping", "namespace": "default",
                                      "pod": "checkout-api"},
                           "annotations": {"description": "CrashLoopBackOff OOMKilled"}}]}
    r = client.post("/webhook/alertmanager", json=payload)
    assert r.status_code == 200 and len(r.json()["results"]) == 1


def test_metrics_exposed():
    client.post("/diagnose", json={"alertname": "X"})
    assert "opspilot_alerts_received_total" in client.get("/metrics").text
