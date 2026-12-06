"""Check data/gold/gold_labels.csv against the schema and report coverage.

    python data/gold/check_gold.py [path/to/gold_labels.csv]

Fails (exit 1) on unknown ids, duplicate sentences, or rows with no label that
are not marked skipped. Coverage gaps are reported, not fatal.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "schema"))
import emotions  # noqa: E402

MIN_PER_CORE = 15  # below this, per-core metrics are too noisy to report


def main(path: Path) -> int:
    nodes = emotions.flatten(emotions.load())
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    errors, seen = [], set()
    core_primary, lang, level = Counter(), Counter(), Counter()
    skipped = unsure = multi = 0

    for r in rows:
        sid = r["sentence_id"]
        if sid in seen:
            errors.append(f"{sid}: duplicate row")
        seen.add(sid)
        if r["skipped"] == "true":
            skipped += 1
            continue
        feelings = [r[c] for c in ("primary", "also_1", "also_2") if r.get(c)]
        if not feelings:
            errors.append(f"{sid}: no label and not skipped")
            continue
        for fid in feelings:
            if fid not in nodes:
                errors.append(f"{sid}: unknown id {fid!r}")
        if feelings[0] in nodes:
            core_primary[emotions.path_to(feelings[0], nodes)[0]] += 1
            level[nodes[feelings[0]].level] += 1
        lang[r["lang"]] += 1
        unsure += r["confidence"] == "unsure"
        multi += len(feelings) > 1

    usable = len(rows) - skipped
    print(f"{path.name}: {len(rows)} rows, {usable} usable, {skipped} skipped")
    print(f"  unsure: {unsure} ({unsure / max(usable, 1):.0%}), more than one feeling: {multi}")
    print(f"  main label depth: core {level[1]}, secondary {level[2]}, tertiary {level[3]}")
    print("  by language: " + ", ".join(f"{k} {v}" for k, v in lang.most_common()))
    print("  main feeling by core emotion:")
    for core in sorted(emotions.CORE_EMOTIONS, key=lambda c: -core_primary[c]):
        n = core_primary[core]
        flag = "" if n >= MIN_PER_CORE else f"   <- under {MIN_PER_CORE}, add sentences"
        print(f"    {core:<10} {n:>3}{flag}")

    if errors:
        print(f"\n{len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "gold_labels.csv"))
