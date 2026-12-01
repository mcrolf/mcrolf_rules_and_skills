# Dependencies, builds, and CI/CD

Read when adding or updating a dependency, changing a lockfile, Dockerfile, build script, CI workflow, or release process. Standards: OWASP Top 10:2025 A03 (Software Supply Chain Failures) and A08 (Software or Data Integrity Failures); ASVS 5.0 V15 (Secure Coding and Architecture); SLSA v1.2 (Build and Source tracks); NIST SSDF (SP 800-218).

Attackers increasingly compromise what you install instead of what you wrote: maintainer account takeovers and malicious releases on npm and PyPI (including self-propagating worms in 2025 that stole tokens from developer machines and CI), typosquats and slopsquats (names an LLM hallucinates), poisoned GitHub Actions tags (the tj-actions/changed-files compromise of March 2025 dumped CI secrets; in March 2026 the Trivy and KICS scanner actions had their tags repointed to credential stealers, which then poisoned PyPI releases of LiteLLM and Telnyx), and exposed build servers such as Jenkins with script consoles.

## Choosing and adding a dependency

- Prefer the platform or an existing dependency. Every new package adds its whole transitive tree to your attack surface.
- Before adding: confirm the exact package name and publisher (no typosquats or hallucinated names), check maintenance (recent releases, issue response), adoption, OpenSSF Scorecard, known advisories (OSV.dev, GitHub Advisory Database), install scripts, and the license.
- Pin through a committed lockfile (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `poetry.lock`, `uv.lock`, `Cargo.lock`, `go.sum`, `Gemfile.lock`). Install in CI with the frozen form (`npm ci`, `pnpm install --frozen-lockfile`, `pip install --require-hashes`, `uv sync --locked`).
- Block install-time scripts by default and allowlist the few that need them: npm 12 and later do this by default (`allowScripts` in `package.json`, managed with `npm install-scripts approve`; on npm 11.16+ opt in with `strict-allow-scripts`); pnpm 10 and later do it by default (pnpm 11 `allowBuilds`, earlier `onlyBuiltDependencies`); otherwise set `ignore-scripts=true` with explicit rebuilds. In CI use `npm ci --strict-allow-scripts` so a skipped build fails loudly. Install scripts are the usual malware entry point.
- Allow git and tarball URL dependencies only where needed and never transitively (npm `allow-git=none` and `allow-remote=none`, the npm 12 defaults; pnpm `blockExoticSubdeps`, on by default in pnpm 11).
- Add a cooldown of a few days before adopting new releases, so compromised versions are usually caught and pulled before you install them: npm `min-release-age=3` (days, npm 11.10+), pnpm `minimumReleaseAge` (minutes; 1440 by default since pnpm 11), Yarn `npmMinimalAgeGate`, Bun `minimumReleaseAge`, uv `exclude-newer = "7 days"`, pip `--uploaded-prior-to P3D`, Renovate `minimumReleaseAge`, Dependabot `cooldown`. Apply security patches faster, after confirming the fix version is legitimate.
- Use scoped or private registries with namespace reservation to prevent dependency confusion; configure the package manager so internal names never resolve from the public registry.

## Keeping dependencies current

