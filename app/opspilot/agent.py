"""The incident agent: retrieve runbooks (RAG), let the model call K8s tools, return a diagnosis."""
import json
import logging
import time

from .bedrock import BedrockClient
from .config import settings
from .k8s_tools import DISPATCH, TOOL_SPECS
from .metrics import AGENT_LATENCY, TOOL_CALLS
from .rag import RunbookStore

log = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are OpsPilot, an SRE assistant. Diagnose Kubernetes incidents. "
    "Use the tools to gather evidence before answering. Only use read-only actions. "
    "Answer with: Likely cause, Evidence, Suggested fix (numbered), and a confidence level. "
    "If evidence is weak, say so instead of guessing."
)


class IncidentAgent:
    def __init__(self, client: BedrockClient | None = None, store: RunbookStore | None = None) -> None:
        self.client = client or BedrockClient()
        self.store = store or RunbookStore(self.client)

    def diagnose(self, alert: dict) -> dict:
        start = time.time()
        summary = f"{alert.get('alertname', 'unknown')}: {alert.get('description', '')}"
        runbooks = self.store.search(summary)
        context = "\n\n".join(f"### Runbook {d.name}\n{d.text[:1500]}" for d in runbooks)
        messages = [{"role": "user", "content": [{"text":
            f"Alert:\n{json.dumps(alert, indent=2)}\n\nRelevant runbooks:\n{context}"}]}]

        steps = []
        for _ in range(settings.max_agent_steps):
            out = self.client.converse(SYSTEM_PROMPT, messages, TOOL_SPECS)
            msg = out["message"]
            messages.append(msg)
            if out["stopReason"] != "tool_use":
                break
            results = []
            for block in msg["content"]:
                if "toolUse" not in block:
                    continue
                call = block["toolUse"]
                fn = DISPATCH.get(call["name"])
                TOOL_CALLS.labels(tool=call["name"]).inc()
                try:
                    result = fn(**call["input"]) if fn else f"unknown tool {call['name']}"
                    status = "success"
                except Exception as exc:  # tool errors go back to the model, not to the user
                    result, status = f"error: {exc}", "error"
                steps.append({"tool": call["name"], "input": call["input"], "status": status})
                results.append({"toolResult": {"toolUseId": call["toolUseId"], "status": status,
                                               "content": [{"text": json.dumps(result, default=str)[:4000]}]}})
            messages.append({"role": "user", "content": results})

        answer = "".join(b.get("text", "") for b in messages[-1]["content"]) if messages[-1]["role"] == "assistant" \
            else "Stopped after the maximum number of steps without a final answer."
        AGENT_LATENCY.observe(time.time() - start)
        return {"diagnosis": answer, "runbooks": [d.name for d in runbooks], "steps": steps,
                "mock": settings.mock_bedrock}
