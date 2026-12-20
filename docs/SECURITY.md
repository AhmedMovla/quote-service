# Security Notes

## Authentication and Authorization

The Quote Service uses API key authentication. Administrative endpoints require a valid `X-API-Key` header. Public users can retrieve quotes, but only authorized administrators can create or delete them.

## Secret Management

The administrative API key is supplied through the `API_KEY` environment variable. Production credentials are not stored in the source code or Git repository.

## Security Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Unauthorized access | API key authentication |
| SQL injection | Parameterized SQLite queries |
| Invalid input | Pydantic input validation |
| Request flooding | Rate limiting to 60 requests per minute per client |
| Information disclosure | Generic internal error responses |
| Vulnerable dependencies | Automated pip-audit scanning |

## Dependency Vulnerability Scan

The local dependency scan was performed using pip-audit.

Result: No known vulnerabilities found.

The CI pipeline repeats this scan on every push and pull request. If vulnerabilities are discovered, affected dependencies should be updated or replaced.

## Limitations

The service uses a single administrative API key and an in-memory rate limiter. HTTPS should be configured through a reverse proxy before public deployment. A distributed rate limiter would be necessary for a multi-instance production environment.