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
  "dependencies": [
    {
      "id": "validate-product-definition",
      "required": true,
      "constraint": null
    }
  ],
  "effects": [
    "read",
    "local-write"
  ],
  "history": "changes/education-product-definition.md",
  "execution_paths": [
    "cli"
  ],
  "resources": [
    "resources/education-product-definition/example.md"
  ],
  "workflow_paths": [],
  "source_type": "local"
}
---

## Human overview

Draft an education enrollment data product and identify decisions needed before validation. This experimental guidance needs owner, licensing and assistant behavior review before publication.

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

Use synthetic course enrollment data. Ask for educational purpose, event definitions, responsible institution and product owner, access, retention and sensitivity. Do not invent these decisions. Produce a clearly labeled draft and report unresolved questions. For schema validation install and consult `validate-product-definition`; if unavailable, report validation blocked. Do not claim legal compliance.

Use the [synthetic example](references/example.md) to explain expected output and unresolved decisions.
