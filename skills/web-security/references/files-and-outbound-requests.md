# Files, paths, and server-side requests

Read when code accepts uploads, serves or reads files by name, builds file paths, processes documents or images, unpacks archives, fetches URLs, renders link previews, sends webhooks, imports from URLs, or generates PDFs or screenshots from HTML. Standards: ASVS 5.0 V5 (File Handling) and V1 (Encoding and Sanitization) for SSRF; OWASP Top 10:2025 A01 (Broken Access Control, which now includes SSRF); OWASP API Top 10 2023 API7; CWE-22, CWE-73, CWE-434, CWE-918, CWE-409.

## Path traversal and file access

- Never map user input to a filesystem path, template name, or module path. Store files under generated identifiers (UUID or content hash) and keep the user's original file name only as metadata.
- When a path must include user input, use an allowlist lookup (`{"terms": "docs/terms.pdf"}[name]`). If that is impossible: canonicalize (`path.resolve`, `os.path.realpath`, `Path.toRealPath`, `filepath.Clean` then `filepath.Rel`), then verify the result is inside the base directory (compare against `base + separator`, not a bare prefix, so `/srv/uploads-evil` does not pass for `/srv/uploads`). Reject absolute paths, `..` segments, null bytes, backslashes on POSIX, and drive letters, after decoding. Resolve symlinks.
- Go 1.24 and later offers `os.Root` and Java offers `Path.normalize` plus `startsWith` on real paths; use platform-safe primitives where they exist.
- Framework helpers like `res.sendFile` require the `root` option; Flask's `send_from_directory` and Django's `FileResponse` with a validated path are safe patterns. `res.render(req.query.page)` and `include` with user data are file inclusion bugs.
- Run the app with a read-only code directory so a file write cannot replace code or templates.

## File uploads

Attackers use uploads to get code execution (a script in a web-served folder, a template the server later renders, an image library exploit), stored XSS (HTML or SVG served from your origin), XXE (Office documents and SVG are XML), malware distribution, zip bombs, and storage exhaustion.

- Allowlist extensions and check content by magic bytes (file signature), not the client `Content-Type`. Map allowed types to the extension you assign; do not keep the user's extension.
- Limit size at the proxy and in the app; limit count per user; for images limit pixel dimensions (decompression bombs) before decoding.
- Store outside the web root and outside any template, include, or module path, ideally in object storage with a private bucket.
- Serve user files from a separate, cookieless origin (for example `usercontent.example-cdn.com`) or with `Content-Disposition: attachment`, a fixed safe `Content-Type`, `X-Content-Type-Options: nosniff`, and `Content-Security-Policy: sandbox` / `default-src 'none'`. Never serve uploaded HTML or SVG inline from your main origin.
- Re-encode images (strip metadata, convert to a canonical format) with a patched library in an isolated worker. Image and document processors (ImageMagick, Ghostscript, LibreOffice, ExifTool, PDF libraries) have had remote code execution bugs; keep them patched, apply restrictive policies (ImageMagick `policy.xml` disabling risky coders), and run them in sandboxed, network-isolated workers with timeouts.
- Scan for malware where users share files with each other.
- Archives: check entry names for traversal ("zip slip") before extracting (in Python call `tarfile` extraction with `filter='data'` explicitly; it is the default only from 3.14), cap total uncompressed size, entry count, and compression ratio, and never follow symlinks inside archives.
- Pre-signed upload URLs: restrict content type, size (`content-length-range`), key prefix, and expiry; validate the object after upload before using it.
- Authorize downloads per file (see [access-control.md](access-control.md)); guessable or sequential file URLs are IDOR.

## Server-side request forgery (SSRF)

A feature that fetches a user-supplied URL makes requests from inside your network: to loopback-only admin services, internal APIs, databases with HTTP interfaces, cloud metadata endpoints (credential theft), and local files through `file://`. Typical features: avatar or image from URL, link previews and unfurling, URL import, webhooks, OAuth or OIDC discovery with user-supplied issuers, PDF and screenshot renderers, XML and SVG processing, and LLM tools that browse. Responses that differ in size or timing let attackers port-scan internally even when the body is never returned (blind SSRF). Low-severity findings such as internal IP disclosure become useful steps in an SSRF chain.

