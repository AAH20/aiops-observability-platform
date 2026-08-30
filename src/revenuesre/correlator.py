from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from typing import Any


def analyze(incident: dict[str, Any]) -> dict[str, Any]:
    _validate(incident)
    total_alerts = sum(incident["alert_counts"].values())
    signals = incident["signals"]
    hypotheses = []
    if signals["release_error_rate_after"] > signals["release_error_rate_before"] * 3:
        hypotheses.append(_hypothesis("retry-amplification introduced by checkout release", 0.94, ["release error-rate discontinuity", "retry volume increased", "incident began after deployment"], "replay new release against delayed DNS and bounded database pool"))
    if signals["dns_p95_ms"] > incident["slos"]["max_dns_p95_ms"]:
        hypotheses.append(_hypothesis("intermittent DNS latency amplified request retries", 0.86, ["DNS p95 exceeds SLO", "dependent services share resolver path"], "inject DNS delay and compare retry fan-out"))
    if signals["db_pool_utilization"] > incident["slos"]["max_db_pool_utilization"]:
        hypotheses.append(_hypothesis("database connection pool exhaustion", 0.82, ["pool utilization exceeds limit", "checkout database timeouts increased"], "cap concurrency and replay checkout transaction"))
    if signals["autoscaled_pods"] > signals["healthy_pods"] and signals["queue_lag_seconds"] > incident["slos"]["max_queue_lag_seconds"]:
        hypotheses.append(_hypothesis("autoscaling multiplied unhealthy retrying replicas", 0.78, ["replica count increased during error growth", "queue lag continued rising"], "disable scale-out in lab and compare queue recovery"))
    hypotheses.sort(key=lambda item: item["confidence"], reverse=True)
    for index, item in enumerate(hypotheses, 1):
        item["rank"] = index
    affected = _affected_transactions(incident)
    economics = _economics(incident["economics"])
    telemetry = {
        "healthy": signals["telemetry_lag_seconds"] <= incident["slos"]["max_telemetry_lag_seconds"],
        "observed_lag_seconds": signals["telemetry_lag_seconds"],
        "target_lag_seconds": incident["slos"]["max_telemetry_lag_seconds"],
        "dropped_span_rate": signals["dropped_span_rate"],
        "warning": "telemetry control plane is degraded; confidence must be capped" if signals["telemetry_lag_seconds"] > incident["slos"]["max_telemetry_lag_seconds"] else "none",
    }
    report: dict[str, Any] = {
        "schema_version": "revenuesre/v1",
        "scenario": incident["scenario"],
        "evidence_level": "synthetic-telemetry",
        "incident_compression": {
            "raw_alerts": total_alerts,
            "affected_services": len(incident["services"]),
            "affected_transactions": len(affected),
            "ranked_root_causes": len(hypotheses),
            "compression_ratio": round(total_alerts / max(len(hypotheses), 1), 2),
        },
        "affected_transactions": affected,
        "hypotheses": hypotheses,
        "telemetry_health": telemetry,
        "economics": economics,
        "remediation": {
            "mode": "proposal-only",
            "auto_execute": False,
            "candidate": "rollback checkout release and cap retry concurrency",
            "blast_radius": "checkout canary namespace only",
            "success_metrics": ["checkout p99 below SLO", "database pool below 75%", "queue lag falling", "DNS error rate stable"],
            "abort_criteria": ["checkout success rate worsens", "payment duplication detected", "telemetry lag exceeds 90 seconds"],
            "required_gates": ["laboratory replay", "rollback tested", "bounded canary", "SLO recovery", "human approval"],
        },
        "claim_boundary": [
            "No Azure, Kubernetes, OpenTelemetry, Prometheus, Grafana or customer telemetry was accessed",
            "No production incident or remediation is claimed",
            "Revenue, MTTR, toil and observability costs are configurable synthetic inputs",
            "Agentic analysis never has unilateral production authority",
        ],
        "search_evidence": incident["search_evidence"],
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":"))
    report["receipt_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    return report


def _hypothesis(cause: str, confidence: float, evidence: list[str], reproduction: str) -> dict[str, Any]:
    return {"rank": 0, "cause": cause, "confidence": confidence, "evidence": evidence, "reproduction": reproduction}


def _affected_transactions(incident: dict[str, Any]) -> list[dict[str, Any]]:
    affected_services = set(incident["services"])
    output = []
    for transaction in incident["transactions"]:
        overlap = affected_services.intersection(transaction["path"])
        if overlap:
            output.append({"name": transaction["name"], "affected_components": sorted(overlap), "p99_ms": transaction["p99_ms"], "slo_ms": transaction["slo_ms"], "status": "breached" if transaction["p99_ms"] > transaction["slo_ms"] else "at-risk"})
    return output


def _economics(values: dict[str, float]) -> dict[str, float]:
    hours_saved = (values["current_mttr_minutes"] - values["target_mttr_minutes"]) / 60
    exposure_per_incident = hours_saved * values["revenue_at_risk_per_hour_usd"]
    annual = exposure_per_incident * values["material_incidents_per_year"]
    toil = values["monthly_oncall_hours"] * values["loaded_engineering_rate_usd"]
    telemetry_delta = values["current_observability_cost_usd"] - values["target_observability_cost_usd"]
    return {
        "modeled_exposure_reduction_per_incident_usd": round(exposure_per_incident, 2),
        "modeled_annual_exposure_reduction_usd": round(annual, 2),
        "monthly_oncall_toil_exposure_usd": round(toil, 2),
        "modeled_monthly_observability_cost_difference_usd": round(telemetry_delta, 2),
    }


def _validate(incident: dict[str, Any]) -> None:
    required = {"scenario", "alert_counts", "services", "transactions", "signals", "slos", "economics", "search_evidence"}
    missing = sorted(required - incident.keys())
    if missing:
        raise ValueError(f"missing keys: {', '.join(missing)}")
    if sum(incident["alert_counts"].values()) <= 0:
        raise ValueError("incident must contain alerts")
    names = [item["name"] for item in incident["transactions"]]
    if len(names) != len(set(names)):
        raise ValueError("transaction names must be unique")
