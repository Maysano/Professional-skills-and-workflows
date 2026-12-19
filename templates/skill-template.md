---
# Fictional template: replace the ID, name, purpose and all unverified metadata.
# ID must match the filename. Null means unknown; [] means confirmed empty.
# Record rights, owner, creator, effects, dependencies and test evidence.
{
  "id": "validate-product-definition",
  "name": "Validate a product definition",
  "purpose": "Validate an existing data product definition and explain schema errors.",
  "kind": "capability",
  "scope": "sdk",
  "domains": [],
  "version": "0.1.0",
  "status": "experimental",
  "license": null,
  "owner": null,
  "maintainers": [],
  "creators": [],
  "environments": {
    "codex": {
      "status": "untested",
      "tested_versions": null,
      "evidence": null
    },
    "claude-code": {
      "status": "untested",
      "tested_versions": null,
      "evidence": null
    }
  },
  "sdk": {
    "package": "open-data-products",
    "constraint": null,
    "version_scheme": "pep440",
    "evidence": null
  },
  "plugins": null,
  "dependencies": [],
  "effects": [
    "read"
  ],
  "history": "changes/validate-product-definition.md",
  "execution_paths": [
    "cli"
  ],
  "resources": [],
  "workflow_paths": [],
  "source_type": "local"
}
---

## Human overview

Validate an existing data product definition and explain schema errors. This experimental guidance needs owner, licensing and assistant behavior review before publication.

## Assistant instructions

## Checks for Claude and Codex

**Required: keep this section when you create or update this skill.** Replace this guidance with the checks that apply to your task; do not copy an unrelated checklist.

Explain how Claude and Codex can check prerequisites locally using their normal shell: required inputs, SDK or plugin commands and supported versions when verified. Distinguish missing, incompatible and unknown states, and state what to do or which steps can continue. Check only the inputs and dependencies needed for this capability. Do not require a separate setup file or helper tool for these checks. Avoid network calls or changes during checking unless the user authorizes them; do not expose credentials.

When a required SDK or plugin is missing, explain its purpose, give its verified installation command and version requirements in this section, help install it in the user's selected environment with appropriate authorization, recheck it, and resume the original task. For each plugin required by a path, include its own verified installation and local check; do not invent package names, commands, licenses or entitlement steps. If these details are unknown, say so and stop only the affected step. Optional plugins must not block unrelated paths.

Test the checks with prerequisites available and unavailable. If an assistant has not been tested, record its status as untested.

## Steps

Describe the task, inputs, decisions, outputs, effects and failure handling. Identify approval points before external writes. Include a short synthetic example.
