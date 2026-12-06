"""Load and check the emotion wheel (schema/emotion_tree.json).

Used by the validator below, and later by labelling scripts, training code and
the API, so every part of the system agrees on the same ids and hierarchy.

    python schema/emotions.py            # validate and print a summary
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TREE_PATH = Path(__file__).with_name("emotion_tree.json")
KEY_RE = re.compile(r"^[a-z][a-z_]*$")
LABEL_FIELDS = ("en", "hi", "hinglish")
CORE_EMOTIONS = {"happy", "sad", "angry", "fearful", "surprised", "bad", "disgusted"}


@dataclass(frozen=True)
class Node:
    id: str
    level: int
    parent: str | None
    label_en: str
    label_hi: str
    label_hinglish: str
    deprecated: bool = False


def load(path: Path = TREE_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def flatten(doc: dict) -> dict[str, Node]:
    """id -> Node for every node in the tree (all three levels)."""
    nodes: dict[str, Node] = {}

    def walk(raw: dict) -> None:
        label = raw.get("label", {})
        node = Node(
            id=raw["id"],
            level=raw["level"],
            parent=raw["parent"],
            label_en=label.get("en", ""),
            label_hi=label.get("hi", ""),
            label_hinglish=label.get("hinglish", ""),
            deprecated=raw.get("deprecated", False),
        )
        if node.id in nodes:
            raise ValueError(f"duplicate id: {node.id}")
        nodes[node.id] = node
        for child in raw.get("children", []):
            walk(child)

    for root in doc["roots"]:
        walk(root)
    return nodes


def validate(doc: dict) -> list[str]:
    """Return a list of problems; empty means the tree is valid."""
    errors: list[str] = []

    def check(raw: dict, parent: dict | None, level: int) -> None:
        nid = raw.get("id", "<missing id>")
        if raw.get("level") != level:
            errors.append(f"{nid}: level is {raw.get('level')}, expected {level}")
        expected_parent = None if parent is None else parent["id"]
        if raw.get("parent") != expected_parent:
            errors.append(f"{nid}: parent is {raw.get('parent')!r}, expected {expected_parent!r}")
        key = nid.rsplit(".", 1)[-1]
        if not KEY_RE.match(key):
            errors.append(f"{nid}: key {key!r} must be lowercase letters/underscores")
        expected_id = key if parent is None else f"{parent['id']}.{key}"
        if nid != expected_id:
            errors.append(f"{nid}: id must equal parent id + '.' + key ({expected_id})")
        label = raw.get("label", {})
        for field in LABEL_FIELDS:
            if not str(label.get(field, "")).strip():
                errors.append(f"{nid}: missing label.{field}")
        children = raw.get("children", [])
        if level < 3 and not children:
            errors.append(f"{nid}: level-{level} node needs children")
        if level == 3 and children:
            errors.append(f"{nid}: level-3 node must be a leaf")
        for child in children:
            check(child, raw, level + 1)

    roots = doc.get("roots", [])
    root_ids = {r.get("id") for r in roots}
    if root_ids != CORE_EMOTIONS:
        errors.append(f"core emotions are {sorted(root_ids)}, expected {sorted(CORE_EMOTIONS)}")
    for root in roots:
        check(root, None, 1)
    try:
        flatten(doc)
    except ValueError as e:
        errors.append(str(e))
    return errors


def is_consistent(path: list[str], nodes: dict[str, Node]) -> bool:
    """True if path is [core, secondary, tertiary] (or a prefix) with each step a child of the one before.

    The model must never return e.g. ["sad", "angry.mad"]: a child prediction
    has to agree with its parent.
    """
    if not 1 <= len(path) <= 3:
        return False
    for depth, nid in enumerate(path, start=1):
        node = nodes.get(nid)
        if node is None or node.level != depth:
            return False
        if depth > 1 and node.parent != path[depth - 2]:
            return False
    return True


def path_to(nid: str, nodes: dict[str, Node]) -> list[str]:
    """Full path from the core emotion to nid, e.g. sad.lonely.isolated -> [sad, sad.lonely, sad.lonely.isolated]."""
    if nid not in nodes:
        raise KeyError(nid)
    out = []
    cur: str | None = nid
    while cur is not None:
        out.append(cur)
        cur = nodes[cur].parent
    return out[::-1]


def leaves(nodes: dict[str, Node]) -> list[str]:
    return sorted(n.id for n in nodes.values() if n.level == 3 and not n.deprecated)


def main() -> int:
    doc = load()
    errors = validate(doc)
    if errors:
        print(f"emotion_tree.json: {len(errors)} problem(s)")
        for e in errors:
            print("  -", e)
        return 1
    nodes = flatten(doc)
    counts = {lvl: sum(1 for n in nodes.values() if n.level == lvl) for lvl in (1, 2, 3)}
    print(f"emotion_tree.json v{doc['schema_version']} OK: "
          f"{counts[1]} core, {counts[2]} secondary, {counts[3]} tertiary ({len(nodes)} nodes)")
    for root in doc["roots"]:
        n_sec = len(root["children"])
        n_ter = sum(len(s["children"]) for s in root["children"])
        print(f"  {root['label']['en']:<10} {n_sec:>2} secondary, {n_ter:>2} tertiary")
    return 0


if __name__ == "__main__":
    sys.exit(main())
