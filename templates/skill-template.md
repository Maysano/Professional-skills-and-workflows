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

### First-use setup

1. Read `references/setup.md` and `references/plugin-dependencies.md`.
2. Identify the prerequisites for the requested task or workflow path.
3. Check the SDK and required plugins using the verified local checks.
4. If something is missing, explain why it is needed and show its verified
   installation or plugin details link. Help with authorized setup.
5. Check again. Continue the original request when the prerequisites are ready.
6. If setup cannot be verified, explain the blocker and any available alternative.
   Optional plugins do not block a path that does not use them.

Ask for the definition file. Run `open-data-products validate <file>` after checking the installed SDK. Report the exit status and diagnostics. Do not edit the input unless asked. Schema validation is not business approval. If the SDK or schema is unavailable, stop validation and report the blocker.