- Run software composition analysis in CI (`npm audit`, `pnpm audit`, `pip-audit`, `osv-scanner`, `govulncheck`, `cargo audit`, Dependabot, Renovate, Snyk, Trivy). Fail the build on known-exploited or critical reachable vulnerabilities; triage the rest with reachability and the CISA KEV catalog and EPSS scores.
- Patch base images and runtimes too: language runtimes, OS packages, web servers, and framework versions all ship security releases. Track end-of-life dates (endoflife.date) and plan upgrades before support ends.
- Generate an SBOM (CycloneDX or SPDX, meeting CISA's 2026 Minimum Elements for an SBOM) for each release artifact and keep it with the artifact so you can answer "are we affected?" within minutes when an advisory lands.
- Watch for framework-level critical advisories that change your architecture assumptions, for example the 2025 Next.js middleware authorization bypass (CVE-2025-29927) and the React Server Components remote code execution (CVE-2025-55182). Subscribe to your framework's security channel.

## Build and release integrity

- Build in CI from a clean checkout, never from a developer laptop. Make builds reproducible where the ecosystem allows.
- Sign artifacts and container images (Sigstore cosign, npm provenance, PyPI attestations) and verify signatures and provenance at deploy time (admission controllers such as Kyverno or Sigstore policy-controller).
- Publish packages with trusted publishing (OIDC from CI to npm or PyPI) instead of long-lived tokens, and require 2FA (preferably WebAuthn) on registry and source-hosting accounts. On npm, classic tokens were revoked in December 2025; combine trusted publishing with staged publishing (`npm stage publish`) so each release waits for a maintainer's 2FA approval, and keep any remaining granular write token short-lived.
- Generate build provenance (GitHub Artifact Attestations with `actions/attest-build-provenance`) and verify it for what you consume (`gh attestation verify`, `npm audit signatures`). Treat a dependency that stops publishing with provenance as a red flag: pnpm `trustPolicy: no-downgrade` fails the install, and PyPI shows "Loss of Provenance".
- Aim for SLSA Build Level 2 or 3: hosted build platform, signed provenance, builds isolated from each other.
- Container images: minimal or distroless bases pinned by digest, non-root user, no secrets in layers (use build secrets, not `ARG` or `ENV`), scanned before push.

## CI/CD pipelines

- Lock every GitHub Action, including the ones composite actions call: use GitHub's workflow lockfile (`gh actions-lock`, enforced with the Require lockfile policy), or at minimum pin to full commit SHAs and enforce SHA pinning in the Actions policy; let Dependabot or Renovate update them. Pinning prevents silent changes but does not make an action safe, so read it before adopting it. Publish your own actions as immutable releases.
- Set `permissions:` explicitly at workflow or job level, starting from `contents: read`. Grant `id-token: write` only to jobs that federate to the cloud.
- Do not run untrusted pull request code with secrets. GitHub blocks `pull_request_target` by default in public repositories from 2 December 2026; if you re-enable it through an Actions event policy, scope the policy to specific workflow files, never check out the PR head in that job, and do not opt out of `actions/checkout`'s pwn-request guard (`allow-unsafe-pr-checkout`). Treat `workflow_run` the same way. Never interpolate `${{ github.event.* }}` user-controlled fields (titles, branch names, comments) directly into `run:` scripts. Pass them through environment variables and quote them.
- Use OIDC federation for cloud deploys; no static cloud keys in CI secrets. Scope deploy roles to one environment and require environment protection rules (reviewers, branch restrictions) for production.
- Protect the default branch: required reviews, required status checks, signed commits where practical, no force pushes, CODEOWNERS for security-sensitive paths (auth, crypto, CI config).
- Harden self-hosted runners and build servers: ephemeral runners, no reuse across trust levels, never exposed to the internet, admin consoles (Jenkins script console, Kubernetes dashboards) behind SSO and network controls. A build server holds every deploy credential; compromise of it is compromise of production.
- Treat AI coding assistant instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules`, `.github/copilot-instructions.md`) and MCP server configurations as code: require review and CODEOWNERS, and fail CI on hidden or bidirectional Unicode in them. Hidden instructions there can make an assistant insert backdoors reviewers do not see (the 2025 "Rules File Backdoor" research). Verify every package an assistant suggests exists and is the one you meant (slopsquatting).
- Audit with tools such as zizmor or OpenSSF Scorecard for workflow misconfiguration, and egress-filter runners (for example step-security harden-runner) to detect exfiltration.

## Third-party code at runtime

- Load third-party scripts only from origins you trust, with Subresource Integrity (`integrity="sha384-..." crossorigin="anonymous"`) when the file is versioned, and allow them in CSP explicitly. Prefer self-hosting. Every script tag runs with full access to your page and its users' sessions (the 2024 polyfill.io domain takeover served malware to over 100,000 sites).
- Treat responses from third-party APIs as untrusted input (OWASP API Top 10 2023 API10): validate schemas, bound sizes, time out, and do not follow redirects blindly.

## Regulation to be aware of

Since 11 September 2026, the EU Cyber Resilience Act requires manufacturers of products with digital elements on the EU market to report actively exploited vulnerabilities and severe incidents through ENISA's Single Reporting Platform (early warning within 24 hours, notification within 72 hours, final report later). The remaining obligations, including SBOMs and vulnerability handling, apply from 11 December 2027. If you ship such products, keep SBOMs and a coordinated vulnerability disclosure policy; a `security.txt` (RFC 9116) is a good way to publish your contact.
