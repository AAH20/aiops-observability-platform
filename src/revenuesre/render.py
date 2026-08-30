from __future__ import annotations

from typing import Any


def markdown(report: dict[str, Any]) -> str:
    compression = report["incident_compression"]
    lines = [
        f"# {report['scenario']}",
        "",
        f"**Evidence:** `{report['evidence_level']}`",
        f"**Receipt:** `{report['receipt_sha256']}`",
        "",
        "## AIOps incident compression",
        "",
        f"- Raw alerts: `{compression['raw_alerts']}`",
        f"- Affected services: `{compression['affected_services']}`",
        f"- Affected transactions: `{compression['affected_transactions']}`",
        f"- Ranked root causes: `{compression['ranked_root_causes']}`",
        f"- Compression ratio: `{compression['compression_ratio']}:1`",
        "",
        "## Transaction-level impact",
        "",
        "| Transaction | Status | p99 | SLO | Components |",
        "|---|---|---:|---:|---|",
    ]
    for item in report["affected_transactions"]:
        lines.append(f"| {item['name']} | {item['status']} | {item['p99_ms']} ms | {item['slo_ms']} ms | {', '.join(item['affected_components'])} |")
    lines.extend(["", "## Ranked root-cause analysis", ""])
    for item in report["hypotheses"]:
        lines.append(f"{item['rank']}. **{item['cause']}** ({item['confidence']:.0%}) — {item['reproduction']}")
    lines.extend(["", "## Revenue and SRE unit economics", ""])
    for key, value in report["economics"].items():
        lines.append(f"- `{key}`: `${value:,.2f}`")
    lines.extend(["", "## Controlled remediation", "", f"- Auto-execute: `{report['remediation']['auto_execute']}`", f"- Candidate: {report['remediation']['candidate']}", f"- Blast radius: {report['remediation']['blast_radius']}", "", "## Claim boundary", ""])
    for boundary in report["claim_boundary"]:
        lines.append(f"- {boundary}")
    return "\n".join(lines) + "\n"
