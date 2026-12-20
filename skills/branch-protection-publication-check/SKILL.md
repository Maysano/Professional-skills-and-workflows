---
name: branch-protection-publication-check
description: Draft an education enrollment data product and identify decisions needed
  before validation.
license: Apache-2.0
metadata:
  version: 0.3.1
  odps-display-name: Temporary publication verification
  odps-status: experimental
  odps-kind: skill
  odps-scope: domain
  odps-source-type: local
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '["education"]'
  odps-license: '"Apache-2.0"'
  odps-owner: '"Test author"'
  odps-creators: '["Test author"]'
  odps-maintainers: '["Test author"]'
  odps-sdk: '{"constraint":null,"evidence":null,"package":"open-data-products","version_scheme":"pep440"}'
  odps-plugins: '[]'
  odps-dependencies: '[]'
  odps-environments: '{"claude-code":{"evidence":null,"status":"untested","tested_versions":null},"codex":{"evidence":null,"status":"untested","tested_versions":null}}'
  odps-effects: '["read","local-write"]'
  odps-execution-paths: '["cli"]'
  odps-workflow-paths: '[]'
  odps-resources: '[]'
  odps-catalog-url: https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json
  odps-collections: '[]'
---

## Goal

Prepare a draft education data product definition and identify unresolved decisions.

## Inputs

The educational purpose, institution, product owner, enrollment event definitions, access, retention and sensitivity. Ask for missing information; do not invent policy.

## Checks for Claude and Codex

**NOTE — Required: keep this section and mandatory Claude and Codex guidance:** Keep this shared guidance unchanged in every skill and workflow. Add task-specific checks after this block.

Before starting, use your normal shell to check task inputs, the output location, and required SDK and plugins. If a required SDK or plugin is missing, explain its purpose and use the verified installation instructions in this skill with the user's authorization, then recheck it and resume the original task. If installation or compatibility is unknown, stop only the affected steps and report the blocker. Do not ask for or expose credentials.

For each required commercial plugin, check whether the user already has a valid license. If not, guide them to purchase or obtain access through the verified product page. Do not purchase automatically or ask for license secrets. Optional plugins do not block unrelated tasks. For a declared Maysano store plugin, read https://plugins.maysano.com/api/plugin-index, match its `store_plugin_id` exactly, and show its `details_url`. If the index, ID or URL is unavailable, report the blocker; do not guess a link. A store listing does not establish installation compatibility or entitlement.

Use the normal shell to check `open-data-products --version` and `open-data-products validate --help` before schema validation. If the SDK is missing, identify the user's project Python environment and explain `python3 -m pip install open-data-products`; with appropriate authorization, run it using that environment's Python. Recheck the version and validation command, then resume the original request. If the installed version lacks validation, help select a compatible version without silently replacing it. If installation is unavailable or fails, continue a clearly labeled draft when possible and report validation as blocked. No additional SDK plugin is required for this validation path. Check the requested output location before writing; do not infer permission to publish or grant access.

## Steps

Prepare a draft for the user’s review. When the SDK and a product definition are available, run `open-data-products validate <file>` and report its diagnostics.

## Decisions and review

Ask the institution to resolve ownership, definitions, access, retention and sensitivity. Do not infer permission to publish or grant access. Schema validation is not business approval or a legal compliance determination.

## Output

Deliver a clearly labeled draft, unresolved decisions and validation outcome. If validation cannot run, report it as blocked while retaining the draft.

## Example

For a fictional university enrollment product, course identifier, event date and status are starting points; their meaning, owner and access remain institutional decisions.
