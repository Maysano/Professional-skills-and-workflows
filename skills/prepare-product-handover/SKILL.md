---
name: prepare-product-handover
description: Prepare a draft handover from a business brief and identify decisions needing review.
license: Apache-2.0
metadata:
  version: 0.2.2
  odps-display-name: Prepare a product handover
  odps-status: experimental
  odps-kind: workflow
  odps-scope: sdk
  odps-source-type: local
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '[]'
  odps-license: '"Apache-2.0"'
  odps-owner: 'null'
  odps-creators: '[]'
  odps-maintainers: '[]'
  odps-sdk: '{"constraint":null,"evidence":null,"package":"open-data-products","version_scheme":"pep440"}'
  odps-plugins: 'null'
  odps-dependencies: '[]'
  odps-environments: '{"claude-code":{"evidence":null,"status":"untested","tested_versions":null},"codex":{"evidence":null,"status":"untested","tested_versions":null}}'
  odps-effects: '["read","local-write","network"]'
  odps-execution-paths: '["cli"]'
  odps-workflow-paths: '[]'
  odps-resources: '[]'
  odps-catalog-url: https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json
---

## Goal

Prepare a draft data product and coding-assistant handover from a business brief.

## Inputs

A business brief, desired outcome, intended output location and responsible owner. Record unanswered decisions.

## Checks for Claude and Codex

**NOTE — Required: keep this section and mandatory Claude and Codex guidance:** Keep this shared guidance unchanged in every skill and workflow. Add task-specific checks after this block.

Before starting, use your normal shell to check task inputs, the output location, and required SDK and plugins. If a required SDK or plugin is missing, explain its purpose and use the verified installation instructions in this skill with the user's authorization, then recheck it and resume the original task. If installation or compatibility is unknown, stop only the affected steps and report the blocker. Do not ask for or expose credentials.

For each required commercial plugin, check whether the user already has a valid license. If not, guide them to purchase or obtain access through the verified product page. Do not purchase automatically or ask for license secrets. Optional plugins do not block unrelated tasks. For a declared Maysano store plugin, read https://plugins.maysano.com/api/plugin-index, match its `store_plugin_id` exactly, and show its `details_url`. If the index, ID or URL is unavailable, report the blocker; do not guess a link. A store listing does not establish installation compatibility or entitlement.

### Task-specific checks

Use the normal shell to check `open-data-products --version` and `open-data-products handover prepare --help`. Handover requires SDK 0.9.0 or later. If the SDK is missing, identify the user's project Python environment, explain `python3 -m pip install open-data-products`, and, with appropriate authorization, run it using that environment's Python. Recheck the version and command, then resume the original request. If the installed version is incompatible, help select a compatible version without silently replacing the existing installation. If setup fails, report the blocker. This SDK handover path does not require an additional SDK plugin; optional discovery and delivery are separate paths.

Confirm the brief and intended output location are accessible. Use `open-data-products config status --json` to inspect local readiness without exposing credentials; do not add `--test` or contact a provider merely to check setup. If provider configuration is missing, guide the user through `open-data-products config setup` in an interactive terminal; do not request or display secret values. Local configuration does not establish provider access.

## Steps

Explain that preparation can send business content to a configured provider and write local files. With the required authorization, run `open-data-products handover prepare --input <path> --json` using the appropriate review mode, then review the draft output. The default human mode requires an interactive terminal; do not switch to agent mode silently.

### Paths

The SDK handover path does not require an additional SDK plugin. Metadata discovery is optional; check its specific configuration before using it. Jira delivery is a separate action and requires explicit authorization.

## Decisions and review

Ask for the intended outcome and owner. Present the provider, data to be sent and local effects before preparation. Keep unresolved decisions explicit and do not assert approval.

## Output

Provide the draft handover and its location, outstanding questions, and any blocked or partially completed steps. Do not claim approval or Jira delivery unless actually performed and confirmed.

## Example

For a synthetic enrollment brief that omits ownership and event definitions, ask those questions and label any resulting handover as a draft.
