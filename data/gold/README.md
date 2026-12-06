# Gold set

The hand-labelled test set every reported metric is measured on. **Never train on it.**

| File | What |
|---|---|
| `candidates.csv` | 210 sentences (110 Hinglish, 66 English, 34 Hindi). No intended label is stored. |
| `labeler_template.html` + `build_labeler.py` | Offline labelling page (wheel picker, autosave, CSV export/import). |
| `gold_labels.csv` | The labels (written by the labeller's Export button). |
| `check_gold.py` | Validates ids against the schema and reports coverage. |

```bash
python data/gold/build_labeler.py      # writes data/gold/labeler.html (git-ignored)
# open labeler.html in Chrome/Firefox, label, click Export CSV,
# save as data/gold/gold_labels.csv, then:
python data/gold/check_gold.py
```

## Labelling rules

- **Blind**: no model suggestion is shown. You pick core → secondary → (optional) tertiary yourself.
- First feeling = **main** feeling; add up to 2 more if the sentence clearly carries them.
- Stop at secondary when no tertiary fits; that is a valid label, not a failure.
- Mark **Not sure** honestly; unsure rows are reported separately.
- **Skip** sentences that sound unnatural, and put a better wording in the note.
- Sentences are shown in a fixed shuffled order so they are not grouped by emotion.

## Known limitations

- v1 sentences were written by an LLM (`source = synthetic_claude_v1`) to start fast. They are cleaner than real messages. Replace or add real-sounding sentences over time (`source = user`), and report metrics per source.
- One labeller: no inter-annotator agreement yet. If a second person labels a subset later, report Cohen's kappa.
