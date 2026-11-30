# Browser-side security: XSS, headers, CORS, CSRF, cookies

Read when rendering user-influenced content, writing front-end code, setting response headers or cookies, adding cross-origin calls, embedding or being embedded, or using `postMessage`, WebSockets, or redirects. Standards: ASVS 5.0 V1 (Encoding and Sanitization) and V3 (Web Frontend Security); OWASP Top 10:2025 A05 (Injection) and A02 (Security Misconfiguration); CWE-79, CWE-352, CWE-1021, CWE-601, CWE-942.

## Cross-site scripting (XSS)

XSS lets an attacker run script as your origin: read the DOM and any token in JavaScript-accessible storage, act as the user, deliver a keylogger or fake login, and pivot to internal admin tools. Blind (stored) XSS is especially dangerous: a payload submitted through a public form fires later in an internal support or admin console where the victim has high privilege.

Types: reflected (request to response), stored (persisted then rendered, including in admin views, emails, PDFs, and logs viewers), DOM-based (client code moves a source such as `location`, `document.referrer`, `postMessage` data, or `window.name` into a sink), and mutation XSS (sanitized markup that the parser later reinterprets).

Defenses, in order:

1. **Let the framework encode.** React, Angular, Vue, Svelte, Razor, Jinja2/Django, ERB, Thymeleaf, and Go `html/template` escape text by default. Keep autoescaping on; never disable it globally.
2. **Avoid the escape hatches**, or treat each as a review item: `dangerouslySetInnerHTML`, `v-html`, `[innerHTML]` with `bypassSecurityTrust*`, `{{{ }}}` / `|safe` / `mark_safe` / `Html.Raw` / `raw`, `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, jQuery `.html()`/`$()` with strings, `eval`, `new Function`, `setTimeout(string)`, and `srcdoc`.
3. **Encode for the exact output context** when you write markup yourself: HTML body, HTML attribute (always quoted), JavaScript string (prefer passing data via `JSON` in a `<script type="application/json">` block or a `data-` attribute, then `JSON.parse`), CSS (avoid putting user data in CSS), and URL (encode components with `encodeURIComponent`). One encoder does not fit all contexts.
4. **Validate URLs before using them in `href`, `src`, `action`, `formaction`, or redirects**: parse with `new URL()`, allow only `https:` (and `http:`/`mailto:` if needed); reject `javascript:`, `data:`, and `vbscript:`. React 16.9 to 18 only warn on `javascript:` URLs; React 19 replaces them in `href`, `src`, `action`, and `formAction` with a URL that throws. Neither filters `data:` URLs or values passed to `location`, `window.open`, or direct DOM writes, so validate the scheme yourself.
5. **Sanitize when you must accept HTML** (rich text, Markdown output): DOMPurify on the client or server (with jsdom), or the language's maintained equivalent (`nh3`/ammonia for Python and Rust, OWASP Java HTML Sanitizer, `bluemonday` for Go, `HtmlSanitizer` for .NET). Use an allowlist of tags and attributes. Sanitize at output time, after any Markdown rendering, and keep the sanitizer updated. The native HTML Sanitizer API (`Element.setHTML()`) ships in Chrome 146 and Firefox 148 but not yet in Safari; feature-detect it and keep DOMPurify as the fallback. Never pass untrusted input to `setHTMLUnsafe()`.
6. **Server-side rendering of state**: when serializing data into a page for hydration, escape `<`, `>`, `&`, U+2028, and U+2029 (use `serialize-javascript` or the framework's built-in), or `</script>` in user data closes your script block.
7. **Defense in depth**: a strict Content Security Policy and Trusted Types (below), `HttpOnly` session cookies, and keeping tokens out of `localStorage`.

Non-HTML sinks also need encoding: SVG uploads, Markdown, PDF generators that render HTML, email templates, CSV exports (prefix cells starting with `=`, `+`, `-`, `@`, tab, or carriage return with `'` to stop formula injection), and HTTP headers (strip CR/LF).

## Content Security Policy (CSP Level 3)

Use a strict, nonce- or hash-based policy. Domain allowlists are routinely bypassed through JSONP endpoints and script gadgets on allowed CDNs.

```
Content-Security-Policy:
  script-src 'nonce-{random-per-response}' 'strict-dynamic' https: 'unsafe-inline';
  object-src 'none';
  base-uri 'none';
  frame-ancestors 'none';
  form-action 'self';
  require-trusted-types-for 'script';
  report-to csp-endpoint;
  report-uri https://example.com/csp-reports
```

