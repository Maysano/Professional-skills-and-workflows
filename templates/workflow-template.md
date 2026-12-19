---
# Fictional template: replace the ID, name, purpose and all unverified metadata.
# ID must match the filename. Null means unknown; [] means confirmed empty.
# Record rights, owner, creator, effects, dependencies and test evidence.
{
  "id": "prepare-product-handover",
  "name": "Prepare a product handover",
  "purpose": "Prepare a draft handover from a business brief and identify decisions needing review.",
  "kind": "workflow",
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
    "read",
    "local-write"
  ],
  "history": "changes/prepare-product-handover.md",
  "execution_paths": [
    "cli"
  ],
  "resources": [],
  "workflow_paths": [],
  "source_type": "local"
}
---

## Human overview

Prepare a draft handover from a business brief and identify decisions needing review. This experimental guidance needs owner, licensing and assistant behavior review before publication.

## Assistant instructions

## Checks for Claude and Codex

Describe task-specific, local prerequisite checks using the assistant's normal shell. State how to distinguish missing, incompatible and unknown prerequisites, and what work can continue. Do not require a separate setup file or helper tool.

## Steps

Describe the task, inputs, decisions, outputs, effects and failure handling. Identify approval points before external writes. Include a short synthetic example.
