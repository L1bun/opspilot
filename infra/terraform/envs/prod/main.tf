locals {
  name         = "opspilot-${var.environment}"
  cluster_name = "opspilot-${var.environment}"
}

module "vpc" {
  source             = "../../modules/vpc"
  name               = local.name
  cluster_name       = local.cluster_name
  cidr               = var.vpc_cidr
  az_count           = var.az_count
  single_nat_gateway = var.single_nat_gateway
}

module "eks" {
  source              = "../../modules/eks"
  cluster_name        = local.cluster_name
  private_subnet_ids  = module.vpc.private_subnet_ids
  public_access_cidrs = var.admin_cidrs
  instance_types      = var.instance_types
  capacity_type       = var.capacity_type
  min_size            = var.node_min
  desired_size        = var.node_desired
  max_size            = var.node_max
}

module "ecr" {
  source       = "../../modules/ecr"
  name         = "opspilot"
  force_delete = var.environment == "dev"
}

# GitHub's OIDC provider exists once per AWS account, so it lives here instead of a module.
resource "aws_iam_openid_connect_provider" "github" {
  count           = var.create_github_oidc ? 1 : 0
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = ["6938fd4d98bab03faadb97b34396831e3780aea1"]
}

data "aws_iam_openid_connect_provider" "github" {
  count = var.create_github_oidc ? 0 : 1
  url   = "https://token.actions.githubusercontent.com"
}

module "iam" {
  source                   = "../../modules/iam"
  name                     = local.name
  region                   = var.region
  oidc_provider_arn        = module.eks.oidc_provider_arn
  oidc_issuer              = module.eks.oidc_issuer
  bedrock_model_ids        = var.bedrock_model_ids
  github_oidc_provider_arn = one(concat(aws_iam_openid_connect_provider.github[*].arn, data.aws_iam_openid_connect_provider.github[*].arn))
  github_repo              = var.github_repo
  ecr_repository_arn       = module.ecr.repository_arn
}
