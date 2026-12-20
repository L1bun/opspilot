import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    model_id: str = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20240620-v1:0")
    embed_model_id: str = os.getenv("BEDROCK_EMBED_MODEL_ID", "amazon.titan-embed-text-v2:0")
    # MOCK_BEDROCK=true lets anyone run the project locally with no AWS account or cost.
    mock_bedrock: bool = os.getenv("MOCK_BEDROCK", "true").lower() == "true"
    # MOCK_K8S=true returns sample pod data instead of calling a real cluster.
    mock_k8s: bool = os.getenv("MOCK_K8S", "true").lower() == "true"
    runbook_dir: str = os.getenv("RUNBOOK_DIR", os.path.join(os.path.dirname(__file__), "..", "runbooks"))
    max_agent_steps: int = int(os.getenv("MAX_AGENT_STEPS", "4"))


settings = Settings()