- `https:` and `'unsafe-inline'` are ignored by browsers that understand `'strict-dynamic'` and nonces; they are fallbacks for very old browsers only.
- Generate a fresh CSPRNG nonce (at least 128 bits) per response; never reuse or derive it from request data. Static sites can use hashes (`'sha256-...'`) instead.
- Remove inline event handlers (`onclick=`) and `javascript:` URLs; nonces do not cover them.
- Roll out with `Content-Security-Policy-Report-Only` and a `Reporting-Endpoints` header, fix violations, then enforce. Keep monitoring reports in production.
- Avoid `'unsafe-eval'`; if a library forces it, isolate that library.
- Keep `report-uri` beside `report-to` until every browser you support handles `report-to` (Firefox added it in version 149).
- Trusted Types (`require-trusted-types-for 'script'`) makes DOM sinks such as `innerHTML` reject plain strings, so DOM XSS becomes a type error. It is Baseline (Chrome 83, Firefox 148, Safari 26), so enforcement now applies in every current browser: roll it out in `Content-Security-Policy-Report-Only` first, fix violations, then enforce. Define a small number of reviewed policies.
- Set CSP as a response header, not a `<meta>` tag, so `frame-ancestors` and reporting work.

## Security response headers

| Header | Value | Purpose |
| --- | --- | --- |
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains` (+`preload` when ready) | Forces HTTPS, prevents SSL stripping |
| `Content-Security-Policy` | Strict policy above | Script injection containment, framing control |
| `X-Content-Type-Options` | `nosniff` | Stops MIME sniffing of uploads and responses |
| `Referrer-Policy` | `strict-origin-when-cross-origin` or `no-referrer` | Keeps paths and tokens in URLs from leaking |
| `Permissions-Policy` | Disable unused features, e.g. `camera=(), microphone=(), geolocation=(), payment=()` | Limits powerful APIs (the header is enforced by Chromium; also set `allow` on iframes) |
| `Cross-Origin-Opener-Policy` | `same-origin` (or `same-origin-allow-popups` for OAuth popups) | Severs `window.opener`, mitigates XS-Leaks and Spectre-class attacks |
| `Cross-Origin-Resource-Policy` | `same-origin` (or `same-site`) on private resources | Stops other sites embedding your responses |
| `Cross-Origin-Embedder-Policy` | `require-corp` (all browsers) or `credentialless` (Chromium and Firefox only) when you need cross-origin isolation | Required for `SharedArrayBuffer` and high-resolution timers |
| `X-Frame-Options` | `DENY` | Legacy clickjacking protection for old browsers; CSP `frame-ancestors` supersedes it |
| `Cache-Control` | `no-store` on responses with personal or session data | Keeps sensitive pages out of shared and browser caches |
| `Integrity-Policy` | `blocked-destinations=(script)` (start with `Integrity-Policy-Report-Only`) | Requires Subresource Integrity on every script; check current browser support |

Remove or neutralize: `X-XSS-Protection` (set `0` or omit; the old auditor introduced vulnerabilities), `Server` and `X-Powered-By` version banners, and `Public-Key-Pins` (obsolete). Check headers on error pages, redirects, static files, and API responses too; frameworks often skip them on errors.

## Cookies

- Session cookies: `Set-Cookie: __Host-session=...; Path=/; Secure; HttpOnly; SameSite=Lax` (or `Strict` for sensitive apps without cross-site entry points). The `__Host-` prefix requires `Secure`, `Path=/`, and no `Domain`, which blocks subdomains from setting or overwriting it.
- Prefer `__Host-Http-session` where supported (Chrome 140, Firefox 143; Safari still enforces the `__Host-` rules): the `__Http-` and `__Host-Http-` prefixes require `HttpOnly` and guarantee the cookie came from `Set-Cookie`, so script (including XSS) cannot plant or overwrite it.
- Always set `SameSite` explicitly. Only Chromium defaults to `Lax`; Firefox and Safari default to `None`.
- Do not set `Domain` unless you need sharing across subdomains; any compromised or user-controlled subdomain can then read or overwrite the cookie.
- `SameSite=None` requires `Secure` and reopens CSRF; use it only for real cross-site needs (embedded widgets) and combine it with token-based CSRF defense. Partitioned cookies (CHIPS, `Partitioned`; Chrome, Firefox, and Safari 26.2) suit third-party embeds. Chrome abandoned third-party cookie deprecation in 2025, but Firefox and Safari still block or partition third-party cookies.
- Store session identifiers, not data. Signed cookies (for example Rails, Express `cookie-session`) are readable by the user and replayable until expiry; encrypt them if they hold anything private and keep them small.
- Prefer `HttpOnly` cookies over `localStorage` or `sessionStorage` for session tokens; any XSS can read web storage.

## CSRF

A cross-site request forgery makes the victim's browser send an authenticated, state-changing request to your site.

- Never change state on `GET` or `HEAD`.
- Use the framework's CSRF protection (synchronizer token or signed double-submit cookie bound to the session) for every state-changing request authenticated by cookies, including JSON endpoints and logout.
- `SameSite=Lax` or `Strict` on session cookies is a strong layer, not the whole defense: it does not stop same-site attacks from sibling subdomains, and `Lax` permits top-level `GET` navigations.
- Check `Sec-Fetch-Site` (Fetch Metadata) on the server: allow `same-origin` (and `none` for user-initiated navigations); reject unsafe methods from `cross-site`, and from `same-site` unless you trust every sibling subdomain. Always fall back to `Origin` verification against an allowlist when the header is absent.
- Speculative loading issues real `GET` requests: exclude logout, add-to-cart, and OTP-sending URLs from speculation rules, defer side effects when `Sec-Purpose: prefetch` is present, and allow inline rules in CSP only with a nonce, hash, or `'inline-speculation-rules'`.
- Custom request headers (for example `X-Requested-With`) only help when CORS blocks cross-origin preflighted requests; do not rely on them alone.
- APIs authenticated only by an `Authorization` bearer header (not cookies) are not exposed to classic CSRF.
- Login CSRF exists: protect the login form too.

## CORS

CORS relaxes the same-origin policy; it never adds protection.

- Default: no CORS headers. Add them only for origins that must call you from a browser.
- Allowlist exact origins from configuration. Never reflect the request `Origin` header back, never trust `null`, and never match with `endsWith`/`includes`/unanchored regular expressions (`evil-example.com`, `example.com.evil.net`).
- `Access-Control-Allow-Credentials: true` only with specific origins (browsers reject it with `*`, and reflection recreates the hole).
- Add `Vary: Origin` when the response differs by origin, so caches do not serve one origin's CORS headers to another.
- Restrict allowed methods and headers; keep preflight cache (`Access-Control-Max-Age`) modest.
- Chrome's Local Network Access permission (Chrome 142 and later) prompts before a public site can reach loopback or private-network addresses; other browsers have no equivalent. Development servers and local agents must still validate `Origin` and `Host` and require authentication, because a granted permission or another browser bypasses the prompt.

## Clickjacking and framing

- `Content-Security-Policy: frame-ancestors 'none'` (or a list of allowed embedding origins), plus `X-Frame-Options: DENY` for legacy browsers.
- Pages that must be embeddable should avoid one-click sensitive actions; require confirmation inside the frame.

## Redirects and navigation

- Open redirects (`/login?next=https://evil.example`) power phishing and OAuth token theft. Accept only relative paths that start with a single `/` (reject `//`, `/\`, and backslashes), or map to an allowlist of named destinations.
- Use `rel="noopener noreferrer"` on `target="_blank"` links to untrusted sites (modern browsers imply `noopener`, older ones do not), and COOP for the page.

