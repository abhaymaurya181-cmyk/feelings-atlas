output "project_number" {
  value = google_project.this.number
}

output "tfstate_bucket" {
  value = google_storage_bucket.tfstate.name
}

output "wif_provider" {
  description = "Goes into the GitHub Actions auth step (not a secret)."
  value       = google_iam_workload_identity_pool_provider.github.name
}

output "ci_service_account" {
  description = "Goes into the GitHub Actions auth step (not a secret)."
  value       = google_service_account.github_ci.email
}
