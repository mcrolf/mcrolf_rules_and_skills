# Logging, monitoring, errors, and response

Read when adding error handling, logging, audit trails, alerts, health checks, or incident tooling, or when a change touches authentication, authorization, money, personal data, or admin actions (they all need security events). Standards: OWASP Top 10:2025 A09 (Security Logging and Alerting Failures) and A10 (Mishandling of Exceptional Conditions); ASVS 5.0 V16 (Security Logging and Error Handling); OWASP Logging Cheat Sheet and Logging Vocabulary.

## Handling exceptional conditions (fail closed)

- Every security decision fails closed. An exception in an authorization check, signature verification, token parsing, rate limiter, or payment step denies the action; it never falls through to "allowed".
- Catch errors at a deliberate boundary. Do not swallow exceptions (`catch {}`), and do not continue a transaction in an unknown state. Roll back partial multi-step changes (database transactions, compensating actions for external calls).
- Release resources on every path (connections, locks, file handles, temp files) so error floods cannot exhaust them.
- Validate assumptions that "cannot happen" (null returns, missing configuration, empty lists, clock skew, integer overflow, unexpected enum values) and refuse to start if security-relevant configuration is missing or invalid, rather than running with defaults.
- Handle third-party failures explicitly: timeouts, partial responses, retries with idempotency keys, circuit breakers. An outage at your identity provider or fraud service must not silently disable the check.

## Error responses

- Users get a generic message and a correlation ID. Logs get the details. Never return stack traces, SQL, query fragments, file paths, internal host names, framework or library versions, or configuration values.
- Production disables debug modes: `DEBUG=False` (Django), `config.consider_all_requests_local = false` (Rails), `app.debug = False` (Flask; never the Werkzeug debugger, an in-browser Python console that runs arbitrary code; its PIN is not a security boundary), `NODE_ENV=production`, Spring `server.error.include-stacktrace=never`, ASP.NET Core without `UseDeveloperExceptionPage`. Check this in a startup assertion or test.
- Keep authentication and authorization errors uniform (see [authentication.md](authentication.md) and [access-control.md](access-control.md)).
- Use one last-resort handler for unhandled errors that logs, returns the generic response, and keeps security headers on the error page.

## What to log

Log security events as structured records (JSON) with a consistent vocabulary. Each record carries: timestamp in UTC with time zone, event type, outcome, actor (user ID, session ID hash, service identity), source IP and user agent (noting which proxy header it came from), target resource, request or trace ID (W3C `traceparent` or `X-Request-ID`), and the application and version.

Events that must be logged:

- Authentication: login success and failure (with a failure reason class kept internal), logout, lockout and unlock, MFA challenge and result, factor enrollment and removal, password change and reset requests, account recovery, new device or location, session revocation.
- Authorization failures: every denied request, with the resource and the policy that denied it.
- Input validation failures at trust boundaries, especially type mismatches and unexpected fields, which are the earliest sign of probing.
- Sensitive actions: admin operations, role and permission changes, API key and OAuth grant creation, webhook and forwarding rule creation, exports and bulk reads, payment and payout changes, data deletion, configuration changes, feature flag changes.
- Security control signals: CSP violation reports, rate-limit triggers, WAF blocks, CSRF failures, signature verification failures, deserialization or parser errors, SSRF validator rejections (with the resolved IP), file upload rejections.
- System events: application start and stop, configuration load, dependency failures, and certificate expiry warnings.

## What never to log

Passwords (including failed attempts, which often contain a real password typed in the wrong field), OTP codes, session IDs and tokens in full, API keys, private keys, connection strings, full payment card numbers, CVV, and sensitive personal data beyond what investigations require. Hash or truncate identifiers when you need correlation. Configure redaction in the logger, not at each call site, and test it. Be careful with request and response body logging and with error trackers that capture local variables.

## Protecting logs

- Encode or structure user-controlled data so it cannot forge log lines (CR/LF injection) or attack the log viewer (stored XSS in admin dashboards, formula injection in exported CSV).
- Ship logs off the host in near real time to a central store the application cannot modify or delete (append-only, separate account or project). An attacker on the box will try to erase evidence.
- Restrict read access; logs contain personal data. Apply retention policies that cover slow attacks (months for authentication and admin events) and meet legal requirements.
- Synchronize clocks (NTP) everywhere so timelines line up.

## Detection and alerting

Logs nobody reads are not monitoring. Write alert rules for patterns that matter, route them to someone on call, and give each a runbook.

- Password spraying: many accounts failing from one source or network, or many sources trying the same few passwords. Credential stuffing: high-volume failures with diverse usernames and homogeneous client fingerprints.
- Success after many failures; logins from new countries, hosting providers, or Tor; impossible travel; MFA removed then re-enrolled; new API key or forwarding rule right after a new-location login.
- Authorization denials in bursts from one user (object ID enumeration), sequential ID access patterns, and bulk export volume above baseline.
- 404 bursts (content discovery), requests for well-known sensitive paths, protocol anomalies (missing `Host`, unusual methods), and parser errors with template or XML syntax in fields that should be plain text.
- Outbound connections from the web tier to new destinations, child processes spawned by the web server process, new files in served or code directories, and DNS queries to unusual domains.
- Cloud credentials used from outside their workload, and changes to IAM, security groups, or bucket policies.
- Throttle repeated alerts per source, suppress known-benign noise into daily summaries, and investigate what remains after filtering the known messages ("artificial ignorance").

Deception gives high-signal alerts at low cost: canary routes that no real user visits (`/admin-backup`, `/.git/config` on a site that has none), honeytoken credentials and API keys planted in repositories and configuration (canarytokens), and honey accounts or database rows whose access means compromise.

## Incident readiness

- Know how to: revoke all sessions for a user or for everyone, rotate every secret, disable a feature or route behind a flag, ship a WAF or edge rule within hours, and force password resets.
- Keep an inventory (SBOM, host and service list) so you can answer "are we affected?" quickly when an advisory lands.
- Before escalating an alert, pull the full request and response to confirm whether an attack succeeded or was blocked.
- Record a timeline during response; afterwards measure time to detect and time to contain, and add the detections that were missing.
- Publish a vulnerability disclosure policy and `security.txt`; acknowledge reporters and fix within stated timelines.

## Review checks

- For each new endpoint or feature, list the security events it emits and confirm they appear in a test or local run.
- Grep logging calls for `password`, `token`, `secret`, `authorization`, `cookie`, and whole request objects.
- Trigger an error in a production-like build and confirm the response is generic and carries security headers.
