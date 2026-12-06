# Workload Identity Federation: GitHub Actions proves who it is with a
# short-lived OIDC token; GCP trusts that token instead of a downloaded
# service-account key. No long-lived secret exists anywhere.

resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "github"
  display_name              = "GitHub Actions"
  description               = "Identities from GitHub Actions for ${var.github_repository}"

  depends_on = [google_project_service.apis]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github-actions"
  display_name                       = "GitHub OIDC"

  attribute_mapping = {
    "google.subject"                = "assertion.sub"
    "attribute.repository"          = "assertion.repository"
    "attribute.repository_id"       = "assertion.repository_id"
    "attribute.repository_owner_id" = "assertion.repository_owner_id"
    "attribute.ref"                 = "assertion.ref"
  }

  # Hard gate: tokens from any other repo are rejected before IAM is even asked.
  attribute_condition = "assertion.repository_id == \"${var.github_repository_id}\""

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account" "github_ci" {
  account_id   = "github-ci"
  display_name = "GitHub Actions CI"
  description  = "Impersonated by GitHub Actions in ${var.github_repository} through WIF."
}

# Let identities from our repo (and only our repo) act as the CI service account.
resource "google_service_account_iam_member" "github_ci_wif" {
  service_account_id = google_service_account.github_ci.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository_id/${var.github_repository_id}"
}

# Least privilege for now: CI can read the project and the state bucket.
# Deploy permissions are added in the steps that actually deploy something.
resource "google_project_iam_member" "github_ci_viewer" {
  project = google_project.this.project_id
  role    = "roles/viewer"
  member  = google_service_account.github_ci.member
}

resource "google_storage_bucket_iam_member" "github_ci_state" {
  bucket = google_storage_bucket.tfstate.name
  role   = "roles/storage.objectAdmin" # read state + write the lock file
  member = google_service_account.github_ci.member
}
