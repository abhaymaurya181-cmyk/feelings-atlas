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

## Emotion schema (Step 2)

| Item | Decision |
|---|---|
| **3-level wheel as one JSON tree in git** | I need a single, versioned label space because labelling, training, evaluation and the API must agree on every class; a database table or per-script label lists fail because they drift apart and changes are not reviewed. |
| **Path ids (`sad.lonely.isolated`)** | I need ids that are readable and unique even when a word repeats in the wheel (Embarrassed, Disappointed, Inferior, Overwhelmed each appear twice); numeric ids fail because nobody can review a label file full of numbers, and bare words collide. |
| **Hierarchical consistency check** | I need every predicted path to respect parent → child because a flat 82-way classifier can return a tertiary that contradicts its core emotion; `is_consistent` makes that a testable rule for the model and the API. |
| **Trilingual labels (en / hi / hinglish)** | Hinglish is a first-class language (hard rule 5), so labels must exist in the script users actually type. |
| **No `crisis` node** | Safety must not depend on the emotion model's accuracy; crisis detection is its own high-recall classifier with its own gate. |

## Gold set (Step 3)

| Item | Decision |
|---|---|
| **Blind human labelling (no Gemini pre-labels)** | I need gold labels independent of the model under test because Step 4 measures Gemini's zero-shot accuracy on this set; pre-filling Gemini's guesses and asking for ✅/❌ fails because people anchor on suggestions, which inflates Gemini's score and makes the baseline meaningless. |
| **Offline single-file labeller** | I need a fast, private labelling loop because this is 200+ items by one person; a hosted tool (Label Studio, Vertex AI data labeling) fails the cost/complexity bar for one labeller and would send the text off-machine for no benefit. |
| **Multi-label (main + up to 2)** | Real sentences often carry two feelings ("proud but going to miss her"); forcing one label fails because a correct top-3 prediction would be scored wrong. |
| **Stopping at secondary allowed** | 82 tertiary classes with ~210 sentences gives ~2-3 examples each; metrics are reported at core and secondary level, tertiary only as "in top-3 paths". |
| **Gold set is test-only** | Every metric depends on it; training on it (or tuning prompts on it repeatedly) leaks and overstates results. Prompt iteration in Step 4 uses a separate dev split. |
