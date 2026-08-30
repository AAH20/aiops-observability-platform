# Security and production safety

RevenueSRE is incident evaluation and decision-support software. The reference implementation never connects to production telemetry or executes remediation. Generated actions remain proposal-only until replay, rollback, canary, transaction-SLO and approval gates pass.

Do not publish customer telemetry, traces, logs, topology, credentials, IP addresses, incident data or business revenue figures. Use private vulnerability reporting for security concerns.
