# Authentication

Read when building or changing sign-up, login, logout, MFA, passkeys, password reset, account recovery, email or phone verification, SSO, or API keys. Session handling after login is in [sessions-and-tokens.md](sessions-and-tokens.md). Standards: NIST SP 800-63B-4 (final, July 2025); ASVS 5.0 V6 (Authentication); OWASP Top 10:2025 A07 (Authentication Failures); OWASP Authentication, Password Storage, Forgot Password, and MFA cheat sheets.

## Prefer not to build it

Use a maintained identity provider or framework module (your platform's auth library, an OIDC provider such as Keycloak, Auth0/Okta, Entra ID, Cognito, Clerk, Ory, or the framework's first-party auth) before writing login flows. If you must build it, follow every section below.

## How attackers get in

- **Credential stuffing**: replaying username/password pairs from other breaches. Works because users reuse passwords.
- **Password spraying**: a few common passwords (`Season+Year!`, `CompanyName1`) against many accounts, staying under per-account lockout thresholds. Often aimed at SSO portals, VPNs, webmail, and any login exposed to the internet.
- **User enumeration**: different responses, timings, or status codes for "no such user" versus "wrong password", and in sign-up and reset flows. Enumeration feeds spraying and phishing.
- **Phishing with reverse proxies**: a look-alike domain (typosquat or doppelganger) proxies your real login and captures the password and the session cookie, which defeats OTP-based MFA (SMS, email, TOTP, and push approval). Only origin-bound authenticators (WebAuthn/passkeys, smart cards) resist it.
- **MFA fatigue**: repeated push prompts until the user approves.
- **Recovery abuse**: weak security questions, reset tokens that do not expire, SIM swaps against SMS recovery, support staff social engineering.
- **Session theft by infostealer malware**: cookies and tokens copied from the victim's device bypass passwords and MFA entirely. Mitigate with short-lived, refreshable sessions, Device Bound Session Credentials where supported, reauthentication for sensitive actions, and server-side anomaly checks that end the session (see [sessions-and-tokens.md](sessions-and-tokens.md)).
- **Offline cracking**: after a database leak, fast or unsalted hashes fall to GPU cracking with wordlists and rules within hours.

## Passwords (NIST SP 800-63B-4)

- Minimum length: 15 characters when the password is the only factor; at least 8 when it is used only as part of MFA. Allow at least 64 characters.
- Accept all printable ASCII and Unicode, including spaces. Normalize Unicode with NFC (as 800-63B-4 specifies) before hashing, the same way at enrollment and verification. Do not truncate silently.
- No composition rules (required symbols, digits, mixed case) and no periodic forced changes. Force a change only on evidence of compromise.
- Reject passwords found in breach corpora, dictionaries, context words (service name, username), and repetitive or sequential strings. Use the Have I Been Pwned Pwned Passwords range API (k-anonymity, sends only a 5-character SHA-1 prefix) or a local copy.
- No password hints and no knowledge-based questions ("first pet").
- Allow paste and password managers (`autocomplete="current-password"` / `"new-password"`; do not block paste). Offer a show-password toggle.
- Store with Argon2id or another slow, salted KDF as described in [cryptography-and-secrets.md](cryptography-and-secrets.md).
- Changing the password requires the current password (or a recent reauthentication) and must invalidate other sessions on request.

## Multi-factor authentication

- Offer MFA for every account and require it for administrators, staff tools, and high-value actions. NIST 800-63B-4 requires AAL2 verifiers to offer a phishing-resistant option, and AAL3 to require one.
- Prefer, in order: passkeys / WebAuthn (synced passkeys are acceptable at AAL2; device-bound or hardware security keys for AAL3 and admins), then TOTP apps, then push with number matching. SMS and voice codes are restricted authenticators in NIST guidance (SIM swap, interception); offer them only as a fallback with risk acceptance. Email codes prove inbox access, not a second factor.
- Rate limit OTP attempts per account and per factor (a 6-digit code falls to about 1,000,000 tries; lock or slow after a small number of failures), make codes single-use, and bind each to the user and the login transaction.
- Prevent push fatigue: number matching, show location/app, limit prompt frequency, alert on denials.
- Store TOTP seeds encrypted; generate recovery codes with a CSPRNG, show once, store hashed, and allow regeneration.
- MFA enrollment and removal are sensitive actions: require recent reauthentication with an existing factor and notify the user out of band.

## Passkeys and WebAuthn

