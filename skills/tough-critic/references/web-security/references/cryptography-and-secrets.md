# Cryptography, transport, and secrets

Read when code hashes passwords, encrypts or signs data, generates tokens, configures TLS, or handles keys, credentials, or connection strings. Standards: ASVS 5.0 V11 (Cryptography), V12 (Secure Communication), V13 (Configuration), V14 (Data Protection); OWASP Top 10:2025 A04.

## Rules that never bend

- Do not write cryptographic primitives, modes, padding, or protocols. Use a maintained high-level library: libsodium (or a binding), Google Tink, the platform's vetted API (Web Crypto, Java JCA with AEAD, .NET `System.Security.Cryptography`, Go `crypto/*`, Python `cryptography`).
- Choose by purpose, not by name recognition. Hashing is not encryption; encoding (Base64, hex) is neither.
- Every secret value, key, and token comes from a CSPRNG: `crypto.randomBytes`/`crypto.getRandomValues`, Python `secrets`, Java `SecureRandom`, Go `crypto/rand`. Never `Math.random`, `random`, `rand()`, timestamps, UUIDv1, or sequential IDs for anything an attacker must not guess. Do not use any UUID as a bearer secret (reset, invitation, or share links, session IDs): RFC 9562 says UUIDs must not be used as security capabilities, and UUIDv7 embeds a timestamp. Generate 128 or more bits from the CSPRNG instead. A random UUID as a record identifier is fine, but it is not an authorization check.
- Compare secrets (MACs, tokens, API keys, reset codes) with a constant-time function: `crypto.timingSafeEqual`, `hmac.compare_digest`, `MessageDigest.isEqual`, `subtle.ConstantTimeCompare`.
- Keep algorithm and parameter choices in one place, versioned, so they can be upgraded (crypto agility). Store the algorithm identifier and parameters with each hash or ciphertext.

## Algorithm choices (2026)

| Purpose | Use | Avoid |
| --- | --- | --- |
| Password storage | Argon2id (minimum m=19 MiB, t=2, p=1, or m=46 MiB, t=1, p=1); scrypt (N=2^17, r=8, p=1) if Argon2id is unavailable; bcrypt (cost 10 or more, 72-byte input limit, pre-hash only with a documented scheme) for legacy; PBKDF2-HMAC-SHA-256 at 600,000 iterations when FIPS-140 is required | MD5, SHA-1, SHA-256 alone, any fast hash, unsalted or reversibly encrypted passwords |
| Symmetric encryption | AES-256-GCM or ChaCha20-Poly1305 (AEAD) with a unique nonce per key; XChaCha20-Poly1305 when nonces are random and volume is high | ECB, CBC without a MAC, homegrown encrypt-then-MAC, reused nonces, DES/3DES, RC4 |
| Integrity of data you issue | HMAC-SHA-256 or better with a dedicated key | Plain hashes as MACs, `hash(secret + data)` |
| Signatures | Ed25519; ECDSA P-256 with a vetted library; RSA-PSS 3072-bit or larger | RSA PKCS#1 v1.5 for new designs, DSA, keys under 2048 bits |
| Key agreement | X25519, ECDH P-256; hybrid X25519MLKEM768 in TLS where the stack supports it | Static DH, export-grade groups |
| General hashing | SHA-256, SHA-512, SHA-3, BLAKE2/BLAKE3 | MD5 and SHA-1 for any security purpose |
| Key derivation from a key | HKDF | Ad hoc concatenation and hashing |

Post-quantum: NIST finalized ML-KEM (FIPS 203), ML-DSA (FIPS 204), and SLH-DSA (FIPS 205) in August 2024. Browsers (Chrome 131, Firefox 132, Safari 26) and current TLS libraries (OpenSSL 3.5 and later, BoringSSL, rustls with the default aws-lc-rs provider, Go 1.24 and later) negotiate hybrid X25519MLKEM768 key exchange, now standardized as RFC 10024. Follow NIST IR 8547 (final, October 2026) for the timeline to retire RSA and elliptic-curve key establishment and signatures. Enable it where your terminator supports it; it protects today's traffic from later decryption. Inventory long-lived signatures and stored ciphertext so they can migrate.

## Passwords specifically

- Hash on the server with a unique per-password salt (the libraries above do it). An optional pepper (a secret key held outside the database, such as in an HSM or secret manager) adds protection if the database leaks; version it so it can rotate.
- Tune cost so a hash takes roughly 100 to 500 ms on production hardware, and cap concurrent hashing to prevent CPU exhaustion through the login endpoint.
- Rehash on next successful login when parameters or algorithms change.
- Cracking is fast and cheap: offline attackers with GPU rigs and large wordlists recover most fast-hashed or short passwords within hours. Slow hashing buys time; length and breached-password screening (see authentication.md) do the rest.

## Data at rest

