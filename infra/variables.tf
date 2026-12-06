variable "project_id" {
  description = "GCP project that holds everything for Feelings Atlas."
  type        = string
  default     = "feelings-atlas-pmle"
}

variable "project_name" {
  description = "Human-readable project name."
  type        = string
  default     = "Feelings Atlas"
}

variable "region" {
  description = "Default region. Mumbai: close to Indian users, and Vertex AI is available there."
  type        = string
  default     = "asia-south1"
}

variable "env" {
  description = "Environment label."
  type        = string
  default     = "dev"
}

variable "billing_account_id" {
  description = "Billing account that pays for the project. Kept out of git (terraform.tfvars)."
  type        = string
}

variable "budget_amount_inr" {
  description = "Monthly budget in INR. Alerts only; it does not stop spending."
  type        = number
  default     = 2000
}

variable "budget_alert_email" {
  description = "Extra email that receives budget alerts. Kept out of git (terraform.tfvars)."
  type        = string
}

variable "github_repository" {
  description = "owner/name of the only GitHub repo allowed to impersonate the CI service account."
  type        = string
  default     = "abhaymaurya181-cmyk/feelings-atlas"
}

variable "github_repository_id" {
  description = "Numeric GitHub repo ID. Pinned so a deleted-and-recreated repo with the same name cannot get in."
  type        = string
  default     = "1485705757"
}
