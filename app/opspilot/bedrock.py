"""Thin wrapper around Amazon Bedrock (Converse API) with a deterministic mock for local runs."""
import json
import logging
from typing import Any

from .config import settings

log = logging.getLogger(__name__)


class BedrockClient:
    def __init__(self) -> None:
        self.mock = settings.mock_bedrock
        if not self.mock:
            import boto3  # imported lazily so tests don't need AWS libs configured

            self._rt = boto3.client("bedrock-runtime", region_name=settings.aws_region)

    # ---- chat with tool use -------------------------------------------------
    def converse(self, system: str, messages: list[dict], tools: list[dict]) -> dict:
        """Call Bedrock Converse. Returns the raw 'output.message' dict and stopReason."""
        if self.mock:
            return _mock_converse(messages)
        resp = self._rt.converse(
            modelId=settings.model_id,
            system=[{"text": system}],
            messages=messages,
            toolConfig={"tools": tools},
            inferenceConfig={"maxTokens": 1024, "temperature": 0.2},
        )
        return {"message": resp["output"]["message"], "stopReason": resp["stopReason"],
                "usage": resp.get("usage", {})}

    # ---- embeddings for RAG -------------------------------------------------
    def embed(self, text: str) -> list[float]:
        if self.mock:
            return _hash_embed(text)
        body = json.dumps({"inputText": text[:8000]})
        resp = self._rt.invoke_model(modelId=settings.embed_model_id, body=body)
        return json.loads(resp["body"].read())["embedding"]


def _hash_embed(text: str, dims: int = 256) -> list[float]:
    """Cheap bag-of-words embedding so retrieval still works offline."""
    vec = [0.0] * dims
    for word in text.lower().split():
        vec[hash(word.strip(".,:;()[]{}\"'")) % dims] += 1.0
    norm = sum(v * v for v in vec) ** 0.5 or 1.0
    return [v / norm for v in vec]


def _mock_converse(messages: list[dict]) -> dict[str, Any]:
    """Pretend model: first asks for pod logs, then writes a diagnosis from what it saw."""
    used_tool = any(
        "toolResult" in block
        for m in messages if m["role"] == "user"
        for block in m["content"]
    )
    if not used_tool:
        return {"stopReason": "tool_use", "usage": {}, "message": {"role": "assistant", "content": [
            {"text": "Let me look at the failing pod first."},
            {"toolUse": {"toolUseId": "mock-1", "name": "get_pod_logs",
                         "input": {"namespace": "default", "pod": "checkout-api"}}},
        ]}}
    context = json.dumps(messages)[-1500:]
    cause = "OOMKilled - container exceeded its memory limit" if "OOM" in context else \
        "Application error found in recent logs"
    text = (
        f"**Likely cause:** {cause}.\n\n"
        "**Evidence:** the pod logs and the matching runbook point to the same issue.\n\n"
        "**Suggested fix:**\n1. Raise the memory limit in the Helm values (resources.limits.memory).\n"
        "2. Check for a memory leak in the latest release.\n3. Roll back with Argo CD if errors continue.\n\n"
        "_Generated in mock mode - set MOCK_BEDROCK=false to use Amazon Bedrock._"
    )
    return {"stopReason": "end_turn", "usage": {}, "message": {"role": "assistant", "content": [{"text": text}]}}
