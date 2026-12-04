---
name: tough-critic
description: Critiques a codebase against clean-code and domain-language, and optionally web-security, then writes an HTML or PDF report of shortcomings and fixes. Use when the user asks for tough-critic, a craftsmanship critique, a domain-language audit, a clean-code review of a codebase, or a findings report of design and naming debt.
---

# Tough Critic

Find where the codebase fails the clean-code and domain-language principles, and the web-security principles when the user opts in. Deliver a report of issues and proposed fixes. Do not change the product in this pass unless the user asks.

## Inputs

1. Read [references/clean-code/SKILL.md](references/clean-code/SKILL.md) and [references/clean-code/references/heuristics.md](references/clean-code/references/heuristics.md). Score design and naming against those checks. Load another file under `references/clean-code/references/` only when a finding needs its depth.
2. Read [references/domain-language.md](references/domain-language.md).
3. If scope is unclear, ask: whole repo, paths, a diff, or named subsystems. Default to the active workspace. Honor instructions that narrow or widen scope.
4. Before starting the critique, ask the user whether to also run the web-security skill as part of it. Ask in the same message as any scope question. Skip the question only when the request already says yes or no. If the user says no or does not answer, leave security out and note that in the method section.

## Security pass (optional)

Run this only when the user opts in.

1. Read [references/web-security/SKILL.md](references/web-security/SKILL.md) and follow its security review mode for the same scope. Load a file under `references/web-security/references/` only when the code in scope touches that area.
2. Report security findings in the same list, with ID `SEC-nn`. Put the CWE and the OWASP Top 10:2025 or ASVS 5.0 reference in Principle. Evidence names the source-to-sink path, and Proposed solution includes a regression test.
3. Use the web-security severity guide in [references/web-security/references/security-testing.md](references/web-security/references/security-testing.md). Mark a finding whose exploitability the code does not confirm as unconfirmed; do not raise its severity to fill the report.
4. Never include working exploit payloads, live secrets, or credentials in the report. Cite the location of a leaked secret and say to rotate it.

## Stance

Be tough on clarity, naming, duplication, and design smells. Every finding needs evidence in the codebase. Prefer the project's conventions and domain terms. Do not invent issues to fill a quota. Separate fact (what the code does or how it is named), judgment (which principle it violates), and the fix. When one word means different things in different areas, say so; do not force one vocabulary across bounded contexts. Skip formatter or linter nits unless they hide a real understanding problem.

## Workflow

1. Map entrypoints, major modules, schema, routes or screens, and any glossary or types that define domain language.
2. Collect recurring terms. Note synonyms, collisions, and parallel concepts.
3. Inspect high-churn, high-value areas (core domain, auth, primary flows, shared libraries) and follow edges for rigidity and duplication.
4. Map each candidate to a clean-code check, a heuristic, domain-language, or (when the security pass runs) a web-security control. Drop it if it maps to none. Keep it as an optional observation only when that is honestly useful.
5. Merge repeated instances into one finding with several locations.
6. Rank by user impact, duplicate-feature risk, blast radius, and fix cost. Severity is `critical`, `high`, `medium`, or `low`.
7. Give each finding a concrete local fix: rename, align, extract, or merge before a speculative rewrite. Note migration risk for a public API or stored data.

## Finding

| Field | Meaning |
| --- | --- |
| ID | Short stable id (`CC-01`, `DL-02`, `SEC-03`) |
| Title | One-line shortcoming |
| Principle | Clean-code, domain-language, or web-security check violated |
| Severity | critical, high, medium, or low |
| Evidence | Paths, symbols, and a brief quote or behavior |
| Why it matters | User, maintainability, or duplication risk |
| Proposed solution | Specific remediation |
| Effort | S, M, or L |

## Report

Write a self-contained file from [report-template.html](report-template.html). Fill every section and remove unused placeholder rows. Default path: `./reports/tough-critic-YYYY-MM-DD.html`, or a path the user names.

If they ask for PDF, write the HTML first, then convert with an available tool (Playwright or Puppeteer print, pandoc, or macOS `cupsfilter`). If conversion fails, deliver the HTML, say it is print-ready, and name what blocked PDF.

Include title, date, scope, and commit or branch; an executive summary with themes, counts, and highest risks; a domain-language snapshot of canonical terms and conflicting synonyms; findings sorted by severity then effort, each with a solution; a short "not a problem" note only when it prevents a bad cleanup; and a method note naming the rules, the areas inspected, and the limits. State whether the security pass ran; if it did, say which web-security references were used and what was not reviewed.

Then give the absolute path and a short summary: counts by severity, top themes, and any blocked investigation.

Evidence must be checkable by opening the cited paths. A fix must be actionable without repeating the analysis. Do not edit the codebase during the critique unless the user asks. Follow [references/writing.md](references/writing.md) and the token-efficiency rule in the report and the summary. Explain each fix in the plain words its Guides and documentation section asks for.