Controls, strongest first:

1. **Avoid fetching arbitrary URLs.** Allowlist destination hosts when the feature allows (for example only your CDN or specific partner APIs).
2. **Isolate the fetcher.** Run outbound fetching in a separate service or through an egress proxy (for example Smokescreen) whose network policy denies private, loopback, link-local, and metadata ranges. This does not depend on parsing correctness.
3. **Validate in the app when open fetching is required:**
   - Parse with a real URL parser. Allow only `https` (and `http` if necessary) and ports 443/80. Reject user info (`user:pass@`).
   - Resolve the hostname yourself and allow only globally routable unicast addresses (for IPv6, only `2000::/3`), rather than maintaining a denylist. Anything loopback, private, link-local (including 169.254.169.254 metadata), carrier-grade NAT, unspecified, reserved, multicast, or broadcast is refused. Treat any IPv6 address that embeds an IPv4 address (IPv4-mapped `::ffff:0:0/96`, IPv4-compatible `::/96`, NAT64 `64:ff9b::/96`, 6to4 `2002::/16`) by its embedded IPv4 address. Use a maintained IP classification library rather than hand-written range checks. Check the numeric address, not the hostname text, because decimal, octal, hex, and shortened IP forms and DNS names that resolve internally bypass string checks.
   - Connect to the validated IP (pin it) to defeat DNS rebinding between check and use, while sending the original `Host` and SNI.
   - Disable automatic redirects, or re-validate every hop.
   - Set short timeouts, a maximum response size, and an allowlist of response content types.
   - Return only derived data (title, dimensions), not the raw body or detailed errors.
   - Libraries that help: in Node, `request-filtering-agent` (3.2.2 or later) or `ssrf-req-filter`, set as both the HTTP and HTTPS agent; neither covers the built-in `fetch` (undici) or a custom DNS `lookup`. In Go, a `net.Dialer.Control` hook that checks the final IP. Verify that a library checks the resolved IP at connect time and covers redirects, and pin and patch it: these libraries have had bypass CVEs. Prefer an egress proxy when you can.
4. **Protect what SSRF could reach.** On AWS, set the account-level instance metadata default to IMDSv2 and turn on IMDSv2 enforcement; set the hop limit to 1 explicitly when containers should not reach instance credentials (IMDSv2-only AMIs default to 2); disable the metadata service where unused. GCP and Azure metadata require special headers, which only stops attackers who cannot set headers. Give instance and workload roles least privilege. Internal services authenticate every request; "only reachable from localhost" is not authentication. Network policy denies the app tier access to services it does not use.
5. **Webhooks you send** to customer URLs follow all of the above, plus per-tenant rate limits and signed payloads.

HTML-to-PDF and headless browsers: render with JavaScript disabled where possible, block `file://` and private network requests in the browser's request interception, run in a sandbox with no credentials, and sanitize the HTML first.

## Review checks

- Search for `fetch(`, `axios`, `requests.get`, `urllib`, `http.Get`, `HttpClient`, `curl_exec`, `open-uri` (`URI.open`), and `file_get_contents` with variable URLs; and for `sendFile`, `readFile`, `open(`, `Path.of`, `include`, `render(` with variable paths.
- Keep a table-driven unit test of SSRF validator inputs: `http://127.0.0.1`, `http://2130706433`, `http://0x7f.1`, `http://[::1]`, `http://[::ffff:127.0.0.1]`, `http://[::127.0.0.1]`, `http://[64:ff9b::a9fe:a9fe]`, `http://169.254.169.254/`, `http://metadata.google.internal`, `file:///etc/passwd`, `gopher://`, a hostname you control that resolves to 10.0.0.1, and an allowed host that redirects to a private address. Every case must be rejected.
- Keep upload tests for: wrong magic bytes with an allowed extension, `../` in file names, an SVG with script, an XML document type declaration in a DOCX, an oversized image header, and a zip slip archive.
