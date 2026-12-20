# Setup - deploying OpsPilot on AWS

You need: an AWS account, AWS CLI v2, Terraform 1.6+, kubectl, Helm 3, and a GitHub repo for this code.

## 1. Bedrock model access
Bedrock console → *Model access* → enable **Claude 3.5 Sonnet** and **Titan Text Embeddings V2** in `us-east-1`.

## 2. Terraform state
```bash
./scripts/bootstrap-state.sh opspilot-tfstate-<something-unique>
```
Replace `opspilot-tfstate-CHANGE-ME` in `infra/terraform/envs/dev/versions.tf` (and prod) with that name.

## 3. Infrastructure
Edit `envs/dev/terraform.tfvars`: set `admin_cidrs` to your IP (`curl ifconfig.me`, then add `/32`) and `github_repo` if your repo name is different.
```bash
cd infra/terraform/envs/dev
terraform init
terraform plan -out tfplan
terraform apply tfplan
terraform output
```
Takes ~15 minutes (EKS is slow to create).

## 4. Connect to the cluster
EKS uses access entries (`authentication_mode = "API"`). The IAM identity that ran `terraform apply` is already cluster admin. To give someone else (another user or role) access:
```bash
aws eks create-access-entry --cluster-name opspilot-dev --principal-arn <your-iam-arn>
aws eks associate-access-policy --cluster-name opspilot-dev --principal-arn <your-iam-arn> \
  --policy-arn arn:aws:eks::aws:cluster-access-policy/AmazonEKSClusterAdminPolicy --access-scope type=cluster

# then, for whoever is using kubectl:
aws eks update-kubeconfig --name opspilot-dev --region us-east-1
kubectl get nodes
```

## 5. Cluster add-ons
```bash
# Argo CD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Prometheus, Alertmanager, Grafana
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack -n monitoring --create-namespace
```
Point Alertmanager at OpsPilot by adding a webhook receiver with URL
`http://opspilot.opspilot.svc/webhook/alertmanager` (see `monitoring/alertmanager/alertmanager.yml`).

## 6. First deploy
1. In GitHub: *Settings → Secrets* → `AWS_ROLE_ARN` = `terraform output github_actions_role_arn`
2. *Settings → Variables* → `CD_ENABLED` = `true`
3. Put `terraform output app_role_arn` into `deploy/helm/opspilot/values.yaml` → `serviceAccount.roleArn`
4. Push to `main`. The CD workflow builds the image, pushes it to ECR and commits the new tag.
5. `kubectl apply -f deploy/argocd/opspilot-dev.yaml` - Argo CD syncs the chart.

Check it:
```bash
kubectl -n opspilot get pods
kubectl -n opspilot port-forward svc/opspilot 8080:80
./scripts/demo.sh
```

## 7. Optional: secrets from Vault
Install the External Secrets Operator, create a `ClusterSecretStore` named `vault-backend`, store `SLACK_WEBHOOK_URL` at `secret/opspilot`, then set `externalSecret.enabled: true`.

## 8. Clean up
```bash
kubectl delete -f deploy/argocd/opspilot-dev.yaml
cd infra/terraform/envs/dev && terraform destroy
```
