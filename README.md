# Agentic AIOps and Observability Platform

## Kubernetes Monitoring, OpenTelemetry, Prometheus, Grafana, Root Cause Analysis, Incident Automation and Azure SRE

**RevenueSRE** is an open-source, revenue-aware incident correlation and reliability-engineering foundation. It converts noisy metrics, logs, traces, Kubernetes events, topology and deployment changes into affected business transactions, evidence-backed root-cause hypotheses, bounded remediation and reproducible incident receipts.

[![AIOps incident evaluation CI](https://github.com/AAH20/aiops-observability-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/AAH20/aiops-observability-platform/actions/workflows/ci.yml)

> **Claim boundary:** the first scenario uses synthetic telemetry. It does not access Azure, Kubernetes, OpenTelemetry, Prometheus, Grafana or customer production systems and performs no remediation.

## Why AIOps, observability and incident management are painful and urgent

Production teams already collect enormous volumes of telemetry but still spend hours identifying what changed, which customer transaction failed, which dependency initiated the failure and whether a proposed fix is safe. Alert storms, disconnected telemetry, recurring incidents, slow MTTR and rising observability bills affect every always-on cloud platform.

RevenueSRE converts each incident into reusable detection, reproduction, rollback and regression evidence.

## Executable 438-alert Kubernetes incident

The first vertical slice models an Azure-hosted Kubernetes checkout failure involving:

- 438 raw alerts;
- seven affected application, database, queue and DNS components;
- three customer transactions;
- a retry-amplifying application release;
- intermittent DNS latency;
- PostgreSQL connection-pool exhaustion;
- autoscaling that multiplies unhealthy replicas;
- queue backpressure;
- a delayed, dropping telemetry pipeline.

```bash
PYTHONPATH=src python3 -m revenuesre.cli \
  examples/kubernetes-checkout-incident/438-alerts.json \
  --output generated/checkout-incident

PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The deterministic workflow:

1. Compresses hundreds of symptoms into ranked causes.
2. Maps infrastructure failure to customer transactions.
3. Detects the initiating release and amplifying dependencies.
4. Treats telemetry degradation as a confidence constraint.
5. Generates laboratory reproduction instructions.
6. Calculates MTTR, revenue, toil and observability-cost exposure.
7. Produces bounded remediation with abort and rollback gates.
8. Prohibits autonomous production action.
9. Emits a deterministic SHA-256 incident receipt.

## Kubernetes monitoring and troubleshooting

The incident laboratory provides a CPU-only Kubernetes replay placeholder. Future scenarios will inject pod failures, DNS delay, resource pressure, queue backpressure, network loss and deployment regressions through `kind`, Toxiproxy and containerlab.

## OpenTelemetry observability

The included OpenTelemetry Collector configuration accepts OTLP metrics, logs and traces, applies memory and batching controls, removes sensitive attributes and exposes its own telemetry. Live exporters and customer data are intentionally absent.

## Prometheus, Grafana, Loki, Tempo and ClickHouse

These systems are planned adapters for metrics, dashboards, logs, traces and high-volume event analysis. The current release does not claim a deployed observability stack.

## Azure Monitor and Application Insights

The compilable Bicep module creates a low-cost evidence plane using Log Analytics, Application Insights and private Blob Storage. It does not deploy AKS or ingest production telemetry.

## Agentic root-cause analysis

The analysis engine ranks hypotheses using explicit supporting evidence and reproduction instructions. It identifies retry amplification as the initiating fault while retaining DNS, database exhaustion and unhealthy autoscaling as causal amplifiers.

## SRE, SLO and incident automation

Remediation remains proposal-only. The sample rollback is limited to a checkout canary namespace and requires laboratory replay, verified rollback, bounded canary, transaction-SLO recovery and human approval.

## Revenue, MTTR and observability unit economics

The configurable scenario models:

- `$50,000/hour` revenue at risk;
- MTTR improvement from 90 to 20 minutes;
- `$58,333.33` modeled exposure reduction per incident;
- 12 material incidents per year;
- `$16,000/month` on-call toil exposure;
- `$25,000/month` observability-cost difference.

These are synthetic inputs—not customer results or guaranteed cash savings.

## Repository map

```text
src/revenuesre/                       incident correlator and CLI
examples/kubernetes-checkout-incident/  438-alert synthetic incident
contracts/                            normalized incident schema
observability/                        OpenTelemetry Collector config
kubernetes/                           incident-replay lab
infra/azure/                          Azure evidence plane
policy/                               remediation gates
generated/                            analyses and receipts
docs/                                 search evidence and learning loop
tests/                                behavioral guarantees
```

See the [search and ATS evidence map](docs/search-and-ats-evidence.md) and [postmortem-to-regression loop](docs/postmortem-to-regression.md).

## Roadmap

- OpenTelemetry trace, metric and log replay
- Prometheus, Grafana, Loki, Tempo and ClickHouse adapters
- Azure Monitor and Application Insights ingestion
- Kubernetes event and deployment-change correlation
- Service topology and business-transaction graph
- Toxiproxy and containerlab fault injection
- SLO and error-budget engine
- Alert deduplication at streaming scale
- Postmortem-to-regression compiler
- Managed multi-tenant AIOps control plane
- SOC and security-incident correlation

## Work with A2Z SOC

Operating a revenue-critical cloud or Kubernetes platform? **[Request an AIOps, Observability and Incident-Readiness Assessment](https://a2zsoc.com)** covering OpenTelemetry, Azure Monitor, Kubernetes, root-cause analysis, SLOs, MTTR, managed observability and safe incident automation.