- Classify data first (credentials, secrets, personal data, payment data, health data) and decide what you need to store at all. Data you never store cannot leak.
- Encrypt sensitive fields at the application layer when database or backup access is plausible to attackers or insiders; volume or disk encryption alone only covers stolen media.
- Use envelope encryption: data keys encrypt records, a key-encryption key in a KMS or HSM encrypts data keys. Rotate KEKs and keep the ability to decrypt old versions.
- Tokenize or truncate payment card data; let a PCI DSS v4.0.1 compliant provider hold the PAN when possible.
- Exclude secrets and personal data from caches, search indexes, analytics events, logs, and error trackers.

## Transport (TLS)

- HTTPS everywhere, including internal service-to-service calls, health endpoints that return data, and webhooks. Redirect HTTP to HTTPS only at the edge for browsers; APIs should refuse plain HTTP rather than redirect, since the request already leaked.
- Protocols: TLS 1.3 preferred, TLS 1.2 minimum. TLS 1.0 and 1.1 are deprecated (RFC 8996). For TLS 1.2 allow only ECDHE key exchange with AEAD ciphers (AES-GCM, ChaCha20-Poly1305). Use the TLSRef Configurator (https://configurator.tlsref.org, successor to Mozilla's SSL Configuration Generator) "intermediate" profile, or "modern" when every client supports TLS 1.3.
- Certificates: automate issuance and renewal with ACME (certbot, Caddy, Traefik, cert-manager, Apache `mod_md`). Maximum public certificate lifetimes are shrinking under CA/Browser Forum ballot SC-081: 200 days from 15 March 2026, 100 days from 15 March 2027, and 47 days from 15 March 2029. Manual renewal will not keep up. Use an ACME client that supports ACME Renewal Information (ARI, RFC 9773) instead of a fixed renewal interval; Let's Encrypt moves its default to 64-day certificates in February 2027 and 45-day certificates in February 2028. Alert on expiry anyway.
- Revocation: Let's Encrypt ended OCSP in 2025 and browsers rely on CRL-based mechanisms (such as CRLite and CRLSets) and short lifetimes. Do not build designs that depend on OCSP stapling.
- HSTS: `Strict-Transport-Security: max-age=63072000; includeSubDomains`, adding `preload` only after every subdomain serves HTTPS. Add CAA DNS records naming your CAs. Monitor Certificate Transparency logs (crt.sh, a CT monitoring service) for certificates you did not request.
- Validate certificates in every client you write. Never ship `verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify: true`, or a trust-all `TrustManager`, including in "temporary" code. Pin only with a backup pin and a rotation plan; prefer CT monitoring over pinning for web clients.
- Use mutual TLS or a service mesh identity (SPIFFE/SPIRE) for service-to-service authentication inside zero-trust networks. Issue client certificates from a private CA; public CAs such as Let's Encrypt stopped issuing certificates with the client-authentication EKU in 2026.

## Secrets management

Attackers search source repositories, commit history, container images, CI logs, mobile bundles, front-end JavaScript, and public cloud storage for keys, because one leaked credential often skips every other control.

- Never commit secrets, including in tests, sample configs, notebooks, or `.env` files. Add `.env*` to `.gitignore`, keep a `.env.example` with placeholders, and run secret scanning in pre-commit (gitleaks, trufflehog, detect-secrets) and on the hosting platform (GitHub secret scanning with push protection, GitLab secret detection).
- Store secrets in a secret manager (AWS Secrets Manager, GCP Secret Manager, Azure Key Vault, HashiCorp Vault, Doppler, 1Password Secrets Automation) and inject them at runtime. Kubernetes `Secret` objects are only base64 encoded; enable encryption at rest or use an external secrets operator.
- Prefer short-lived, identity-based credentials over static keys: cloud workload identity (IAM roles for service accounts, GCP Workload Identity, Azure managed identities), OIDC federation from CI (GitHub Actions `id-token: write` to cloud roles), Vault dynamic database credentials.
- Scope every credential to the least privilege and the one service that needs it. Separate credentials per environment; production secrets never appear in development or CI for pull requests.
- Anything shipped to a browser or mobile app is public. Only publishable keys belong there (for example a Stripe publishable key or a restricted, origin-locked map key). Back-end calls that need a secret go through your server.
- When a secret leaks: revoke and rotate first, then purge history (`git filter-repo`) and caches. Rewriting history alone is not remediation, because clones and forks keep the old value. Check the provider's access logs for use of the leaked value.
- Keep secrets out of URLs, logs, error messages, crash reports, and process arguments (visible in `ps`). Redact them in structured logging.

## Review checks

- Search the diff for `md5`, `sha1`, `Math.random`, `ECB`, `verify=False`, `rejectUnauthorized`, `InsecureSkipVerify`, hard-coded keys, and private key headers (`-----BEGIN`).
- Confirm the nonce or IV strategy for each encryption call and that keys come from a KMS or secret manager.
- Confirm TLS settings with `testssl.sh` or SSL Labs against the deployed endpoint, not the config file alone.
