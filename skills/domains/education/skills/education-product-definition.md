---
{
  "id": "education-product-definition",
  "name": "Draft an education product definition",
  "purpose": "Draft an education enrollment data product and identify decisions needed before validation.",
  "kind": "capability",
  "scope": "domain",
  "domains": [
    "education"
  ],
  "version": "0.1.3",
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
  "history": "changes/education-product-definition.md",
  "execution_paths": [
    "cli"
  ],
  "resources": [],
  "workflow_paths": [],
  "source_type": "local"
}
---

## Human overview

Draft an education enrollment data product and identify decisions needed before validation. This experimental guidance needs owner, licensing and assistant behavior review before publication.

## Assistant instructions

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
