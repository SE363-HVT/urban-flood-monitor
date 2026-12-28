"""Rebuild the local SemEval file from aligned predictions without copying gold labels."""
import hashlib
import json
import sys
from pathlib import Path


def restore(gold, output):
    predictions = json.loads(Path(__file__).with_name("heuristic_predictions.json").read_bytes())
    rows = gold.read_text(encoding="utf-8-sig").splitlines()
    if len(rows) != len(predictions) or len(rows) != 688:
        raise ValueError("Expected 688 aligned rows")
    result = []
    for i, (row, (digest, prediction)) in enumerate(zip(rows, predictions), 1):
        text, separator, _ = row.partition("####")
        if not separator or hashlib.sha256(text.encode()).hexdigest() != digest:
            raise ValueError(f"Sentence mismatch at row {i}")
        result.append(text + separator + prediction)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("\n".join(result) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: restore_heuristic.py GOLD NEW_LOCAL_OUTPUT")
    restore(Path(sys.argv[1]), Path(sys.argv[2]))
