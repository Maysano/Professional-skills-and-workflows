---
name: education-product-definition
description: Draft an education enrollment data product and identify decisions needed before validation.
license: Apache-2.0
metadata:
  version: 0.3.1
  odps-display-name: Draft an education product definition
  odps-status: experimental
  odps-kind: skill
  odps-scope: domain
  odps-source-type: local
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '["education"]'
  odps-license: '"Apache-2.0"'
  odps-owner: 'null'
  odps-creators: '[]'
  odps-maintainers: '[]'
  odps-sdk: '{"constraint":null,"evidence":null,"package":"open-data-products","version_scheme":"pep440"}'
  odps-plugins: '[]'
  odps-dependencies: '[]'
  odps-environments: '{"claude-code":{"evidence":null,"status":"untested","tested_versions":null},"codex":{"evidence":null,"status":"untested","tested_versions":null}}'
  odps-effects: '["read","local-write"]'
  odps-execution-paths: '["cli"]'
  odps-workflow-paths: '[]'
  odps-resources: '[]'
  odps-catalog-url: https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json
---

## Goal

Prepare a draft education data product definition and identify unresolved decisions.

## Inputs

The educational purpose, institution, product owner, enrollment event definitions, access, retention and sensitivity. Ask for missing information; do not invent policy.

## Checks for Claude and Codex

Use the normal shell to check `open-data-products --version` and `open-data-products validate --help` before schema validation. If the SDK is missing, identify the user's project Python environment and explain `python3 -m pip install open-data-products`; with appropriate authorization, run it using that environment's Python. Recheck the version and validation command, then resume the original request. If the installed version lacks validation, help select a compatible version without silently replacing it. If installation is unavailable or fails, continue a clearly labeled draft when possible and report validation as blocked. No additional SDK plugin is required for this validation path. Check the requested output location before writing; do not infer permission to publish or grant access.

## Steps

Prepare a draft for the user’s review. When the SDK and a product definition are available, run `open-data-products validate <file>` and report its diagnostics.

## Decisions and review

Ask the institution to resolve ownership, definitions, access, retention and sensitivity. Do not infer permission to publish or grant access. Schema validation is not business approval or a legal compliance determination.

## Output

Deliver a clearly labeled draft, unresolved decisions and validation outcome. If validation cannot run, report it as blocked while retaining the draft.

## Example

For a fictional university enrollment product, course identifier, event date and status are starting points; their meaning, owner and access remain institutional decisions.
