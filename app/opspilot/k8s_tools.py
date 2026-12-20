"""Read-only Kubernetes tools the agent can call. Mock mode returns realistic sample data."""
from .config import settings

TOOL_SPECS = [
    {"toolSpec": {
        "name": "get_pod_logs",
        "description": "Return the last lines of logs for a pod.",
        "inputSchema": {"json": {"type": "object", "properties": {
            "namespace": {"type": "string"}, "pod": {"type": "string"},
            "tail": {"type": "integer", "default": 50}}, "required": ["namespace", "pod"]}}}},
    {"toolSpec": {
        "name": "describe_pod",
        "description": "Return status, restart count, last termination reason and resource limits for a pod.",
        "inputSchema": {"json": {"type": "object", "properties": {
            "namespace": {"type": "string"}, "pod": {"type": "string"}},
            "required": ["namespace", "pod"]}}}},
    {"toolSpec": {
        "name": "list_recent_events",
        "description": "Return recent Kubernetes warning events in a namespace.",
        "inputSchema": {"json": {"type": "object", "properties": {
            "namespace": {"type": "string"}}, "required": ["namespace"]}}}},
]

_MOCK_LOGS = (
    "2026-12-19T10:01:02Z INFO  starting checkout-api v1.4.2\n"
    "2026-12-19T10:03:41Z WARN  heap usage 92%\n"
    "2026-12-19T10:03:59Z ERROR java.lang.OutOfMemoryError: Java heap space\n"
    "Last state: Terminated, Reason: OOMKilled, Exit Code: 137"
)


def _core():
    from kubernetes import client, config
    try:
        config.load_incluster_config()
    except config.ConfigException:
        config.load_kube_config()
    return client.CoreV1Api()


def get_pod_logs(namespace: str, pod: str, tail: int = 50) -> str:
    if settings.mock_k8s:
        return _MOCK_LOGS
    return _core().read_namespaced_pod_log(pod, namespace, tail_lines=min(int(tail), 200))


def describe_pod(namespace: str, pod: str) -> dict:
    if settings.mock_k8s:
        return {"phase": "Running", "restarts": 6, "lastTermination": "OOMKilled",
                "limits": {"memory": "256Mi", "cpu": "250m"}}
    p = _core().read_namespaced_pod(pod, namespace)
    cs = (p.status.container_statuses or [None])[0]
    term = cs.last_state.terminated.reason if cs and cs.last_state and cs.last_state.terminated else None
    limits = p.spec.containers[0].resources.limits or {}
    return {"phase": p.status.phase, "restarts": cs.restart_count if cs else 0,
            "lastTermination": term, "limits": limits}


def list_recent_events(namespace: str) -> list[dict]:
    if settings.mock_k8s:
        return [{"reason": "BackOff", "object": "pod/checkout-api", "message": "Back-off restarting failed container"}]
    evs = _core().list_namespaced_event(namespace, field_selector="type=Warning", limit=20)
    return [{"reason": e.reason, "object": f"{e.involved_object.kind}/{e.involved_object.name}",
             "message": e.message} for e in evs.items]


DISPATCH = {"get_pod_logs": get_pod_logs, "describe_pod": describe_pod, "list_recent_events": list_recent_events}
