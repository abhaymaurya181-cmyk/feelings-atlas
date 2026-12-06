# Feelings Atlas

Write how you feel in English, Hindi or Hinglish. Feelings Atlas first checks for crisis signals (and shows Tele-MANAS, **14416**, if needed), then names the feeling on a 3-level emotion wheel (e.g. *Sad → Lonely → Isolated*) and suggests one small real-world step back toward people.

> **Not therapy.** This project does not diagnose anything or claim to improve mental health. It is a learning / portfolio project.

Built end-to-end on Google Cloud as practice for the Professional ML Engineer certification: Vertex AI training and serving, Vertex Pipelines with an evaluation gate, privacy by design (Cloud DLP, no raw text stored), monitoring, and Terraform + keyless CI.

## Status

- [x] Step 1: GCP project, budget alert, Terraform foundation, Workload Identity Federation
- [x] Step 2: Emotion wheel schema (7 → 41 → 82, en/hi/hinglish)
- [ ] Step 3: Gold set (hand-labelled Hinglish): tool + 210 candidates ready, labelling in progress
- [ ] Step 4: Zero-shot Gemini baseline
- [ ] Step 5: Crisis classifier + test set
- [ ] Step 6: Fine-tuned distilled model
- [ ] Step 7: Vertex Pipeline + gate + canary
- [ ] Step 8: API, web UI, aggregates, monitoring

See [`docs/DECISIONS.md`](docs/DECISIONS.md) for why each service exists.