- Use a maintained library (SimpleWebAuthn, `webauthn4j`, `py_webauthn`, `go-webauthn`, the identity provider's support). Do not parse CBOR/COSE yourself.
- Verify the challenge (CSPRNG, single-use, short-lived, server-stored), the origin and RP ID, the user presence and user verification flags as your policy requires, and the signature counter or backup flags if your policy uses them.
- Support multiple passkeys per account, let users name and revoke them, and offer conditional UI (`autocomplete="username webauthn"`) for usernameless sign-in.
- Use WebAuthn Level 3 features (W3C Recommendation, August 2026) where supported: conditional create to upgrade password users to passkeys after sign-in, the Signal API to tell password managers about deleted or renamed credentials, and related origins instead of sharing an RP ID across unrelated domains.
- Account recovery must not quietly fall back to a weaker method that undoes the passkey's phishing resistance; require an equally strong path or a waiting period plus notification.

## Login flow

- Return the same message, status code, and approximate timing for unknown user, wrong password, and locked account ("Incorrect email or password"). Hash a dummy password when the user does not exist to equalize timing.
- Throttle by account, by source IP and network, and globally: exponential backoff or temporary lockout after repeated failures, with care that lockout itself does not become a denial-of-service tool against chosen users. Add bot detection or a CAPTCHA after suspicious volume. Detect spraying as many accounts failing from shared sources.
- Check new logins for risk signals (new device, impossible travel, known-bad IP ranges, breached password just used) and step up or notify.
- Regenerate the session ID on login (see sessions-and-tokens.md).
- Post-login redirects follow the open redirect rules in [browser-security.md](browser-security.md).
- Log every success, failure, lockout, MFA change, and password change without logging the password or OTP (see [logging-and-errors.md](logging-and-errors.md)).

## Sign-up and verification

- Do not reveal whether an email is registered: on sign-up with an existing email, respond the same way and send that address a "you already have an account" email.
- Verify email ownership with a single-use, expiring token before treating the address as trusted (for SSO linking, password reset, or invitations).
- Normalize identifiers consistently (case, Unicode, and for email, only what the provider actually treats as equivalent) and enforce uniqueness on the normalized form to prevent duplicate or confusable accounts.
- Rate limit and bot-protect sign-up and any endpoint that sends email or SMS (SMS pumping fraud is costly).

## Password reset and account recovery

- Generate reset tokens with at least 128 bits of CSPRNG output, store only a hash, make them single-use, expire them quickly (15 to 60 minutes), and invalidate outstanding tokens when one is used or the password changes.
- Respond identically whether the account exists.
- Build the reset link from a configured canonical base URL. Never from the request `Host` or `X-Forwarded-Host` header, which allows reset-link poisoning.
- Send the token in the URL path or query only for the email link; on landing, move it out of the URL (POST it, then redirect) and set `Referrer-Policy: no-referrer` so it does not leak to third-party resources.
- After reset: invalidate all sessions, require MFA if enrolled (a reset must not bypass MFA), and notify the user.
- Changing the account email or phone requires reauthentication and notification to the old address.

## SSO, OAuth, and OIDC login

- Use authorization code flow with PKCE for every client type; never implicit flow or resource owner password credentials (RFC 9700, the OAuth 2.0 Security Best Current Practice, January 2025).
- Validate `state` (CSRF) and the OIDC `nonce`, the ID token signature, `iss`, `aud`, `exp`, and `iat`. Use the `iss` authorization response parameter (RFC 9207) or distinct redirect URIs per provider to prevent mix-up attacks.
- Register exact redirect URIs; never wildcard or prefix matching.
- Link an external identity to an existing local account only when the provider asserts a verified email you trust (`email_verified` from a provider that owns the domain) and preferably after the user signs in to the local account. Account takeover by "Sign in with X using the victim's email" is common.
- Key users by the provider's stable subject (`iss` + `sub`), not by email.
- SAML: use a maintained library, validate signatures over the asserted element (XML signature wrapping), restrict algorithms, check audience, recipient, and timestamps, and prevent assertion replay.
- For browser-based apps, follow RFC 10017 (OAuth 2.0 for Browser-Based Applications, August 2026): prefer the backend-for-frontend (BFF) pattern, where the server holds tokens and the browser holds only an `HttpOnly` session cookie.

## API keys and machine credentials

- Generate keys with at least 128 bits of entropy and a recognizable prefix (enables secret scanning, for example `myapp_live_...`). Show once; store only a hash (SHA-256 is fine for high-entropy keys).
- Scope keys to permissions and environments, support multiple active keys for rotation, record last use, and expire unused keys.
- Accept keys only in a header, never in the URL.
- Prefer OAuth client credentials with short-lived tokens, or workload identity, for service-to-service calls.

## Review checks

- Diff responses and timings for valid versus invalid usernames in login, sign-up, and reset.
- Confirm throttling exists and is keyed beyond the IP address.
- Confirm reset links use a configured base URL, tokens are hashed and expire, and reset does not bypass MFA.
- Confirm the session ID changes at login and all sessions end on password reset.
- Write negative tests: wrong password, reused reset token, expired token, OTP brute force, MFA bypass by skipping the second step (hit post-login URLs directly after step one).
