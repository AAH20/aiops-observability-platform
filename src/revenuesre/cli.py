from __future__ import annotations

import argparse
import json
from pathlib import Path

from .correlator import analyze
from .render import markdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Correlate an incident into business impact, hypotheses and bounded remediation")
    parser.add_argument("incident", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = analyze(json.loads(args.incident.read_text()))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "incident-analysis.json").write_text(json.dumps(report, indent=2) + "\n")
    (args.output / "incident-analysis.md").write_text(markdown(report))
    receipt = {key: report[key] for key in ("schema_version", "scenario", "evidence_level", "receipt_sha256")}
    (args.output / "incident-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
