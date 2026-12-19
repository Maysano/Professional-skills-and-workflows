---
{
  "id": "validate-product-definition",
  "name": "Validate a product definition",
  "purpose": "Validate an existing data product definition and explain schema errors.",
  "kind": "capability",
  "scope": "sdk",
  "domains": [],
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
    "constraint": "==0.9.0",
    "version_scheme": "pep440",
    "evidence": "docs/implementation-mapping.md"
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

Use the normal shell. Check that `open-data-products --version` succeeds and `open-data-products validate --help` is available. Confirm the user has supplied an accessible product definition and the intended file is the one to validate. These checks do not establish that its content is valid. If the command or file is unavailable, report the missing prerequisite and stop validation; do not guess an installation or schema.

## Validate

Run `open-data-products validate <file>` using the supplied path. Report the outcome, errors and warnings. Do not modify the file unless requested. Schema validation does not constitute business approval.

For example, a schema-valid synthetic product can still need an owner and business review; identify those as separate decisions.
