from prometheus_client import Counter, Histogram

ALERTS_RECEIVED = Counter("opspilot_alerts_received_total", "Alerts received from Alertmanager", ["alertname"])
TOOL_CALLS = Counter("opspilot_tool_calls_total", "Tool calls made by the agent", ["tool"])
AGENT_LATENCY = Histogram("opspilot_diagnosis_seconds", "Time to produce a diagnosis",
                          buckets=(0.5, 1, 2, 5, 10, 20, 40))
