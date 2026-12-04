"""Validate labelled data, not the semantic correctness of its labels."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

LABELS = {"supported", "contradicted", "insufficient_evidence"}
SPLITS = {"train", "validation", "calibration", "test"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(path):
    seen = set()
    groups = {}
    counts = Counter()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("each record must be an object")
            for field in ("id", "source_group", "claim", "label", "split"):
                if not nonempty(row.get(field)):
                    raise ValueError(f"{field} must be a nonempty string")
            if row["id"] in seen:
                raise ValueError(f"duplicate id: {row['id']}")
            if row["label"] not in LABELS or row["split"] not in SPLITS:
                raise ValueError("invalid label or split")
            evidence = row.get("evidence")
            if not isinstance(evidence, list):
                raise ValueError("evidence must be a list")
            passage_ids = set()
            for passage in evidence:
                if not isinstance(passage, dict) or not all(
                    nonempty(passage.get(key)) for key in ("id", "text")
                ):
                    raise ValueError("each passage needs a nonempty id and text")
                if passage["id"] in passage_ids:
                    raise ValueError("duplicate evidence id within record")
                passage_ids.add(passage["id"])
            if not evidence and row["label"] != "insufficient_evidence":
                raise ValueError("supported/contradicted examples require evidence")
            group = row["source_group"]
            if group in groups and groups[group] != row["split"]:
                raise ValueError(f"source group appears in multiple splits: {group}")
            groups[group] = row["split"]
            seen.add(row["id"])
            counts[row["label"]] += 1
        except (ValueError, TypeError) as exc:
            raise ValueError(f"line {line_number}: {exc}") from exc
    if not seen:
        raise ValueError("dataset is empty")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        counts = validate(args.path)
    except (OSError, ValueError) as exc:
        print(f"Validation failed: {exc}", file=sys.stderr)
        return 1
    print(f"Validated {sum(counts.values())} labelled examples.")
    for label, count in sorted(counts.items()):
        print(f"  {label}: {count}")
    print("Structure check only; labels were not predicted or fact-checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
