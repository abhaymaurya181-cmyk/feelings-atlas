# The project was bootstrapped with gcloud (a budget had to exist before any
# Terraform ran) and is adopted here with an import block (imports.tf).
resource "google_project" "this" {
  project_id      = var.project_id
  name            = var.project_name
  billing_account = var.billing_account_id

  # `terraform destroy` removes every resource INSIDE the project but refuses
  # to delete the project itself. Flip to "DELETE" for a full teardown.
  deletion_policy = "PREVENT"
}

locals {
  # Only the APIs this layer needs. Later steps add their own (Vertex AI, DLP,
  # Cloud Run...) next to the resources that use them.
  apis = [
    "billingbudgets.googleapis.com",
    "cloudbilling.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "iam.googleapis.com",
    "iamcredentials.googleapis.com", # short-lived tokens for the CI service account
    "monitoring.googleapis.com",     # notification channels, later alerting
    "serviceusage.googleapis.com",
    "storage.googleapis.com", # Terraform state bucket
    "sts.googleapis.com",     # Security Token Service: swaps GitHub's OIDC token for a GCP token
  ]
}

resource "google_project_service" "apis" {
  for_each = toset(local.apis)

  project = google_project.this.project_id
  service = each.value

  # Turning APIs off on destroy breaks things in surprising orders; leave them on.
  disable_on_destroy = false
}
