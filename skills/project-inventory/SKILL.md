---
name: project-inventory
description: >-
  Builds and updates a personal inventory of development projects as HTML and
  a PDF rendered from that HTML. Records project name, GitHub repos, server
  resources (provider, resource type, and related facts), and other evidenced
  notes a developer needs to track those projects. On first use, asks which
  folder holds the projects and where to save the report, then remembers both.
  Use when the user asks for project-inventory, a project inventory, an
  inventory report of their projects folder, or to track GitHub repos and
  server resources across local projects. If no projects are specified, ask
  which projects to include. If the report already exists, ask whether to
  include new projects or update an existing project.
---

# Project Inventory

Keep one inventory report for the projects in the user's projects folder. The report is HTML, plus a PDF rendered from that HTML.

This skill names no folders of its own. The user chooses them, and the skill remembers the choice in `preferences.json`.

## Preferences

`preferences.json` sits next to this file. It is personal to this machine, so it is git-ignored and never committed. Shape:

```json
{
  "projects_folder": "/absolute/path/to/projects",
  "report_folder": "/absolute/path/to/report"
}
```

Before anything else, read `preferences.json`.

- **Missing, or a field is empty:** ask the user two questions, then wait.
  1. Which folder holds the projects to inventory?
  2. Where should the report be saved? Offer `Project_Inventory` inside the projects folder as the default.
- **Present:** say which two folders you are using in one line, and continue.
- **The user asks to change a folder:** use the new one and update `preferences.json`.

Expand `~` and relative paths to absolute paths before saving. Write `preferences.json` as UTF-8 with two-space indent, only after the user answers or confirms.

The projects folder must already exist. If it does not, say so and ask again. Do not create it. Create the report folder when it is missing.

## Report files

Stable files in the report folder, so a later run finds the same report:

- `projects.json`: the inventory record. The HTML is rendered from it, so one project can change without dropping the others.
- `inventory.html`
- `inventory.pdf`

If `inventory.html` exists and `projects.json` does not, stop and ask before replacing the HTML.

## Ask

Read the user's message first. Ask only for a choice they have not already made, then wait.

No report yet, and no projects specified: list the candidate projects in the projects folder and ask which of those projects they want in the inventory report.

The report already exists, and they did not already say what to change: ask if they would like to include new projects or update an existing project inside the report.

- Include new projects: list projects in the projects folder that are not already in the report, ask which to add, wait, then append those entries.
- Update an existing project: list the projects already in the report, ask which to update, wait, then refresh only those entries.

A named project that is already in the report is an update, not a second copy. Leave every unselected project as it is, including its notes.

## Candidates

A candidate is a directory directly inside the projects folder with a `.git` directory or a project manifest (`package.json`, `pyproject.toml`, `setup.py`, `Cargo.toml`, `go.mod`, `Gemfile`, `pom.xml`, `build.gradle`, `build.gradle.kts`, `composer.json`, `Package.swift`, `mix.exs`, `pubspec.yaml`, or a `.sln` file). Skip the report folder, hidden directories, and files.

Show each candidate as its directory name and its GitHub remote, or "no GitHub remote". Do not inspect server resources until they choose. If they name a folder that was not listed, use that folder and say what was missing.

## What to record

Evidence only, from the selected repo or from the user. Do not invent a provider, region, repo, or stack. Do not log into a cloud account or call a provider API. Do not copy secrets, `.env` values, tokens, keys, or connection strings.

| Field | What to write |
| --- | --- |
| name | Directory name, unless the README title or the user gives a clearer project name |
| path | Absolute path |
| summary | One sentence from the README or the user |
| repos | Every git remote (`url`, `remote` name), written as `https://github.com/owner/repo` when the remote is GitHub. Also URLs in `.gitmodules`. If there is no remote, use a `github.com` URL from the README or a manifest `repository` field, with `remote` empty |
| server_resources | One object per resource the repo actually configures |
| stack | Languages and frameworks named by the root manifests |
| default_branch | Current HEAD branch name |
| last_commit | HEAD commit date, `YYYY-MM-DD` |
| notes | Only what the user asked to store. On update, keep existing notes unless they change them |
| unknowns | Useful facts you looked for and did not find |

A server resource has `provider`, `resource_type`, `name`, `region`, and `evidence`. Resource type is the kind of thing that runs or stores data: app, database, bucket, worker, function, static site, queue, or the type the file itself uses. Region and name may be empty when the file does not state them. `evidence` is the repo path that showed the resource.

Look for: `fly.toml`, `vercel.json`, `.vercel/project.json`, `render.yaml`, `railway.toml`, `railway.json`, `Dockerfile`, `docker-compose.yml`, `supabase/config.toml`, `convex.json`, `wrangler.toml`, `netlify.toml`, `app.yaml`, `serverless.yml`, `Procfile`, `app.json`, `amplify.yml`, `sst.config.*`, Terraform or Pulumi files, and deploy workflows in `.github/workflows`. A Dockerfile with no host is provider unknown and resource type container. Skip `node_modules`, lockfiles, and vendored dependencies.

Set `updated` to today's date (`YYYY-MM-DD`) and `projects_root` to the absolute projects folder. An older record may name this field `development_root`; rename it to `projects_root` when you next write the file. Write `projects.json` as UTF-8 with two-space indent. On an update, replace that project in place. On an add, append.

```json
{
  "updated": "2026-11-07",
  "projects_root": "/path/to/projects",
  "projects": [
    {
      "name": "example",
      "path": "/path/to/projects/example",
      "summary": "One sentence from the README.",
      "repos": [{ "url": "https://github.com/example/example", "remote": "origin" }],
      "server_resources": [
        {
          "provider": "Fly.io",
          "resource_type": "app",
          "name": "example",
          "region": "iad",
          "evidence": "fly.toml"
        }
      ],
      "stack": ["Go"],
      "default_branch": "main",
      "last_commit": "2026-11-01",
      "notes": "",
      "unknowns": []
    }
  ]
}
```

## Render

From this skill's directory (the folder that contains this file):

```bash
python3 scripts/render_inventory.py "<report folder>"
```

Pass the absolute report folder from `preferences.json`. The script writes `inventory.html`, then `inventory.pdf` from that HTML. If it cannot render the PDF, it leaves the HTML in place, keeps the previous PDF if there was one, and exits with a reason. Say that reason in chat. The HTML is then newer than the PDF.

Then give the absolute paths of the HTML and the PDF, which projects were added or updated, and any unknowns the user needs to fill.

Follow `references/writing.md` (no em dashes) in the report text and the chat summary. The renderer escapes record text; write facts, not HTML.
