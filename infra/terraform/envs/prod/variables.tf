variable "environment" {
  type = string
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "vpc_cidr" {
  type = string
}

variable "az_count" {
  type    = number
  default = 2
}

variable "single_nat_gateway" {
  type    = bool
  default = true
}

variable "admin_cidrs" {
  description = "IPs allowed to reach the EKS API, e.g. [\"203.0.113.10/32\"]"
  type        = list(string)
}

variable "instance_types" {
  type    = list(string)
  default = ["t3.medium"]
}

variable "capacity_type" {
  type    = string
  default = "ON_DEMAND"
}

variable "node_min" {
  type    = number
  default = 1
}

variable "node_desired" {
  type    = number
  default = 2
}

variable "node_max" {
  type    = number
  default = 3
}

variable "bedrock_model_ids" {
  type = list(string)
  default = [
    "anthropic.claude-3-5-sonnet-20240620-v1:0",
    "amazon.titan-embed-text-v2:0",
  ]
}

variable "create_github_oidc" {
  description = "Set false in the second environment - the provider can only exist once per account."
  type        = bool
  default     = true
}

variable "github_repo" {
  type    = string
  default = "l1bun/opspilot"
}
