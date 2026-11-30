# Security testing and findings

Read when adding tests for security behavior, setting up security scanning in CI, testing an application before release, triaging a finding, or writing a security report. Standards: OWASP Web Security Testing Guide (WSTG v4.2; cite test IDs with the version, since v5.0 renames them); ASVS 5.0 (as the requirements checklist to test against); CVSS v4.0 for scoring.

## Rules of engagement

Test only systems you own or have written permission to test, within the agreed scope. Use staging or a dedicated test environment with test accounts. Stop at proof of impact: a benign marker, an arithmetic result, a callback to a canary you control. Do not read other users' data, dump databases, deface, persist, or move laterally to "prove" severity. Load and fuzz testing against shared infrastructure needs coordination.

## Layers of testing

| Layer | What it catches | Tools (examples) | When |
| --- | --- | --- | --- |
| Security unit and integration tests | Regressions in authz, validation, encoding, token checks, business rules | The project's test framework | Every change |
| SAST | Injection sinks, unsafe APIs, hard-coded secrets, insecure config | Semgrep, CodeQL, language linters (Bandit, gosec, Brakeman, eslint-plugin-security, SpotBugs with Find Security Bugs) | Every pull request |
| SCA | Vulnerable and malicious dependencies | `npm audit`, `pip-audit`, `osv-scanner`, `govulncheck`, Dependabot, Renovate, Snyk, Trivy | Every pull request and daily |
| Secret scanning | Leaked credentials in code and history | gitleaks, trufflehog, GitHub push protection | Pre-commit, every push, weekly history scan |
| IaC and container scanning | Public buckets, open security groups, root containers, vulnerable base images | Checkov, Trivy, KICS, Grype, kube-bench | Every pull request touching infra |
| DAST | Runtime misconfiguration, missing headers, reflected injection, exposed files | ZAP ("ZAP by Checkmarx", still open source; baseline in CI, full scan scheduled), nuclei, Burp Suite scanner | Per deploy to a test environment |
| API fuzzing | Schema violations, crashes, auth gaps across endpoints | Schemathesis, RESTler, ZAP OpenAPI add-on | Per release |
| TLS and headers | Weak protocols, ciphers, missing headers | testssl.sh, SSL Labs, MDN HTTP Observatory | Per deploy |
| Manual testing | Business logic, authorization, chained issues, framework-specific bugs | Burp Suite or ZAP as an intercepting proxy, two or more test accounts per role | Before major releases and for high-risk features |
| External attack surface | New hosts, ports, takeovers, exposed admin tools | See [threat-modeling.md](threat-modeling.md) | Scheduled |
| Penetration test and bug bounty | What everything above missed | Third parties | Annually and after major changes |

Scanners miss most access control and business logic bugs and many framework-specific ones. Tests written by people who understand the feature catch them.

## Security tests every web app should have

Write these as ordinary automated tests so they fail when someone breaks them:

- **Authorization matrix:** every endpoint and method, called as anonymous, as user A, as user B (same tenant), as a user in another tenant, and as admin. Assert denials, not only successes. Include object IDs belonging to someone else.
- **Mass assignment:** send extra fields (`role`, `isAdmin`, `tenantId`, `price`) and assert they are ignored or rejected.
- **Authentication:** generic responses for unknown user versus wrong password; throttling after N failures across accounts from one source; reset tokens single-use and expiring; reset does not bypass MFA; session ID changes at login; logout and password change revoke sessions; MFA step cannot be skipped by requesting post-login URLs.
- **Tokens:** reject `alg: none`, tampered payloads, expired tokens, wrong audience, wrong issuer, and tokens signed with another key.
- **Injection:** object-instead-of-string bodies, quotes and comment sequences in every string field reaching a query, template probes (`{{7*7}}`), XML with a document type declaration, JSON with `__proto__` keys, long pathological strings for regex validators.
- **Output encoding:** render templates with a marker containing `"'<>&` and assert it appears escaped in each context (body, attribute, script data, URL).
- **SSRF validator:** table-driven list of loopback, private, link-local, metadata, alternate IP encodings, non-HTTP schemes, and redirect-to-internal cases (see [files-and-outbound-requests.md](files-and-outbound-requests.md)).
- **Uploads:** wrong magic bytes, traversal names, active content (SVG, HTML), oversized dimensions, zip slip.
- **Headers and cookies:** assert CSP, HSTS, `nosniff`, `frame-ancestors`, and cookie attributes on normal and error responses.
- **Race conditions:** fire concurrent requests at limit-once operations and assert the invariant holds.
- **Errors:** force an exception and assert the response is generic.

For a bug fix, first write the test that reproduces the vulnerability and watch it fail, then fix.

## Manual testing workflow (for your own app)

1. Fingerprint: list frameworks, versions, front-end libraries (including outdated ones in bundles), and third-party scripts.
2. Map: click through every feature with an intercepting proxy recording, then crawl and run content discovery against staging (ffuf or feroxbuster with SecLists wordlists). Look for debug routes, backups, source maps, old API versions, and documentation consoles.
3. For each input, find where it lands (HTML, attribute, script, query, template, file path, URL fetch, header, log) and test that context.
4. Test authentication and session handling (above), then authorization with at least two accounts per role, swapping IDs in every request.
5. Test business flows: skip steps, replay requests, change prices and quantities, run steps concurrently.
6. Test the infrastructure the app relies on: buckets, metadata access from SSRF-capable features, exposed datastores, CI.
7. Record findings as you go, fix, add regression tests, retest.

Practice targets for learning techniques safely: OWASP Juice Shop, OWASP WebGoat, OWASP crAPI (APIs), PortSwigger Web Security Academy, and flaws.cloud / flaws2.cloud (AWS).

## Writing a finding

- **Title:** the weakness and the component ("Stored XSS in support ticket viewer").
- **Location:** route, parameter, commit or version, environment.
- **Impact:** what an attacker can do, in business terms (read other customers' invoices, take over admin accounts, run code on the server), and what it enables next in a chain.
- **Likelihood:** authentication required, user interaction, exposure, attack complexity. Use CVSS v4.0 as a supporting score, not the whole story; mark CISA KEV listing or public exploits if relevant.
- **Evidence:** minimal, non-destructive reproduction steps with the benign request and response.
- **Root cause:** the code pattern or decision that allowed it.
- **Fix:** the specific change and the preferred defense, then any compensating controls (virtual patch, feature flag) and a regression test.
- **Detection:** which log or alert would show exploitation attempts, and whether past logs show any.
- **References:** CWE, the OpenCRE page for the topic (see [standards-map.md](standards-map.md)), the relevant cheat sheet.
- **Tracking:** owner, dates reported, fixed, and verified.

Severity guide: unauthenticated code execution, authentication bypass, cross-tenant data access, exposed CI or admin consoles, and writable storage that serves code to your pages are critical. Account takeover paths, SSRF reaching credentials, stored XSS in privileged views, and IDOR on sensitive data are high. Reflected XSS requiring interaction, CSRF on low-impact actions, and verbose errors are medium or low on their own; say so when they complete a chain.
