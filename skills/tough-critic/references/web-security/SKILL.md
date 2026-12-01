---
name: web-security
description: Build, change, and review web applications and APIs securely, covering threat modeling, injection, XSS and browser defenses, authentication, sessions and tokens, access control, files and SSRF, cryptography and secrets, API and GraphQL security, server and WAF hardening, supply chain and CI/CD, logging, LLM features, and security testing, mapped to OWASP Top 10:2025, ASVS 5.0, and OpenCRE. Use when writing or reviewing code that handles user input, auth, sessions, permissions, files, URLs, secrets, headers, cookies, dependencies, deployment config, or when the user asks for a security review, threat model, hardening, or secure design.
---

# Web Security

Treat security as part of correctness. A feature that works for honest users but lets an attacker read another tenant's data is broken. Apply this skill whenever code or configuration touches a trust boundary, and keep the project's framework, domain language, and conventions.

## Non-negotiables

These apply to every change, with no exceptions for prototypes, internal tools, or "temporary" code:

1. **Never trust input.** Validate type, shape, size, and range at every trust boundary with an allowlist schema. Headers, cookies, file names, webhook bodies, database rows users wrote, third-party responses, and LLM output are all input.
2. **Keep data out of code.** Parameterized queries, argument arrays without a shell, templates from files, data-only formats for deserialization, XML parsers without DTDs.
3. **Encode output for its context.** Use the framework's auto-escaping; treat every escape hatch (`dangerouslySetInnerHTML`, `|safe`, `raw`, `innerHTML`) as a review item.
4. **Authorize every request on the server, for the specific object, deny by default.** Authentication is not authorization. Hidden UI and unguessable IDs are not controls.
5. **Use proven components for identity and crypto.** Maintained auth libraries or identity providers, Argon2id for passwords, AEAD encryption, CSPRNG tokens, TLS 1.2+ with certificate validation. Never write your own primitives.
6. **No secrets in code, logs, URLs, or front-end bundles.** Secret manager or workload identity; rotate anything that leaked.
7. **Least privilege everywhere.** Database users, service accounts, cloud roles, containers (non-root, read-only), API keys, CI tokens, and LLM tools.
8. **Fail closed and fail quietly.** Errors deny the action, roll back state, return a generic message, and log the details with a correlation ID.
9. **Log security events, not secrets,** and make sure someone is alerted on the ones that matter.
10. **Never weaken a control to make something work.** Do not disable CSRF, TLS verification, CSP, autoescaping, authorization checks, or tests to unblock a feature. If a control is in the way, fix the integration or raise the tradeoff with the user.

## Workflow

1. **Scope the change.** Identify the trust boundaries it touches, the data it handles (credentials, personal, payment, secrets), and who can reach it. For new features or designs, run the proportional threat model in [references/threat-modeling.md](references/threat-modeling.md) and use its feature-question table to pick the references below.
2. **Read only the references that apply** (table below). Each lists controls, framework-specific pitfalls, and review checks.
3. **Implement with the framework's built-in protections first.** Reach for custom code only where the framework has no control, and keep that code small, centralized, and tested.
4. **Write security tests with the change**: denied cases for authorization, malicious inputs for validation, and a reproduction test before any vulnerability fix. See [references/security-testing.md](references/security-testing.md).
5. **Run the checks available in the project** (tests, SAST, dependency audit, secret scan, linters). Do not claim a check passed unless it ran.
6. **Report** the security-relevant decisions, residual risks, and any check you could not run.

| When the change involves | Read |
| --- | --- |
| New feature, design, service, or review of an architecture | [threat-modeling.md](references/threat-modeling.md) |
| Queries, commands, templates, parsers, deserialization, regex, object merges, headers, logs built from input | [injection-and-parsing.md](references/injection-and-parsing.md) |
| Rendering user content, front-end code, response headers, cookies, CORS, CSRF, redirects, `postMessage`, WebSockets | [browser-security.md](references/browser-security.md) |
| Sign-up, login, passwords, MFA, passkeys, reset and recovery, SSO, API keys | [authentication.md](references/authentication.md) |
| Sessions, JWTs, OAuth/OIDC tokens, refresh, logout | [sessions-and-tokens.md](references/sessions-and-tokens.md) |
| Endpoints that touch owned data, roles, tenants, sharing, admin functions, money, quotas, multi-step flows | [access-control.md](references/access-control.md) |
| Uploads, downloads, file paths, archives, document or image processing, fetching URLs, webhooks out | [files-and-outbound-requests.md](references/files-and-outbound-requests.md) |
| Hashing, encryption, signing, random tokens, TLS, certificates, keys, secrets, personal data storage | [cryptography-and-secrets.md](references/cryptography-and-secrets.md) |
| REST, GraphQL, gRPC, webhooks in, rate limits, API inventory, third-party APIs | [api-security.md](references/api-security.md) |
| Web server, proxy, CDN, WAF, containers, Kubernetes, cloud, DNS, admin tools, exposure of hosts or ports | [server-hardening.md](references/server-hardening.md) |
| Dependencies, lockfiles, Dockerfiles, CI workflows, releases, third-party scripts | [supply-chain.md](references/supply-chain.md) |
| Error handling, logging, audit trails, alerts, incident readiness | [logging-and-errors.md](references/logging-and-errors.md) |
| LLM calls, model output rendering, RAG, agents, tools, MCP servers | [llm-features.md](references/llm-features.md) |
| Security tests, scanners in CI, manual testing, writing findings | [security-testing.md](references/security-testing.md) |
| Citing standards, ASVS or Top 10 coverage, OpenCRE lookups | [standards-map.md](references/standards-map.md) |
| Where guidance came from, what is dated, maintaining this skill | [sources.md](references/sources.md) |

## Security review mode

When asked to review code, a PR, or a design for security:

1. Map the entry points, trust boundaries, and data flows in scope before reading line by line.
2. Walk the feature-question table in threat-modeling.md and the review checks at the end of each applicable reference. Prioritize access control, authentication, injection, and exposure of secrets and admin surfaces; these cause most serious breaches.
3. Trace each suspicious input from source to sink across files. Confirm exploitability from the code before reporting; mark anything unconfirmed as such.
4. Report findings most severe first, using the finding format in security-testing.md: location, impact (including what it chains into), evidence, root cause, fix, a regression test, and the CWE and OpenCRE reference. Say what was not reviewed.
5. Do not pad the report with generic advice that does not apply to the code in front of you.

## Judgment calls

- Prefer removing a risky capability over defending it (no URL fetching, no HTML input, no file execution path, no native deserialization) when the product allows.
- Defense in depth is expected: fix the root cause in the application, then add the cheap layers (CSP, headers, least privilege, rate limits, logging).
- A WAF, a private network, obscurity, client-side checks, and "nobody will find this endpoint" are never the primary control.
- When security and convenience conflict, state the tradeoff and the risk to the user instead of silently choosing either.
- If the project's existing pattern is insecure, follow its conventions for everything else but do not copy the insecure pattern; flag it and propose the fix.
- When facts about a standard, library version, or browser behavior matter and might have changed since this skill's review date (see sources.md), check the primary source.
