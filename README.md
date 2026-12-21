<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:1a1b27,100:7f5af0&height=190&section=header&text=OpsPilot&fontSize=52&fontColor=e0def4&fontAlignY=38&desc=AI%20incident%20assistant%20for%20Kubernetes%2C%20powered%20by%20Amazon%20Bedrock&descSize=16&descAlignY=60&descColor=a6accd" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/AI-Amazon%20Bedrock-FF9900?style=flat-square&logo=amazonwebservices&logoColor=white" />
  <img src="https://img.shields.io/badge/Cluster-Amazon%20EKS-326CE5?style=flat-square&logo=kubernetes&logoColor=white" />
  <img src="https://img.shields.io/badge/IaC-Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white" />
  <img src="https://img.shields.io/badge/Deploy-Helm%20%2B%20Argo%20CD-EF7B4D?style=flat-square&logo=argo&logoColor=white" />
  <img src="https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" />
  <img src="https://img.shields.io/badge/Monitoring-Prometheus%20%2B%20Grafana-E6522C?style=flat-square&logo=prometheus&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-1a1b27?style=flat-square" />
</p>

<p align="center">
  <a href="https://github.com/L1bun/opspilot/actions/workflows/ci.yml"><img src="https://github.com/L1bun/opspilot/actions/workflows/ci.yml/badge.svg" /></a>
</p>

---

An **incident assistant for Kubernetes**. When Prometheus fires an alert, OpsPilot pulls the matching runbooks, looks at the pod (logs, restarts, events) and asks a model on **Amazon Bedrock** to write up the likely cause and a fix. The goal is simple: whoever is on call opens the alert and **already has a first diagnosis waiting**.

Everything around the app is the setup I'd use for any real service: **Terraform** for AWS, **Helm + Argo CD** for deploys, **GitHub Actions** for CI/CD and **Prometheus/Grafana** for monitoring.

## ✨ Features

| | |
|---|---|
| 🤖 **Bedrock agent with tool use** | Claude on Bedrock (Converse API) calls `get_pod_logs`, `describe_pod` and `list_recent_events` to investigate on its own |
| 📚 **Runbook search (RAG)** | Runbooks are embedded with Titan Text Embeddings V2 and the closest ones go into the prompt |
| 🔔 **Alertmanager webhook** | `/webhook/alertmanager` takes firing alerts straight from Prometheus |
| 🔒 **Read-only by design** | RBAC has no write verbs. It suggests fixes, a human applies them |
| 🔑 **No static AWS keys** | IRSA for pods, OIDC for GitHub Actions, IAM limited to the two Bedrock models |
| 📊 **Observable** | Prometheus metrics, alert rules and a Grafana dashboard for the assistant itself |
| 🧪 **Runs without AWS** | Mock mode for Bedrock and Kubernetes, so the whole flow works on a laptop |

## 🏛 Architecture

```mermaid
flowchart LR
    Prom["🔥 Prometheus"] -->|"alert"| AM["Alertmanager"]
    AM -->|"webhook"| API["OpsPilot API<br/><sub>FastAPI on EKS</sub>"]
    API -->|"search"| RB["📚 Runbooks<br/><sub>Titan embeddings</sub>"]
    API -->|"Converse + tools"| BR["Amazon Bedrock<br/><sub>Claude</sub>"]
    API -->|"read-only"| K8s["☸️ Kubernetes API<br/><sub>logs · pods · events</sub>"]
    API --> Out["📝 Diagnosis<br/><sub>cause + fix</sub>"]

    style BR fill:#1a1b27,stroke:#FF9900,color:#e0def4
    style API fill:#1a1b27,stroke:#7f5af0,color:#e0def4
    style K8s fill:#1a1b27,stroke:#326CE5,color:#e0def4
```

**How an alert gets diagnosed:** Alertmanager posts the alert to OpsPilot. The agent searches the runbooks for the closest matches and sends them to Claude on Bedrock together with the alert. The model asks for the tools it needs (for example the pod logs), OpsPilot runs them against the Kubernetes API and sends the results back. After at most 4 rounds the model returns the likely cause and the steps to fix it.

