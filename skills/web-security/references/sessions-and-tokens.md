# Sessions and tokens

Read when creating, storing, validating, refreshing, or ending sessions, or when issuing or verifying JWTs, OAuth access and refresh tokens, or other bearer tokens. Standards: ASVS 5.0 V7 (Session Management), V9 (Self-contained Tokens), V10 (OAuth and OIDC); RFC 8725 (JWT Best Current Practices, update pending as 8725bis); RFC 10017 (OAuth 2.0 for Browser-Based Applications); RFC 9700 (OAuth 2.0 Security BCP); NIST SP 800-63B-4 session requirements.

## Server-side sessions (default choice for web apps)

- Use the framework's session manager. Session IDs need at least 128 bits of CSPRNG entropy and carry no meaning.
- Deliver the ID in a cookie with `__Host-` prefix, `Secure`, `HttpOnly`, `SameSite=Lax` or `Strict`, `Path=/` (see [browser-security.md](browser-security.md)). Never in URLs, where it leaks through logs, history, and `Referer`.
- Session fixation: issue a new session ID at login, at privilege change (sudo mode, role switch, MFA completion), and at logout. Reject session IDs the server did not issue.
- Timeouts: an idle timeout and an absolute lifetime, both enforced on the server. Scale them to risk; for NIST AAL2, reauthenticate at least every 24 hours and after no more than 1 hour of inactivity; for AAL3, at most 12 hours overall and 15 minutes idle. Admin and financial apps use shorter limits.
- Logout destroys the server-side session, clears the cookie, and on sensitive apps sends `Clear-Site-Data`. Offer "sign out of all other sessions" and a list of active sessions with device and location.
- Invalidate all sessions on password change, password reset, MFA reset, account disable, and role reduction. Design the session store so this is one query (index sessions by user).
- Reauthenticate (password, passkey, or MFA) before sensitive actions: changing email, password, or MFA; adding payees or API keys; deleting the account; viewing secrets.
- Use context (IP, user agent, `Accept-Language` changes) as a risk signal that triggers reauthentication or ends the session for sensitive apps, not as a hard check that breaks mobile users. Infostealer malware copies session cookies off devices; short-lived sessions plus these checks limit the damage.
- Device Bound Session Credentials (DBSC) ship in Chrome on Windows (Chrome 146, April 2026, keys in the TPM), with macOS announced. The browser proves possession of a hardware-held key to refresh short-lived cookies, so stolen cookies stop working once they expire. Adopting it needs server changes (a `Secure-Session-Registration` header plus registration and refresh endpoints). Browsers without support fall back to ordinary cookies, so keep the other controls.
- If read-only leaks of the session store are in your threat model, store a lookup ID plus a SHA-256 hash of the secret part instead of the raw session token.
- Store session data server-side (Redis, database). Never store authorization decisions in a client-controlled cookie unless it is signed and you accept staleness until expiry.

## JWT and other self-contained tokens

A JWT cannot be revoked before expiry without server-side state. Use one only when stateless verification across services is the actual need; otherwise use opaque tokens with server-side lookup or introspection.

When you use JWTs:

- Verify with a maintained library (`jose`, `jsonwebtoken` with explicit options, PyJWT, `nimbus-jose-jwt`, `golang-jwt` with `WithValidMethods`).
- Pin the expected algorithm(s) on the verifier; never take the algorithm from the token header. Reject `alg: none`. Prevent RS/HS key confusion (an RSA public key used as an HMAC secret) by binding each key to one algorithm.
- Validate `exp`, `nbf`, `iss`, `aud` (your service, exactly), and `typ` where tokens of different kinds share keys (RFC 8725 explicit typing, for example `at+jwt` for access tokens per RFC 9068). Allow only small clock skew.
- Fetch keys from a fixed, configured JWKS URL over HTTPS. Never follow `jku`, `x5u`, or embedded `jwk` header values from the token itself. Treat `kid` as an untrusted lookup key (no file paths, no SQL).
- HMAC secrets need at least 256 bits of random data. Prefer asymmetric signing (Ed25519, ES256, PS256) when many services verify. RFC 9864 deprecates the JOSE identifier `EdDSA` in favor of `Ed25519`; verifiers may still need to accept the old name.
- Allowlist `alg` values case-sensitively, cap the PBES2 `p2c` iteration count, and cap JWE decompressed size, as the pending RFC 8725 update recommends.
- Keep access tokens short-lived (5 to 15 minutes). Put no secrets or sensitive personal data in the payload; it is only Base64URL encoded. Use JWE only when confidentiality is truly needed.
- Plan revocation: short lifetimes plus a denylist of `jti` values or a per-user "tokens valid after" timestamp for emergencies.
- Do not use JWTs as browser session cookies by default; a cookie-held opaque ID is simpler and revocable.

## OAuth 2.0 and OIDC tokens (client and resource server side)

- Authorization code with PKCE (S256) for all clients, including confidential ones. No implicit flow; no password grant.
- Access tokens are audience-restricted to one resource server; resource servers reject tokens minted for others.
- Prefer sender-constrained tokens for high-value APIs: DPoP (RFC 9449) or mutual-TLS bound tokens (RFC 8705), so a stolen token is useless without the private key.
- Refresh tokens for public clients (SPAs, mobile) must be sender-constrained or rotated on every use with reuse detection (if an old refresh token is presented, revoke the whole family).
- Use Pushed Authorization Requests (RFC 9126) for high-assurance flows so request parameters cannot be tampered with in the browser.
- Redirect URIs: exact string match; no open redirectors on any registered redirect URI host.
- Request minimal scopes; ask for incremental consent.
- Store tokens server-side (BFF pattern, ranked first by RFC 10017, then a token-mediating backend, then a browser-only client). If a SPA must hold tokens, keep them in memory, never in `localStorage`, use PKCE and rotated or sender-constrained refresh tokens, and assume XSS can still use them while the page is open. DPoP with a non-extractable WebCrypto key limits token exfiltration but not new token requests from injected script.
- OAuth 2.1 (still an IETF draft in late 2026) consolidates RFC 6749, RFC 9700, and RFC 10017. It requires PKCE for all clients and removes the implicit and password grants; following the rules above meets it.

## Review checks

- Confirm the session ID rotates at login and privilege change, and old IDs stop working (test with the pre-login cookie).
- Confirm logout and password reset end sessions server-side (replay the old cookie or token after logout).
- For JWTs: send a token with `alg: none`, a modified payload, an expired `exp`, the wrong `aud`, and a token signed by another key; every one must be rejected. Keep these as automated tests.
