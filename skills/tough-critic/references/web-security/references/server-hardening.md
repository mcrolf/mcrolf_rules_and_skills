# Web server, proxy, WAF, and deployment hardening

Read when changing web server or reverse proxy configuration (Apache httpd, nginx, Caddy, Envoy, a cloud load balancer or CDN), container images, Kubernetes manifests, infrastructure as code, DNS, cloud storage, or WAF rules, or when exposing any new host or port. Standards: OWASP Top 10:2025 A02 (Security Misconfiguration); ASVS 5.0 V13 (Configuration); CIS Benchmarks (Apache HTTP Server 2.4, NGINX, Docker, Kubernetes, cloud foundations).

## Principles that have held for twenty years

- **Least privilege.** The server process runs as a dedicated unprivileged account with no login shell. It can read code and content but not write them. Logs, configuration, and secrets are not readable by the web process unless required.
- **Default deny.** Start closed, then open what the application needs: filesystem paths, HTTP methods, modules, ports, origins, outbound hosts.
- **Minimize surface.** Load only the modules and features in use. Every module is a parser and a configuration option an attacker can reach.
- **Do not leak.** No version banners, directory listings, default pages, sample applications, stack traces, or stray files (`.git`, `.env`, backups, source maps).
- **The edge is not the application.** A firewall passes ports 80 and 443; TLS protects the wire, not the logic; a WAF cannot understand authorization or business rules. Fix vulnerabilities in the app; use edge controls as depth and as a stopgap.
- **Same configuration everywhere.** Run hardened settings in development, CI, and staging, so security settings do not first meet the app in production and get disabled in a hurry.

## Process isolation and images

