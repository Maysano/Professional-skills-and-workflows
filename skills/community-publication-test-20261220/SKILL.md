---
name: community-publication-test-20261220
description: Verify a community skill publication workflow with a temporary sample.
license: Apache-2.0
metadata:
  version: 1.0.0
  odps-display-name: Community publication test
  odps-status: experimental
  odps-kind: skill
  odps-scope: sdk
  odps-source-type: local
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '[]'
  odps-license: '"Apache-2.0"'
  odps-owner: '"Maysano"'
  odps-creators: '["Maysano"]'
  odps-maintainers: '["Maysano"]'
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

# Community publication test

## Goal

Verify a temporary community skill publication.

## Inputs

Use a fictional product name supplied by the user.

## Checks for Claude and Codex

No SDK or plugins are required. Confirm the user provided a fictional product name.

## Steps

Return the fictional product name with a note that this is a publication test.

## Decisions and review

Ask the user to review the result.

## Output

Provide the name and the test note.

## Example

For a fictional product named Learning Metrics, return the name and a test note.
