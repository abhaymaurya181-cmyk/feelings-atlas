# schema

`emotion_tree.json` is the label space for the whole system: the 3-level Feelings Wheel with **7 core → 41 secondary → 82 tertiary** emotions, each with English, Hindi (Devanagari) and Hinglish (Roman) labels.

```bash
python schema/emotions.py                                 # validate + summary
cd schema && python -m unittest -v test_emotions          # tests
```

## Rules

- **Stable ids** are the full path: `sad.lonely.isolated`. Once released, an id is never renamed or reused; retire it with `"deprecated": true`. Training data, the gold set and stored user labels all point at these ids, so renaming one silently breaks history.
- **Consistency**: a prediction path must go core → child → grandchild (`emotions.is_consistent`). `["sad", "angry.mad"]` is invalid.
- **Crisis is not a node.** A separate classifier runs before this tree is used.
- Hindi/Hinglish labels are first drafts; review them while building the gold set (Step 3).
