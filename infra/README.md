# infra

Terraform for the Feelings Atlas GCP foundation: project, APIs, state bucket, budget alerts, Workload Identity Federation for GitHub Actions.

```bash
cp terraform.tfvars.example terraform.tfvars   # fill in billing account + alert email
./tf init
./tf plan
./tf apply
```

`./tf` runs Terraform with a short-lived token from the `feelings-atlas` gcloud configuration, so it never touches Application Default Credentials used by other projects.
