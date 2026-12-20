output "cluster_name" {
  value = module.eks.cluster_name
}

output "ecr_repository_url" {
  value = module.ecr.repository_url
}

output "app_role_arn" {
  description = "Put this in the Helm values: serviceAccount.roleArn"
  value       = module.iam.app_role_arn
}

output "github_actions_role_arn" {
  description = "Save as the AWS_ROLE_ARN secret in GitHub"
  value       = module.iam.github_role_arn
}
