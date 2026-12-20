environment        = "dev"
vpc_cidr           = "10.20.0.0/16"
single_nat_gateway = true
capacity_type      = "SPOT"
node_desired       = 2
admin_cidrs        = ["0.0.0.0/0"] # replace with your own IP/32
create_github_oidc = true