## 📁 Project structure

```text
opspilot/
├── app/                    Python service (FastAPI)
│   ├── opspilot/           agent, Bedrock client, runbook search, k8s tools, metrics, MCP server
│   ├── runbooks/           OOMKilled, high 5xx rate, disk pressure, ImagePullBackOff
│   ├── tests/
│   └── Dockerfile          multi-stage, non-root, port 8080
├── infra/terraform/
│   ├── modules/            vpc · eks (IRSA) · ecr · iam
│   └── envs/               dev and prod, S3 + DynamoDB state backend
├── deploy/
│   ├── helm/opspilot/      deployment, HPA, PDB, RBAC, NetworkPolicy, ServiceMonitor, ExternalSecret
│   └── argocd/             Argo CD Application that syncs the chart from main
├── monitoring/             Prometheus rules, Alertmanager config, Grafana dashboard
├── .github/workflows/      CI (lint, tests, terraform, helm, Trivy) and CD (ECR + image bump)
├── docker-compose.yml      local stack
└── docs/SETUP.md           full AWS walkthrough
```

## 🚀 Getting started

### Option 1 · Docker Compose (no AWS needed)

Runs with `MOCK_BEDROCK=true` and `MOCK_K8S=true` by default, so you can try the whole flow without an AWS account.

```bash
git clone https://github.com/L1bun/opspilot.git
cd opspilot
docker compose up --build -d
./scripts/demo.sh
```

| Service | URL |
|---|---|
| API docs | **http://localhost:8080/docs** |
| Grafana | **http://localhost:3000** (admin / admin) → OpsPilot dashboard |
| Prometheus | **http://localhost:9090** |

### Option 2 · Python only

```bash
cd app
pip install -r requirements-dev.txt
pytest -q
uvicorn opspilot.main:app --reload --port 8080
```

### Option 3 · Real Bedrock

**Requires:** model access for Claude 3.5 Sonnet and Titan Text Embeddings V2 in the Bedrock console, and a local AWS profile (`~/.aws`).

```bash
MOCK_BEDROCK=false docker compose up --build
```

## ☁️ Deploying to AWS

Short version below. The full walkthrough is in [docs/SETUP.md](docs/SETUP.md).

```bash
# 1. State bucket + lock table (then put the bucket name in versions.tf)
./scripts/bootstrap-state.sh <bucket-name>

# 2. VPC, EKS, ECR and IAM
cd infra/terraform/envs/dev
terraform init && terraform apply
```

3. Install Argo CD and kube-prometheus-stack on the cluster
4. Put `app_role_arn` into `values.yaml` and apply `deploy/argocd/opspilot-dev.yaml`
5. Add `AWS_ROLE_ARN` as a repo secret and set the repo variable `CD_ENABLED=true`. Every push to `app/` now builds, pushes and deploys

> 💸 Dev uses one NAT gateway and spot nodes. Run `terraform destroy` when you're done, EKS and NAT gateways bill by the hour.

## 🧠 Design notes

- **Read-only on purpose.** The agent can read pods, logs and events but can't change anything. Fixes go through Helm values and Argo CD like any other change.
- **Runbooks first.** Answers follow how the team actually fixes things instead of generic advice.
- **Bounded agent loop.** Max 4 tool rounds (`MAX_AGENT_STEPS`), tool output is truncated, and tool errors go back to the model instead of crashing the request.

## 🔭 Next steps

- Post the diagnosis to Slack (the webhook secret is already wired through External Secrets)
- Swap the in-memory runbook search for Bedrock Knowledge Bases
- Add a `kubectl top` / CloudWatch metrics tool

---

<p align="center">
  Built by <a href="https://github.com/L1bun">L1bun</a> · MIT License
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:7f5af0,100:1a1b27&height=100&section=footer" width="100%" />
</p>
