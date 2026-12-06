# State lives in the bucket that state.tf creates (bootstrapped with local
# state first, then migrated with `terraform init -migrate-state`).
terraform {
  backend "gcs" {
    bucket = "feelings-atlas-pmle-tfstate"
    prefix = "infra"
  }
}
