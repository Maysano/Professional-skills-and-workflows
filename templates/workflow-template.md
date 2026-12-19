---
name: example-workflow
description: Describe what this workflow does and when to use it.
metadata:
  version: 0.1.0
  odps-display-name: Example workflow
  odps-status: experimental
  odps-kind: workflow
  odps-scope: sdk
  odps-source-type: local
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '[]'
  odps-license: 'null'
  odps-owner: 'null'
  odps-creators: '[]'
  odps-maintainers: '[]'
  odps-sdk: '{"constraint":null,"evidence":null,"package":"open-data-products","version_scheme":"pep440"}'
  odps-plugins: 'null'
  odps-dependencies: '[]'
  odps-environments: '{"claude-code":{"evidence":null,"status":"untested","tested_versions":null},"codex":{"evidence":null,"status":"untested","tested_versions":null}}'
  odps-effects: '["read"]'
  odps-execution-paths: '["cli"]'
  odps-workflow-paths: '[]'
  odps-resources: '[]'
  odps-catalog-url: https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json
---

# Workflow title

## Goal

Describe the outcome and when to use this workflow.

## Inputs

List required and optional inputs and questions to ask when information is missing.

## Checks for Claude and Codex

**Required: keep this section when you create or update this workflow.** Replace this guidance with the checks that apply to your task; do not copy an unrelated checklist.

Explain how Claude and Codex can check prerequisites locally using their normal shell: required inputs, SDK or plugin commands and supported versions when verified. Distinguish missing, incompatible and unknown states, and state what to do or which steps can continue. For each workflow path, check its own requirements; an unavailable optional dependency blocks only the affected path. Do not require a separate setup file or helper tool for these checks. Avoid network calls or changes during checking unless the user authorizes them; do not expose credentials.

When a required SDK or plugin is missing, explain its purpose, give its verified installation command and version requirements in this section, help install it in the user's selected environment with appropriate authorization, recheck it, and resume the original task. For each plugin required by a path, include its own verified installation and local check; do not invent package names, commands, licenses or entitlement steps. If these details are unknown, say so and stop only the affected step. Optional plugins must not block unrelated paths.

For each required commercial plugin, ask whether the user already has a valid license or entitlement. If not, ask them to purchase or obtain access through the verified product link before installing or using that plugin. Do not purchase automatically, invent a price or request license secrets in chat. If the link or entitlement process is unknown, report the blocker. Optional plugins do not require a purchase unless their path is selected.

For each plugin listed in the Maysano plugin store, include its exact store ID in that plugin's `odps-plugins` metadata as `store_plugin_id` and retain the following lookup instructions in this section: Claude or Codex can read `https://plugins.maysano.com/api/plugin-index`, match the declared ID exactly against `plugins[].id`, and show the matching `details_url` to the user. The index lists products; it does not prove release availability, installation compatibility, or entitlement. If the ID is absent, the index is unavailable, or its URL is invalid, report the blocker and do not guess a link. Keep plugin installation and local checks in this skill. For plugins not listed in this store, provide their own verified product links instead.

Test the checks with prerequisites available and unavailable. If an assistant has not been tested, record its status as untested.


## Steps

Provide the ordered, task-specific instructions.
### Paths

Describe each path, its required and optional plugins, alternatives and review points. An unavailable optional dependency blocks only the affected path.


## Decisions and review

Describe blocking questions, review points and authorization before external changes.

## Output

Describe deliverables and how to report blocked or partially completed work.

## Example

Provide a concise synthetic input and expected outcome without implying approval.
