# Standards map and OpenCRE

Read when you need the authoritative requirement behind a control, want to cite a standard in a finding or PR, need to check coverage against ASVS or the OWASP Top 10, or want to look up a topic not covered in this skill.

## OpenCRE

[OpenCRE](https://opencre.org) (Open Common Requirement Enumeration, an OWASP project, https://owasp.org/projects/opencre) links each security topic to the matching sections of many standards at once: OWASP ASVS, OWASP Top 10, OWASP Cheat Sheets, OWASP Proactive Controls, the Web Security Testing Guide, CWE, CAPEC, NIST 800-53, NIST 800-63, NIST SSDF, ISO 27001, PCI DSS, the Cloud Controls Matrix, and OWASP's AI and LLM guidance. Use it to go from "what am I protecting against" to "how to implement it" (Cheat Sheet), "how to verify it" (ASVS, WSTG), and "what weakness it is" (CWE).

How to use it while developing:

1. Search by words, not standard IDs: `https://opencre.org/search/<topic words>` or `https://opencre.org/rest/v1/text_search?text=<words>`. Searches for `CWE-79` or `V5.3.5` return nothing; search `cross site scripting` or `output encoding`.
2. Open the CRE: `https://opencre.org/cre/<CRE-ID>` (for example `https://opencre.org/cre/064-808`). Read its parents and children; fine-grained CREs carry the ASVS and CWE links, parent CREs carry the Top 10 and NIST links.
3. Use the linked Cheat Sheet for implementation, the ASVS requirement for verification, and the CWE in findings.
4. Compare two standards with Map Analysis: `https://opencre.org/map_analysis`, or `https://opencre.org/rest/v1/map_analysis?standard=ASVS&standard=CWE`.
5. For automation, the REST API (`/rest/v1/id/<CRE-ID>`, `/rest/v1/name/<name>`, `/rest/v1/standard/<Name>`, OpenAPI spec at `/rest/v1/openapi.yaml`) returns JSON. Send a normal User-Agent; some default library agents are blocked. A local MCP server lives in the OpenCRE GitHub repository.
6. There is also an LLM chat interface over the CRE data at `https://opencre.org/chatbot`; verify its answers against the linked standards.

**Version caveat (checked 2026-11-30):** OpenCRE maps ASVS **4.0.3** and OWASP Top 10 **2021** only, and Proactive Controls 2018. It does not yet map ASVS 5.0 or the OWASP Top 10:2025. The ASVS IDs in the table below are therefore 4.0.3 IDs; ASVS 5.0 renumbered requirements, so look up the 5.0 equivalent in the ASVS 5.0 document when citing it. Recheck coverage on the OpenCRE site before relying on this caveat.

## Topic to CRE (verified against OpenCRE)

| Topic | CRE | ASVS 4.0.3 | CWE | OpenCRE Cheat Sheet link | This skill |
| --- | --- | --- | --- | --- | --- |
| Input validation, allowlist | [031-447](https://opencre.org/cre/031-447) | V5.1.3 | 20 | Mass Assignment | injection-and-parsing |
| Schema validation of structured data | [653-242](https://opencre.org/cre/653-242) | V5.1.4 | 20 | Mass Assignment | injection-and-parsing |
| Validation on a trusted service layer | [848-711](https://opencre.org/cre/848-711) | V1.5.3 | 602 | Abuse Case | injection-and-parsing |
| Context-specific output encoding | [064-808](https://opencre.org/cre/064-808) | V5.3.5 | 89 | XSS Prevention, DOM XSS Prevention, Injection Prevention, SQL Injection Prevention, Query Parameterization | browser-security, injection-and-parsing |
| XSS escaping | [366-835](https://opencre.org/cre/366-835) | V5.3.3 | 79 | XSS Prevention, DOM XSS Prevention | browser-security |
| JavaScript / JSON injection | [607-671](https://opencre.org/cre/607-671) | V5.3.6 | 830 | XSS Prevention | browser-security |
| SQL injection (parameterization) | [732-873](https://opencre.org/cre/732-873) | V5.3.4 | 89 | Query Parameterization | injection-and-parsing |
| OS command injection | [857-718](https://opencre.org/cre/857-718) | V5.3.8 | 78 | OS Command Injection Defense | injection-and-parsing |
| LDAP injection | [531-558](https://opencre.org/cre/531-558) | V5.3.7 | 90 | LDAP Injection Prevention | injection-and-parsing |
| Template injection | [422-005](https://opencre.org/cre/422-005) | V5.2.5 | 94 | none | injection-and-parsing |
| Dynamic code execution (eval) | [317-743](https://opencre.org/cre/317-743) | V5.2.4 | 95 | none | injection-and-parsing |
| Deserialization (group) | [836-068](https://opencre.org/cre/836-068) | none | none | (Top 10 2021 A08) | injection-and-parsing |
| Avoid deserialization of untrusted data | [831-563](https://opencre.org/cre/831-563) | V5.5.3 | 502 | Deserialization | injection-and-parsing |
| XXE / restrict XML parsing | [764-507](https://opencre.org/cre/764-507) | V5.5.2 | 611 | XML External Entity Prevention, XML Security | injection-and-parsing |
| Open redirect allowlist | [232-217](https://opencre.org/cre/232-217) | V5.1.5 | 601 | Mass Assignment (as OpenCRE lists it) | browser-security |
| File upload type validation | [175-235](https://opencre.org/cre/175-235) | V12.2.1 | 434 | File Upload | files-and-outbound-requests |
| Upload size and count limits | [463-820](https://opencre.org/cre/463-820) | V12.1.3 | 770 | File Upload | files-and-outbound-requests |
| Store and serve uploads safely | [384-344](https://opencre.org/cre/384-344) | V1.12.2 | 646 | none | files-and-outbound-requests |
| Path traversal (file name metadata) | [675-168](https://opencre.org/cre/675-168) | V12.3.1 | 22 | none | files-and-outbound-requests |
| SSRF (group) | [028-728](https://opencre.org/cre/028-728) | none | none | (Top 10 2021 A10) | files-and-outbound-requests |
| SSRF allowlist sources and sinks | [814-322](https://opencre.org/cre/814-322) | V12.6.1 | 918 | SSRF Prevention | files-and-outbound-requests |
| Authentication (group) | [633-428](https://opencre.org/cre/633-428) | none | none | (Top 10 2021 A07) | authentication |
| Password storage | [622-203](https://opencre.org/cre/622-203) | V2.4.1 | 916 | Password Storage | authentication, cryptography-and-secrets |
| Breached password check | [576-651](https://opencre.org/cre/576-651) | V2.1.7 | 521 | none | authentication |
| Brute-force protection | [802-056](https://opencre.org/cre/802-056) | V2.2.1 | 307 | Authentication | authentication |
| Strong MFA (not SMS/email) | [354-752](https://opencre.org/cre/354-752) | V2.2.2 | 304 | Authentication | authentication |
| Secure credential recovery | [581-525](https://opencre.org/cre/581-525) | V2.5.6 | 640 | Forgot Password | authentication |
| Credential stuffing | [455-885](https://opencre.org/cre/455-885) | none | none | Credential Stuffing Prevention | authentication |
| Session management (group) | [177-260](https://opencre.org/cre/177-260) | none | none | (Top 10 2021 A01, A07) | sessions-and-tokens |
| New session token after login | [002-630](https://opencre.org/cre/002-630) | V3.2.1 | 384 | Session Management | sessions-and-tokens |
| Session timeout | [065-782](https://opencre.org/cre/065-782) | V3.3.2 | 613 | Session Management | sessions-and-tokens |
| Session token entropy | [704-530](https://opencre.org/cre/704-530) | V3.2.2 | 331 | Session Management | sessions-and-tokens |
| No session token in URL | [402-133](https://opencre.org/cre/402-133) | V3.1.1 | 598 | none | sessions-and-tokens |
| Cookie `Secure` / `HttpOnly` / `SameSite` | [688-081](https://opencre.org/cre/688-081), [804-220](https://opencre.org/cre/804-220), [342-055](https://opencre.org/cre/342-055) | V3.4.1-3 | 614, 1004, 1275 | Session Management, CSRF Prevention | browser-security |
| Stateless tokens (JWT) | [483-883](https://opencre.org/cre/483-883) | V3.5.3 | 345 | JSON Web Token for Java, REST Security | sessions-and-tokens |
| Access control (group) | [724-770](https://opencre.org/cre/724-770) | none | none | (Top 10 2021 A01) | access-control |
| Server-side access control | [650-560](https://opencre.org/cre/650-560) | V4.1.1 | 602 | Access Control, Authorization Testing Automation | access-control |
| IDOR / object-level authorization | [304-667](https://opencre.org/cre/304-667) | V4.2.1 | 639 | IDOR Prevention | access-control |
| Least privilege | [368-633](https://opencre.org/cre/368-633) | V4.1.3 | 285 | Access Control | access-control |
| Fail-safe access control | [166-151](https://opencre.org/cre/166-151) | V4.1.5 | 285 | Access Control | access-control |
| Centralized access control | [117-371](https://opencre.org/cre/117-371) | V1.4.4 | 284 | none | access-control |
| Mass assignment | [042-550](https://opencre.org/cre/042-550) | V5.1.2 | 915 | Mass Assignment | access-control |
| Business flow sequence | [534-605](https://opencre.org/cre/534-605) | V11.1.1 | 841 | none | access-control |
| Business logic limits | [660-867](https://opencre.org/cre/660-867) | V11.1.5 | 841 | none | access-control |
| CSRF for authenticated functions | [060-472](https://opencre.org/cre/060-472) | V4.2.2 | 352 | CSRF Prevention | browser-security |
| CORS allowlist | [316-272](https://opencre.org/cre/316-272) | V14.5.3 | 346 | none | browser-security |
| Content Security Policy | [257-668](https://opencre.org/cre/257-668) | V14.4.3 | 1021 | Content Security Policy | browser-security |
| Clickjacking | [480-071](https://opencre.org/cre/480-071) | V14.4.7 | 1021 | Content Security Policy | browser-security |
| HSTS | [036-147](https://opencre.org/cre/036-147) | V14.4.5 | 523 | Content Security Policy (as OpenCRE lists it) | browser-security |
| Subresource integrity | [577-260](https://opencre.org/cre/577-260) | V14.2.3 | 829 | Vulnerable Dependency Management | supply-chain |
| Cryptography (group) | [170-772](https://opencre.org/cre/170-772) | none | none | (Top 10 2021 A02) | cryptography-and-secrets |
| Approved algorithms | [742-431](https://opencre.org/cre/742-431) | V6.2.2 | 327 | Cryptographic Storage, Key Management | cryptography-and-secrets |
| Crypto agility | [122-287](https://opencre.org/cre/122-287) | V6.2.4 | 326 | Cryptographic Storage | cryptography-and-secrets |
| Secure random numbers | [542-488](https://opencre.org/cre/542-488) | V6.3.1 | 338 | none | cryptography-and-secrets |
| Disable insecure TLS versions | [248-646](https://opencre.org/cre/248-646) | V9.1.3 | 326 | Transport Layer Protection, TLS Cipher String | cryptography-and-secrets |
| Verify TLS certificates | [430-636](https://opencre.org/cre/430-636) | V9.2.1 | 295 | none | cryptography-and-secrets |
| Secrets manager | [340-375](https://opencre.org/cre/340-375) | V6.4.1 | 798 | Key Management | cryptography-and-secrets |
| No secrets in code | [774-888](https://opencre.org/cre/774-888) | V2.10.4 | 798 | none | cryptography-and-secrets |
| Encrypt personal data at rest | [482-866](https://opencre.org/cre/482-866) | V6.1.1 | 311 | User Privacy Protection | cryptography-and-secrets |
| Generic error messages | [612-435](https://opencre.org/cre/612-435) | V7.4.1 | 210 | none | logging-and-errors |
| Disable debug mode in production | [208-805](https://opencre.org/cre/208-805) | V14.3.2 | 497 | Error Handling | logging-and-errors |
| Log security events | [184-284](https://opencre.org/cre/184-284) | V7.1.3 | 778 | none | logging-and-errors |
| Encode input before logging | [048-612](https://opencre.org/cre/048-612) | V7.3.1 | 117 | Logging | logging-and-errors |
| No credentials in logs | [067-050](https://opencre.org/cre/067-050) | V7.1.1 | 532 | none | logging-and-errors |
| GraphQL query cost limits | [268-088](https://opencre.org/cre/268-088) | V13.4.1 | 770 | none | api-security |
| Automation abuse / rate limits | [630-573](https://opencre.org/cre/630-573) | V11.1.4 | 770 | Abuse Case | api-security |
| Component inventory | [863-521](https://opencre.org/cre/863-521) | V14.2.5 | none | Vulnerable Dependency Management | supply-chain |
| Pipeline checks for insecure components | [053-751](https://opencre.org/cre/053-751) | V1.14.3 | 1104 | none | supply-chain |
| Configuration (group) | [486-813](https://opencre.org/cre/486-813) | none | none | (Top 10 2021 A05) | server-hardening |

OpenCRE has no dedicated CRE (as of the check date) for NoSQL injection, OAuth/OIDC flows and PKCE, JWT algorithm confusion, deny-by-default routing, SBOMs, general API rate limiting, or WAF and virtual patching. For those, use the references in this skill and the OWASP Cheat Sheet Series directly (OAuth 2.0, JSON Web Token, NoSQL Security, GraphQL, CORS, Virtual Patching, Software Supply Chain Security cheat sheets).

## Current standards (2026)

**OWASP Top 10:2025** (2021 mapping in parentheses): A01 Broken Access Control (absorbs 2021 A10 SSRF); A02 Security Misconfiguration (2021 A05); A03 Software Supply Chain Failures (expands 2021 A06 Vulnerable and Outdated Components); A04 Cryptographic Failures (2021 A02); A05 Injection, including XSS (2021 A03); A06 Insecure Design (2021 A04); A07 Authentication Failures (2021 A07); A08 Software or Data Integrity Failures (2021 A08); A09 Security Logging and Alerting Failures (2021 A09); A10 Mishandling of Exceptional Conditions (new).

**OWASP ASVS 5.0** (May 2025) chapters: V1 Encoding and Sanitization; V2 Validation and Business Logic; V3 Web Frontend Security; V4 API and Web Service; V5 File Handling; V6 Authentication; V7 Session Management; V8 Authorization; V9 Self-contained Tokens; V10 OAuth and OIDC; V11 Cryptography; V12 Secure Communication; V13 Configuration; V14 Data Protection; V15 Secure Coding and Architecture; V16 Security Logging and Error Handling; V17 WebRTC. Levels: L1 (baseline), L2 (most applications), L3 (high assurance). Requirement IDs are `<chapter>.<section>.<requirement>` with no `V` prefix (for example `6.2.1`); cite the version as `v5.0.0-6.2.1` because numbering differs from 4.0.3. Level 1 is the minimum starting point for every app, Level 2 the target for most applications, and Level 3 for applications needing the highest assurance.

**Other references used in this skill:** OWASP API Security Top 10 2023; OWASP Top 10 for LLM Applications 2026; OWASP Top 10 for Agentic Applications 2026; NIST SP 800-63B-4 (July 2025); RFC 10017 OAuth 2.0 for Browser-Based Applications (August 2026); RFC 10024 hybrid X25519MLKEM768 for TLS; W3C WebAuthn Level 3; MCP specification (2026-07-28); RFC 9700 OAuth 2.0 Security Best Current Practice (January 2025); RFC 8725 JWT Best Current Practices; RFC 9449 DPoP; CSP Level 3; OWASP Cheat Sheet Series; OWASP Web Security Testing Guide v4.2; CWE Top 25 (2025); CISA Known Exploited Vulnerabilities catalog; SLSA v1.2; NIST SSDF SP 800-218; CVSS v4.0.
