# Remote state: one shared, versioned source of truth for laptop and CI.
resource "google_storage_bucket" "tfstate" {
  name     = "${var.project_id}-tfstate"
  location = var.region

  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  versioning {
    enabled = true # roll back a corrupted state file
  }

  lifecycle_rule {
    condition {
      num_newer_versions = 10
    }
    action {
      type = "Delete"
    }
  }

  # Deleting state by accident orphans every resource; make it a two-step act.
  force_destroy = false

  depends_on = [google_project_service.apis]
}
