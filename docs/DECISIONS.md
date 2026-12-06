# Decisions

One entry per service: *I need X because of constraint Y; the simpler option Z fails because ...*

## Foundation (Step 1)

| Service | Decision |
|---|---|
| **Dedicated GCP project** | I need an isolated project because spend must be attributable and `terraform destroy` must not touch anything else; reusing an existing project fails because it mixes costs and IAM with unrelated (production) workloads. |
| **Cloud Billing budget + Monitoring email channel** | I need a project-scoped ₹2,000/month budget with 50/90/100% actual and 100% forecasted alerts because this runs on a real card with no free credits; a billing-account-wide budget fails because other projects on the same account would trigger (or hide) alerts. Budgets only alert, so cost control still relies on undeploying endpoints. |
| **Terraform** | I need declarative infra because the whole stack must be reproducible and removable with one command; console click-ops fails because nothing is reviewable, repeatable or reliably torn down. |
| **GCS remote state (versioned)** | I need shared, versioned state because both my laptop and CI run Terraform; local state fails because CI cannot see it and a lost file orphans every resource. |
| **Workload Identity Federation** | I need keyless CI auth because the repo is public and a leaked key is a standing credential; a service-account JSON key in GitHub secrets fails because it is long-lived, must be rotated by hand and works from anywhere once stolen. The provider only accepts tokens whose `repository_id` matches this repo (survives a rename, blocks a re-created repo with the same name). |
| **CI service account with `roles/viewer`** | I need least privilege because CI only checks code at this stage; granting Editor/Owner up front fails the "smallest blast radius" rule. Deploy roles are added in the step that deploys. |

## Bootstrap notes

- Project, budget and notification channel were created with `gcloud` (budget had to exist before anything else), then adopted with Terraform `import` blocks.
- Base APIs (Resource Manager, Service Usage, IAM, STS, Storage) were enabled with `gcloud` once, because Terraform needs them to enable APIs at all.
- State started local, then moved to the bucket it created (`terraform init -migrate-state`).
- `google_project` has `deletion_policy = "PREVENT"`: destroy removes everything inside, not the project.
