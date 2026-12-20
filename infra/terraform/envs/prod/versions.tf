terraform {
  required_version = ">= 1.6"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.80"
    }
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }
  }

  # Create the bucket and lock table once by hand (see docs/SETUP.md), then run terraform init.
  backend "s3" {
    bucket         = "opspilot-tfstate-CHANGE-ME"
    key            = "prod/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "opspilot-tf-locks"
    encrypt        = true
  }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = {
      Project     = "opspilot"
      Environment = "prod"
      ManagedBy   = "terraform"
    }
  }
}
