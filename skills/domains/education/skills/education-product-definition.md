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
  "version": "0.1.1",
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

## Checks for Claude and Codex

Use the normal shell to check whether `open-data-products --version` and `open-data-products validate --help` succeed before offering schema validation. If the SDK or validation command is unavailable, continue a clearly labeled draft if possible and report validation as blocked. Check the user's requested output location before writing; do not infer permission to publish or grant access.

## Draft and validate

Ask for the educational purpose, institution, product owner, enrollment event definitions, access, retention and sensitivity. Record unanswered questions without inventing policies. Create a draft for the user's review. When the SDK is available and a product definition exists, run `open-data-products validate <file>` and report diagnostics separately from business approval. Do not claim legal compliance or anonymization.

For a synthetic university enrollment product, course identifier, event date and status are starting points for discussion; their meaning, owner and access remain decisions for the institution.
