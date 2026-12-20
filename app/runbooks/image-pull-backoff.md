# ImagePullBackOff

**Symptoms:** pod stuck in `ImagePullBackOff` / `ErrImagePull`.

## Check
1. Image tag exists in ECR? `aws ecr describe-images --repository-name opspilot`
2. Node role / IRSA has `ecr:GetAuthorizationToken` and pull permissions.
3. Typo in the image tag in Helm values.

## Fix
- Fix the tag in `values.yaml` and push; Argo CD will sync.
- Re-run the CD workflow if the image push failed.
