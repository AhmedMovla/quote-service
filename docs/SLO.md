# Service Level Objectives

## SLO 1: Availability

- Target: 99.5% availability over a 30-day period.
- Indicator: Percentage of successful health checks.
- Measurement: HTTP 200 responses from `/v1/health`.

This target is appropriate for a small, non-critical web service. It provides a measurable reliability goal without requiring expensive infrastructure.

## SLO 2: Response Time

- Target: 95% of valid quote retrieval requests complete within 200 milliseconds.
- Indicator: Request processing duration.
- Measurement: The `duration_ms` field in structured request logs.

The service performs lightweight database operations, making this latency target reasonable.

## Reliability Measures

- Health check endpoint.
- Structured request logging.
- Centralized error handling.
- SQLite connection timeout of five seconds.
- Rate limiting of 60 requests per minute per client.

These SLOs are proposed operational targets. Long-term production measurements have not yet been collected.