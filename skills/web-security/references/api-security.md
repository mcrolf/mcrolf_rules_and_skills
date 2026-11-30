# APIs: REST, GraphQL, gRPC, webhooks

Read when designing or changing an API surface, adding endpoints, exposing GraphQL, receiving or sending webhooks, or adding rate limits. Standards: OWASP API Security Top 10 2023; ASVS 5.0 V4 (API and Web Service); OWASP REST, GraphQL, and Web Service cheat sheets.

## OWASP API Security Top 10 2023 at a glance

| ID | Risk | Where this skill covers it |
| --- | --- | --- |
| API1 | Broken Object Level Authorization | [access-control.md](access-control.md) |
| API2 | Broken Authentication | [authentication.md](authentication.md), [sessions-and-tokens.md](sessions-and-tokens.md) |
| API3 | Broken Object Property Level Authorization (mass assignment, excessive data exposure) | [access-control.md](access-control.md) |
| API4 | Unrestricted Resource Consumption | Below |
| API5 | Broken Function Level Authorization | [access-control.md](access-control.md) |
| API6 | Unrestricted Access to Sensitive Business Flows | [access-control.md](access-control.md) |
| API7 | Server Side Request Forgery | [files-and-outbound-requests.md](files-and-outbound-requests.md) |
| API8 | Security Misconfiguration | [server-hardening.md](server-hardening.md) |
| API9 | Improper Inventory Management | Below |
| API10 | Unsafe Consumption of APIs | Below |

## Contract and validation

- Define every endpoint with a schema (OpenAPI 3.1, JSON Schema, GraphQL SDL, Protobuf) and validate requests against it at the boundary: types, required fields, formats, lengths, ranges, enums, array sizes, and nesting depth. Reject unknown fields.
- Validate the `Content-Type` and parse only what you expect. A JSON endpoint should not also accept XML or form bodies through content negotiation.
- Validate response shapes too, so internal fields never leak when a model gains a column.
- Version APIs and retire old versions on a schedule. Old versions keep old bugs.

## Inventory (API9)

- Keep a list of every host, version, and environment that serves an API, generated from code or the gateway, not memory. Unlisted endpoints (old `v1`, `staging`, `beta`, mobile-only, partner APIs) are where unpatched bugs live, and attackers find them through DNS enumeration, certificate transparency logs, JavaScript bundles, and mobile app decompilation.
- Do not ship production data to non-production environments, and protect non-production with the same authentication.
- Disable or protect documentation and consoles in production (Swagger UI, GraphiQL, Spring Boot Actuator, Django debug toolbar, Rails `web-console`).

## Resource consumption and rate limiting (API4)

- Set limits everywhere a request consumes something: body size, upload size, JSON depth and element count, query page size (`limit` capped server-side), regex input length, image pixel dimensions, archive expansion ratio, request timeout, and execution time per request.
- Rate limit per identity (user, API key, tenant) and per source, with separate stricter limits on expensive or sensitive operations: login, OTP, password reset, sign-up, search, exports, report generation, SMS/email sending, and LLM calls. Return `429` with `Retry-After`.
- Cap spending: third-party calls that cost money (SMS, AI models, maps, payments) need per-user and global budgets with alerts.
- Apply limits at the gateway or edge and again in the app for per-user logic; edge limits keyed only on IP are bypassed with proxies and IPv6 ranges.
- Make expensive operations asynchronous with queues and per-tenant concurrency limits.

## GraphQL

- Authorize in resolvers (or a policy layer they call), per object and field, including nested and node-by-ID lookups. Schema-level directives alone miss paths.
- Limit query depth, breadth, aliases, and complexity or cost; cap list sizes; disable or cap batching (array queries and aliased mutations are used to brute force OTPs and passwords in one HTTP request).
- Disable introspection and field suggestions in production for private APIs, recognizing this is obscurity, not authorization.
- Prefer persisted (allowlisted) queries for first-party clients.
- Apply CSRF protection to GraphQL over cookies: reject `GET` mutations and require `application/json` with a preflight-triggering header.
- Return generic errors in production; stack traces and resolver paths leak internals.

## gRPC and internal APIs

- Authenticate service-to-service calls (mTLS with workload identity, signed tokens) even inside the network; flat trusted networks let one compromised service reach everything.
- Disable server reflection in production for private services; validate messages beyond Protobuf types (ranges, lengths).

## Webhooks

Receiving:

- Verify the provider's signature (HMAC over the raw body with a shared secret, or asymmetric signatures) using a constant-time comparison, before parsing. Verify the timestamp and reject old deliveries (replay window of a few minutes) and duplicate event IDs.
- Treat the payload as untrusted; re-fetch the authoritative object from the provider's API when the action matters (payments, subscription state).
- Respond quickly and process asynchronously; make handlers idempotent.

Sending:

- Outbound webhook delivery to customer-supplied URLs is SSRF by design. Apply every control in [files-and-outbound-requests.md](files-and-outbound-requests.md), sign your payloads, and include a timestamp and event ID.

## Consuming third-party APIs (API10)

- Validate and bound third-party responses like user input; they can be compromised, change shape, or return attacker-influenced content.
- Use TLS with verification, timeouts, retries with backoff, and circuit breakers. Do not follow redirects automatically to other hosts.
- Store third-party credentials per the secrets rules and scope them minimally.

## Errors and responses

- Use consistent error formats (RFC 9457 Problem Details) with no stack traces, SQL, internal hostnames, or library versions.
- Set `Cache-Control: no-store` on authenticated responses and `Content-Type` precisely (`application/json; charset=utf-8`) with `X-Content-Type-Options: nosniff`, so JSON is never sniffed as HTML.
- Do not return more than the client needs. Filter at the server, not in the front end.

## Review checks

- Diff the OpenAPI or schema for new endpoints and confirm each has authentication, authorization, validation, and a rate limit.
- Run an API-aware DAST or fuzzer (ZAP with the OpenAPI add-on, Schemathesis, RESTler) against a test environment.
- For GraphQL, send a deeply nested query, an aliased batch of 100 login mutations, and an introspection query in a production-like environment; each should be refused or limited.
