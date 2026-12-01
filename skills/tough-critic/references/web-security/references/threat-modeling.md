# Threat modeling and attack surface

Read at the start of a new feature, service, or integration; when a change crosses a trust boundary (new input source, new outbound call, new data store, new role); and when asked to assess or review a design. Standards: OWASP Threat Modeling Cheat Sheet; ASVS 5.0 V15 (Secure Coding and Architecture) and V2 (Validation and Business Logic); OWASP Top 10:2025 A06 (Insecure Design).

## The four questions (keep it proportional)

1. **What are we working on?** Sketch the feature: actors, entry points, data stores, external services, and the trust boundaries between them (internet to edge, edge to app, app to database, app to third party, tenant to tenant, user to admin). A few lines or a small diagram is enough for most pull requests.
2. **What can go wrong?** Walk each entry point and boundary with STRIDE: Spoofing (identity), Tampering (data or code), Repudiation (missing audit), Information disclosure, Denial of service, Elevation of privilege. Add abuse cases: how would a fraudster, a curious user, a competitor, a malicious tenant, or a compromised dependency misuse this?
3. **What are we going to do about it?** Choose controls from this skill's references for each credible threat. Record accepted risks explicitly with an owner.
4. **Did we do a good job?** Turn each control into a test (see [security-testing.md](security-testing.md)) and check the model again when the design changes.

Small changes get a two-minute version of this in the PR description. New systems, authentication, payments, multi-tenancy, file processing, and LLM agents get a written model.

## Feature questions that predict vulnerability classes

Ask these for every feature. Each "yes" points at a reference file.

| If the feature... | Then check | Reference |
| --- | --- | --- |
| Accepts a URL, or fetches, previews, imports, or calls back to one | SSRF, open redirect | [files-and-outbound-requests.md](files-and-outbound-requests.md), [browser-security.md](browser-security.md) |
| Accepts a file, image, archive, document, or SVG | Upload abuse, path traversal, XXE, parser RCE | [files-and-outbound-requests.md](files-and-outbound-requests.md), [injection-and-parsing.md](injection-and-parsing.md) |
| Parses XML, YAML, or serialized objects, or a framework wire format | XXE, unsafe deserialization | [injection-and-parsing.md](injection-and-parsing.md) |
| Builds a query, filter, command, template, regex, or header from input | Injection, SSTI, ReDoS | [injection-and-parsing.md](injection-and-parsing.md) |
| Renders user content as HTML, Markdown, rich text, or in an admin view | XSS, including blind XSS | [browser-security.md](browser-security.md) |
| References an object by ID, or lists or exports objects | IDOR / BOLA, data exposure | [access-control.md](access-control.md) |
| Adds a role, tenant, share link, invitation, or admin function | Privilege escalation, cross-tenant access | [access-control.md](access-control.md) |
| Touches login, sign-up, reset, MFA, SSO, or API keys | Account takeover, enumeration | [authentication.md](authentication.md), [sessions-and-tokens.md](sessions-and-tokens.md) |
| Moves money, credits, inventory, votes, or quotas | Business logic, race conditions | [access-control.md](access-control.md) |
| Stores or transmits secrets, personal data, or payment data | Exposure, weak crypto | [cryptography-and-secrets.md](cryptography-and-secrets.md) |
| Exposes a new endpoint, GraphQL field, webhook, or WebSocket | Authz, limits, CSRF, CSWSH | [api-security.md](api-security.md), [browser-security.md](browser-security.md) |
| Adds a dependency, build step, action, or base image | Supply chain | [supply-chain.md](supply-chain.md) |
| Opens a port, host, bucket, subdomain, or admin tool | Exposure, takeover | [server-hardening.md](server-hardening.md) |
| Calls an LLM or gives a model tools or data | Prompt injection, excessive agency | [llm-features.md](llm-features.md) |

## Think like the attacker: chains, not single bugs

Real compromises chain modest findings. Examples worth keeping in mind:

- An internal IP address in an error message, plus a link-preview feature, becomes SSRF to the cloud metadata service, then cloud credentials.
- A stored XSS in a support ticket fires in an admin console; the admin's session installs a plugin or edits a template, and the server runs attacker code.
- A guessed seasonal password on an exposed secondary login (forum, wiki, legacy portal without MFA) leads to private messages, a trusted-sender phishing link, and an unauthenticated internal build server.
- A deleted cloud resource leaves a dangling DNS record; the attacker claims it, then reads cookies scoped to the parent domain and passes a `*.example.com` CORS allowlist.
- A web shell as the app user reads plaintext database credentials from a config file, then shell history and SSH keys, then a neighboring server.

Design reviews should ask "if this component is compromised, what can it reach next?" and cut those paths: least privilege, segmentation, per-service credentials, no secrets on disk, egress filtering.

When rating findings, rate by what the attacker reaches next. A "low" finding that completes a chain is not low.

## Know your attack surface before attackers do

Attackers inventory your external assets passively first: Certificate Transparency logs, DNS enumeration and brute forcing, search engines for hosts (Shodan, Censys), public code (GitHub org and employee accounts, commit history), public buckets, JavaScript bundles and source maps, mobile apps, and old API versions. Keep an owned inventory and diff it on a schedule:

1. Export DNS zones, public IPs, load balancers, CDN distributions, and buckets from the providers; compare with the inventory. Every public endpoint has an owner and a reason.
2. Scan your own public ranges from outside (authorized) and alert on any new listener, including datastore ports (Redis 6379, MongoDB 27017, Elasticsearch 9200, Memcached 11211, Docker 2375/2376, Kubernetes 6443/10250).
3. Screenshot every web endpoint you own and review the gallery for forgotten staging sites, default pages, and admin tools (gowitness, EyeWitness).
4. Query Certificate Transparency (crt.sh) for your domains and look-alikes.
5. Check every CNAME for dangling targets (subdomain takeover).
6. Audit object storage for public access.
7. Scan the organization's repositories and history for secrets.
8. Check response headers for version leaks and confirm debug routes are closed.
9. Search breach and paste monitoring for your domains.

## Security requirements to state up front

For a new system, write down (and test) at least: who the users and roles are and what each may do; data classification and where each class may be stored and sent; authentication strength per role (which require phishing-resistant MFA); session lifetimes; rate limits and quotas; logging and alerting expectations; dependency and patching policy; and the ASVS 5.0 level you target (Level 1 as the minimum starting point for every app, Level 2 as the target for most applications, Level 3 for applications that need the highest assurance).
