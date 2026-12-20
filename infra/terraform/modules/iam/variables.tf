variable "name" {
  type = string
}

variable "region" {
  type = string
}

variable "oidc_provider_arn" {
  type = string
}

variable "oidc_issuer" {
  type = string
}

variable "namespace" {
  type    = string
  default = "opspilot"
}

variable "service_account" {
  type    = string
  default = "opspilot"
}

variable "bedrock_model_ids" {
  type = list(string)
}

variable "github_oidc_provider_arn" {
  type = string
}

variable "github_repo" {
  description = "owner/repo allowed to push images"
  type        = string
}

variable "ecr_repository_arn" {
  type = string
}

variable "tags" {
  type    = map(string)
  default = {}
}
