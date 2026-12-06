"""Build data/gold/labeler.html: a single offline page with the wheel and the sentences baked in.

    python data/gold/build_labeler.py
    # then open data/gold/labeler.html in a browser (no server, nothing leaves your machine)
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent.parent


def main() -> None:
    tree = json.loads((ROOT / "schema" / "emotion_tree.json").read_text(encoding="utf-8"))
    with open(HERE / "candidates.csv", encoding="utf-8", newline="") as f:
        sentences = list(csv.DictReader(f))
    data = {"tree": {"schema_version": tree["schema_version"], "roots": tree["roots"]}, "sentences": sentences}
    # "</" would let a sentence close the <script> tag early
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = (HERE / "labeler_template.html").read_text(encoding="utf-8").replace("/*__DATA__*/", payload)
    out = HERE / "labeler.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({len(sentences)} sentences, schema v{tree['schema_version']})")


if __name__ == "__main__":
    main()
