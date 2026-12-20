# OpsPilot

An incident assistant for Kubernetes. When Prometheus fires an alert, OpsPilot pulls the matching runbooks, looks at the pod (logs, restarts, events) and asks a model on **Amazon Bedrock** to write up the likely cause and a fix. The goal is that whoever is on call opens the alert and already has a first diagnosis waiting.

```
Prometheus ──alert──▶ Alertmanager ──webhook──▶ OpsPilot API (FastAPI on EKS)
                                                  │
                         runbooks (RAG) ◀─────────┤
                         Bedrock (Claude) ◀───────┤  tool calls:
                         Kubernetes API ◀─────────┘  get_pod_logs / describe_pod / list_recent_events
```

Everything around the app is the same setup I'd use for any service: Terraform for AWS, Helm + Argo CD for deploys, GitHub Actions for CI/CD, Prometheus/Grafana for monitoring.

## What's in here

| Path | What it is |
|---|---|
| `app/` | Python service (FastAPI). Bedrock Converse API with tool use, small RAG layer over `runbooks/`, Prometheus metrics, optional MCP server |
| `infra/terraform/` | Modules for VPC, EKS (with IRSA), ECR and IAM. `envs/dev` and `envs/prod` with an S3/DynamoDB backend |
| `deploy/helm/opspilot/` | Helm chart: deployment, HPA, PDB, read-only RBAC, NetworkPolicy, ServiceMonitor, ExternalSecret (Vault) |
| `deploy/argocd/` | Argo CD Application - syncs the chart from `main` |
| `.github/workflows/` | CI (ruff, pytest, terraform validate, helm lint, Trivy) and CD (build, push to ECR via OIDC, bump image tag) |
| `monitoring/` | Prometheus rules, Alertmanager webhook config, Grafana dashboard |

## Run it locally (no AWS needed)

By default it runs with `MOCK_BEDROCK=true` and `MOCK_K8S=true`, so you can try the whole flow without an AWS account.

```bash
docker compose up --build -d
./scripts/demo.sh
```

- API: http://localhost:8080/docs
- Grafana: http://localhost:3000 (admin / admin) → OpsPilot dashboard
- Prometheus: http://localhost:9090

Or without Docker:

```bash
cd app
pip install -r requirements-dev.txt
pytest -q
uvicorn opspilot.main:app --reload --port 8080
```

### Using real Bedrock

Enable model access for Claude 3.5 Sonnet and Titan Text Embeddings V2 in the Bedrock console, then:

```bash
MOCK_BEDROCK=false docker compose up --build
```

It picks up your local AWS profile (`~/.aws`).

## Deploying to AWS

Short version - the full walkthrough is in [docs/SETUP.md](docs/SETUP.md).

1. `./scripts/bootstrap-state.sh <bucket-name>` and put the bucket name in `versions.tf`
2. `cd infra/terraform/envs/dev && terraform init && terraform apply`
3. Install Argo CD and kube-prometheus-stack on the cluster
4. Put `app_role_arn` into `values.yaml`, apply `deploy/argocd/opspilot-dev.yaml`
5. Add `AWS_ROLE_ARN` as a repo secret and set the repo variable `CD_ENABLED=true` - every push to `app/` now builds, pushes and deploys

## Design notes

- **Read-only on purpose.** The agent can read pods, logs and events but has no write verbs in RBAC. It suggests fixes; a human applies them (usually by changing Helm values and letting Argo CD sync).
- **No static AWS keys.** Pods use IRSA, GitHub Actions uses OIDC. The IAM policy only allows the two Bedrock models the app uses.
- **Runbooks first.** The model gets the closest runbooks in its prompt, so answers follow how the team actually fixes things instead of generic advice.
- **Bounded agent loop.** Max 4 tool rounds (`MAX_AGENT_STEPS`), tool output is truncated, and tool errors are sent back to the model instead of crashing the request.
- **Costs.** Dev uses one NAT gateway and spot nodes. Remember to `terraform destroy` when you're done - EKS and NAT gateways bill by the hour.

## Ideas / next steps

- Post the diagnosis to Slack (webhook secret already wired through External Secrets)
- Swap the in-memory runbook search for Bedrock Knowledge Bases
- Add a `kubectl top` / CloudWatch metrics tool

## License

MIT
