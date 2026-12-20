output "app_role_arn" {
  value = aws_iam_role.app.arn
}

output "github_role_arn" {
  value = aws_iam_role.github.arn
}