## postMessage, WebSockets, and other channels

- `postMessage`: always pass an explicit `targetOrigin` (never `"*"` with sensitive data), and in the listener check `event.origin` against an exact allowlist before reading `event.data`. Treat the data as untrusted input.
- WebSockets: browsers do not apply CORS to the handshake. Validate the `Origin` header on upgrade, authenticate the connection (cookie plus CSRF-style check, or a short-lived token sent after connect rather than in the URL), authorize every message, and rate limit messages. This prevents cross-site WebSocket hijacking.
- Server-Sent Events and long polling follow normal CORS and auth rules.
- Service workers: serve the script from your origin with a narrow scope; a compromised service worker persists after the XSS is fixed. Provide a kill switch (`Clear-Site-Data: "storage"` or an unregistering worker).
- On logout, send `Clear-Site-Data: "cache", "cookies", "storage"` where appropriate.

## XS-Leaks and cache attacks

- Cross-site leaks infer state (logged in, search has results) through timing, frame counts, error events, or cache probing. Mitigate with `SameSite` cookies, COOP, CORP, Fetch Metadata checks on sensitive endpoints, and identical responses for "not found" versus "forbidden" where existence is sensitive.
- Web cache deception: a CDN caches `/account/profile.css` because of the extension while the app serves the private profile. Cache only by explicit rules, honor `Cache-Control: no-store`, and make the app return 404 for unexpected path suffixes.
- Web cache poisoning: unkeyed inputs (such as `X-Forwarded-Host`) change a cached response. Do not use unvalidated forwarded headers to build URLs, and key caches on every input that alters output.

## Review checks

- Grep for escape hatches listed above and for `postMessage`, `addEventListener('message'`, `Access-Control-Allow-Origin`, `SameSite=None`, `localStorage.setItem` with tokens, and redirect parameters (`next`, `return`, `redirect`, `url`, `continue`).
- Load the page with DevTools: confirm CSP has no violations, cookies carry `Secure`/`HttpOnly`/`SameSite`/`__Host-`, and headers appear on error responses.
- Run Mozilla Observatory (MDN HTTP Observatory) or `securityheaders` checks on the deployed site and the CSP Evaluator on the policy.