- Containers: minimal or distroless base pinned by digest; `USER` non-root; read-only root filesystem with explicit writable volumes (`tmpfs` with size limits for scratch); drop all Linux capabilities and add back only what is needed (`CAP_NET_BIND_SERVICE` rarely; bind high ports behind a proxy instead); `no-new-privileges`; default seccomp profile; no privileged mode, host networking, host PID, host path mounts, or Docker socket.
- Kubernetes: enforce Pod Security Admission `restricted` (it requires `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `seccompProfile.type: RuntimeDefault`, and `capabilities.drop: [ALL]`); add `readOnlyRootFilesystem: true` and `hostUsers: false` (user namespaces, GA in Kubernetes 1.36) through manifests or a policy engine, since Pod Security Admission does not check them. The community ingress-nginx controller was retired in March 2026 and receives no security fixes; migrate to a Gateway API implementation or another maintained controller. NetworkPolicies that default-deny ingress and egress per namespace; service accounts without token automount unless needed; RBAC least privilege; secrets encrypted at rest.
- Systemd services: `User=`/`DynamicUser=`, `NoNewPrivileges=yes`, `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateTmp=yes`, `ReadWritePaths=` limited, `CapabilityBoundingSet=`.
- No compilers, package managers, shells, `curl`/`wget`, or build tools in runtime images. Attackers who achieve code execution use them to fetch second stages.
- Ship only the built artifact. Exclude tests, fixtures, sample apps, documentation consoles, `.git`, and development dependencies.
- Patch the OS layer and runtime by rebuilding images on a schedule, not by patching running containers.

## Apache httpd 2.4 baseline

```apache
ServerTokens Prod
ServerSignature Off
TraceEnable Off
Timeout 60
RequestReadTimeout header=20-40,MinRate=500 body=20,MinRate=500
LimitRequestBody 10485760
LimitRequestFields 50
LimitRequestLine 8190
LimitRequestFieldSize 8190

<Directory />
    Options None
    AllowOverride None
    Require all denied
</Directory>

<Directory "/srv/app/public">
    Options -Indexes -Includes -ExecCGI -FollowSymLinks -MultiViews
    AllowOverride None
    <RequireAll>
        Require all granted
        Require method GET HEAD POST OPTIONS
    </RequireAll>
</Directory>

# Never serve dotfiles, VCS directories, backups, or environment files
<FilesMatch "(^\.|\.(bak|old|orig|swp|sql|log|ini|env|map)$|~$)">
    Require all denied
</FilesMatch>
<DirectoryMatch "/\.(git|svn|hg)">
    Require all denied
</DirectoryMatch>

Header always set Strict-Transport-Security "max-age=63072000; includeSubDomains"
Header always set X-Content-Type-Options "nosniff"
Header always unset X-Powered-By
Header unset X-Powered-By

SSLProtocol -all +TLSv1.2 +TLSv1.3
SSLHonorCipherOrder off
SSLSessionTickets off
```

- Use `Require` (mod_authz_core). `Order`, `Allow`, and `Deny` are 2.2 syntax and only work through `mod_access_compat`.
- Disable modules you do not use (`apachectl -M` to list): typically `mod_autoindex`, `mod_status` and `mod_info` (or restrict to localhost or an admin network with `Require ip`), `mod_userdir`, `mod_include` (SSI), `mod_cgi`, `mod_speling`, `mod_dav`. Fuzzy URL matching (`mod_speling`, `MultiViews`) also lets attackers mutate paths to dodge filters.
- `AllowOverride None` stops uploaded or stray `.htaccess` files from loosening policy.
- Use `mod_reqtimeout` against slow-request attacks (Slowloris) and the event MPM with `MaxRequestWorkers` sized by load testing.
- Automate certificates with `mod_md` (ACME). Generate TLS settings from the TLSRef Configurator (https://configurator.tlsref.org, the successor to Mozilla's SSL Configuration Generator), which enables hybrid post-quantum key exchange (`X25519MLKEM768`) where OpenSSL 3.5 or later is available.
- If the app uses `mod_rewrite` in directory context (front controllers), use `+SymLinksIfOwnerMatch` instead of `-FollowSymLinks`; with both off, directory-context rewrites fail with 403.
- Pin `ServerName` and set `UseCanonicalName On` so self-referencing URLs never come from the client `Host` header. Add a default virtual host that rejects unknown hosts.
- Never enable `ProxyRequests On` (forward proxy) on a production server; reverse proxying uses `ProxyPass` with `ProxyRequests Off`.
- Run `apachectl configtest` in CI and track the CIS Apache HTTP Server 2.4 Benchmark for the remaining items.

## nginx baseline

```nginx
http {
    server_tokens off;
    client_max_body_size 10m;
    client_header_timeout 15s;
    client_body_timeout 15s;
    send_timeout 15s;
    keepalive_timeout 15s;
    large_client_header_buffers 4 8k;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers off;
    # ssl_session_tickets off is only needed before nginx 1.23.2 or without a shared ssl_session_cache
    add_header_inherit merge;   # nginx 1.29.3+; see the note below

    limit_req_zone $binary_remote_addr zone=auth:10m rate=10r/m;

    # Reject requests for hosts you do not serve
    server {
        listen 80 default_server;
        return 444;
    }
    server {
        listen 443 ssl default_server;
        ssl_reject_handshake on;
    }

    server {
        listen 443 ssl;
        server_name app.example.com;

        location ~ /\.(?!well-known/) { deny all; }

        location = /login {
            limit_req zone=auth burst=5 nodelay;
            proxy_pass http://app;
        }
    }
}
```

- By default, `add_header` directives in a `location` block replace all `add_header` directives inherited from `server` and `http`. On nginx 1.29.3 and later (stable 1.30+), set `add_header_inherit merge;` at `http` level so location headers add to the inherited security headers; on older versions repeat the headers in each location or use an include file. Add `always` so headers appear on error responses.
- `alias` with a location that lacks a trailing slash (`location /static { alias /srv/static/; }`) allows path traversal to a sibling directory; match the trailing slashes.
- `autoindex off` (the default); `disable_symlinks on` where users can create files.
- Do not pass user-controlled values into `proxy_pass` targets or `X-Accel-Redirect` without validation.

nginx can obtain certificates itself with the `ngx_http_acme_module`, or use certbot. Caddy enables automatic HTTPS and sane TLS by default; still add headers, limits, and host restrictions. Managed load balancers and CDNs need the same review: TLS policy, header rules, origin access, WAF mode, and logging.

## Reverse proxies and the request path

- **Trust forwarded headers only from your own proxies.** `X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host`, and `Forwarded` are client-settable. Configure the exact proxy hops or addresses (Express `app.set('trust proxy', <hops or CIDRs>)`, Django `SECURE_PROXY_SSL_HEADER` only behind a proxy that overwrites it, Rails `config.action_dispatch.trusted_proxies`, Spring `server.forward-headers-strategy`). Otherwise attackers spoof IPs to dodge rate limits and spoof scheme or host to poison URLs.
- **Strip internal headers at the edge.** Remove inbound headers your stack treats as trusted (`X-User-Id`, `X-Internal-Auth`, `X-Middleware-Subrequest`, `X-Original-URL`, `X-Rewrite-URL`) so clients cannot inject them.
- **HTTP request smuggling (desync).** Front end and back end disagreeing about where a request ends lets attackers prepend data to other users' requests, poison caches, and bypass front-end controls. Use HTTP/2 (or HTTP/3) end to end where possible, rather than downgrading to HTTP/1.1 between proxy and origin; keep every proxy and server patched; reject requests carrying both `Content-Length` and `Transfer-Encoding`, duplicate or malformed length headers, or obsolete line folding; and normalize at the edge. nginx speaks HTTP/2 to upstreams since 1.29.4 (`proxy_http_version 2;`) and Apache has `mod_proxy_http2`; ask your CDN or load balancer vendor whether it speaks HTTP/2 to origins. Where the upstream hop must stay HTTP/1.1, enable every normalization and validation option at both tiers, reject bodies on `GET`, `HEAD`, and `OPTIONS`, consider disabling upstream connection reuse (nginx enables upstream keepalive by default since 1.29.7), and scan regularly with PortSwigger's HTTP Request Smuggler.
- **Host header validation.** Accept only configured host names (Django `ALLOWED_HOSTS`, Rails `config.hosts`, a default server that rejects others). Host header attacks poison password reset links, cache entries, and routing.
- **Path normalization differences** between proxy and app (`..;/` on Java servers, encoded slashes, double URL decoding, case differences) bypass path-based access rules at the proxy. Enforce authorization in the app; at the proxy, normalize before matching and reject ambiguous encodings.

## WAF and virtual patching

A web application firewall is a tripwire and a stopgap, never the control that makes an application safe. Signature rules for XSS and SQL injection are always bypassable through encodings and context tricks.

- **Engine and rules today:** OWASP Core Rule Set (CRS) 4.x on ModSecurity (now an OWASP project, after Trustwave ended its stewardship in July 2024; v2 for Apache, libmodsecurity v3 for nginx) or OWASP Coraza (Go, CRS-compatible, embeds in Caddy, Envoy, and Go services), or a cloud WAF (Cloudflare, AWS WAF, Azure Front Door, Google Cloud Armor, Akamai, Fastly) with managed rules.
- **Roll-out:** start in detection-only (`SecRuleEngine DetectionOnly`) with anomaly scoring, review the logs, write narrow rule exclusions for false positives scoped to the specific URL and parameter, then block. Raise the paranoia level only with tuning capacity.
- **Normalize like the backend does** before matching: URL and Unicode decoding, path normalization, null byte removal, case folding. Reject invalid encodings and malformed UTF-8 rather than repairing them. Know whether your backend decodes twice.
- **Positive model for small, stable surfaces:** schema validation at an API gateway (OpenAPI request validation) blocks unexpected fields, types, and methods with far fewer bypasses than signatures.
- **Virtual patch recipe** when an advisory lands before you can patch: confirm you run the affected version (your SBOM answers this); extract the exploit's shape (path, parameter, method, length, characters); write a rule scoped to that path and parameter only; test with a harmless request of the same shape and a legitimate request; deploy; then patch for real and remove the rule. A route disable or feature flag is often faster and safer than a WAF rule.
- When a rule blocks something, read the log to confirm which rule fired and why; blocks for the wrong reason hide gaps.
- Response inspection (blocking stack traces or card numbers in responses) is a last-resort leak detector; fix the source.

## Rate limiting and denial of service

- Volumetric floods are handled upstream (CDN, cloud DDoS protection). The server cannot absorb them.
- Application-layer limits belong at the edge (nginx `limit_req`/`limit_conn`, Envoy local and global rate limits, CDN rules, API gateway quotas) and in the app for per-user and per-tenant logic (see [api-security.md](api-security.md)).
- Known weaknesses: per-process counters undercount; shared NAT and mobile carrier IPs cause collateral blocking; attackers rotate IPs (residential proxies, IPv6) and user agents. Key limits on account, session, API key, and behavior, not only IP. Block temporarily with expiry and log every block.
- Timeouts at every hop (client, proxy, app, database), request size caps per route, and cancellation of work when clients disconnect.

## Cloud and infrastructure as code

- Object storage: account-level block public access on; access through a CDN with origin access control or short-lived signed URLs; bucket-owner-enforced ownership (ACLs disabled); versioning and data-event logging on buckets that feed code, templates, or scripts to your pages. A world-writable bucket that serves JavaScript is remote code execution in your users' browsers.
- Metadata services: require IMDSv2 (session tokens, hop limit 1) on AWS and disable IMDS where unused; least-privilege instance and workload roles so stolen credentials do little.
- Network: datastores, caches, queues, admin interfaces, and CI never have public IPs; security groups and firewall rules reference sources by group, not `0.0.0.0/0`; default-deny egress from app tiers with an allowlist (including DNS through a resolver you control).
- Scan IaC in CI (Checkov, Trivy config scanning, tfsec rules in Trivy, KICS, cloud provider policy tools) and fail on public buckets, open security groups, unencrypted stores, IMDSv1, and wildcard IAM.
- Separate accounts or projects per environment; production access is break-glass, logged, and time-bound.

## Domains, DNS, and email

- Registrar and DNS provider accounts use phishing-resistant MFA and registry lock for primary domains; DNSSEC where your provider supports it.
- Subdomain takeover: a DNS record pointing at a deleted cloud resource (bucket, app platform, CDN, GitHub Pages) lets anyone claim it and serve content on your hostname, steal parent-domain cookies, and satisfy `*.example.com` allowlists. Delete the DNS record before the resource, create the resource before the record, and scan for dangling records on a schedule.
- CAA records name the certificate authorities allowed to issue; monitor Certificate Transparency for unexpected certificates, including on look-alike domains.
- Email: SPF, DKIM, DMARC at `p=reject` (after monitoring), MTA-STS and TLS-RPT. Register obvious look-alike domains and monitor new registrations (dnstwist) for phishing infrastructure.
- Publish `/.well-known/security.txt` (RFC 9116) with a contact and an expiry date.

## Admin and internal tools

Attackers often skip the app entirely and walk into an exposed admin tool: unauthenticated Jenkins script consoles, Tomcat Manager with default credentials, Kubernetes dashboards, database admin UIs, Spring Boot Actuator, Grafana, or a forgotten staging site.

- No admin, CI/CD, monitoring, or datastore interface is reachable from the internet. Put them behind an identity-aware proxy or VPN with SSO and phishing-resistant MFA, and restrict by network.
- Authentication and CSRF protection on internal tools too. "Only reachable internally" fails when an employee's browser is turned into a proxy by a malicious page or a stored XSS, or when an SSRF bug exists.
- Remove sample applications and default accounts; disable code-executing consoles (Jenkins script console for non-admins, Actuator write endpoints, `phpMyAdmin`, Adminer) in production.
- Staging and preview environments get production-grade authentication, or sit behind SSO; obscure host names are found through Certificate Transparency and DNS enumeration within days.

## Review checks

- Diff exposed hosts and ports against an inventory after every infrastructure change.
- `curl -sI` each public host: no version banners, security headers present, HSTS on, unknown `Host` rejected.
- Request `/.git/HEAD`, `/.env`, `/server-status`, `/actuator`, source maps, and backup file names; each must return 404 or 403.
- Run `testssl.sh` or SSL Labs, a header scanner, and the relevant CIS Benchmark check (CIS-CAT, `kube-bench`, `docker-bench-security`).
