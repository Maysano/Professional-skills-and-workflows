---
name: validate-product-definition
description: Validate an existing data product definition and explain schema errors.
license: Apache-2.0
metadata:
  version: 0.3.2
  odps-display-name: Validate a product definition
  odps-status: experimental
  odps-kind: skill
  odps-scope: sdk
  odps-source-type: local
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '[]'
  odps-license: '"Apache-2.0"'
  odps-owner: 'null'
  odps-creators: '[]'
  odps-maintainers: '[]'
  odps-sdk: '{"constraint":"==0.9.0","evidence":"https://github.com/Maysano/Professional-skills-and-workflows/blob/main/docs/implementation-mapping.md","package":"open-data-products","version_scheme":"pep440"}'
  odps-plugins: '[]'
  odps-dependencies: '[]'
  odps-environments: '{"claude-code":{"evidence":null,"status":"untested","tested_versions":null},"codex":{"evidence":null,"status":"untested","tested_versions":null}}'
  odps-effects: '["read"]'
  odps-execution-paths: '["cli"]'
  odps-workflow-paths: '[]'
  odps-resources: '[]'
  odps-catalog-url: https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json
---

## Goal

Validate an existing product definition and explain its schema diagnostics.

## Inputs

The user’s product definition file. Ask which file to use if it is unclear.

## Checks for Claude and Codex

**NOTE — Required: keep this section and mandatory Claude and Codex guidance:** Keep this shared guidance unchanged in every skill and workflow. Add task-specific checks after this block.

Before starting, use your normal shell to check task inputs, the output location, and required SDK and plugins. If a required SDK or plugin is missing, explain its purpose and use the verified installation instructions in this skill with the user's authorization, then recheck it and resume the original task. If installation or compatibility is unknown, stop only the affected steps and report the blocker. Do not ask for or expose credentials.

For each required commercial plugin, check whether the user already has a valid license. If not, guide them to purchase or obtain access through the verified product page. Do not purchase automatically or ask for license secrets. Optional plugins do not block unrelated tasks. For a declared Maysano store plugin, read https://plugins.maysano.com/api/plugin-index, match its `store_plugin_id` exactly, and show its `details_url`. If the index, ID or URL is unavailable, report the blocker; do not guess a link. A store listing does not establish installation compatibility or entitlement.

### Task-specific checks

Use the normal shell to check `open-data-products --version` and `open-data-products validate --help`, and confirm the requested input file is accessible. If the SDK is missing, identify the user's project Python environment and explain that `python3 -m pip install open-data-products==0.9.0` installs the SDK there; with appropriate authorization, run it using that environment's Python. Recheck the version and validation command, then resume the requested validation. If the installed version lacks the command, explain the incompatibility and help select an appropriate version without silently replacing it. If installation is unavailable or fails, report the blocker. No additional SDK plugin is required for this validation path. These checks do not establish that the document is valid.

## Steps

Run `open-data-products validate <file>` against the supplied path. Inspect the exit status, errors and warnings. Do not modify the input unless requested.

## Decisions and review

Ask the user to identify the intended file when ambiguous. Schema validation does not constitute business approval.

## Output

Report the validation outcome, errors and warnings. Identify missing prerequisites and unresolved business decisions separately.

## Example

A synthetic product may pass schema validation while its proposed owner still needs business review; report both outcomes separately.
