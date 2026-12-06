provider "google" {
  project = var.project_id
  region  = var.region

  # Some APIs (Billing Budgets) need a "quota project" when called with user
  # credentials. Charge those calls to our own project, never another one.
  user_project_override = true
  billing_project       = var.project_id

  # Every resource that supports labels gets these (CLAUDE.md rule 6).
  default_labels = {
    app        = "feelings-atlas"
    env        = var.env
    purpose    = "pmle-portfolio"
    managed-by = "terraform"
  }
}
