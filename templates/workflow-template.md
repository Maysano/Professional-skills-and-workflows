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

### First-use setup

1. Read `references/setup.md` and `references/plugin-dependencies.md`.
2. Identify the prerequisites for the requested task or workflow path.
3. Check the SDK and required plugins using the verified local checks.
4. If something is missing, explain why it is needed and show its verified
   installation or plugin details link. Help with authorized setup.
5. Check again. Continue the original request when the prerequisites are ready.
6. If setup cannot be verified, explain the blocker and any available alternative.
   Optional plugins do not block a path that does not use them.

Ask for the brief, intended outcome and responsible owner. Check SDK version and the handover guide before running `open-data-products handover prepare --input <path> --json`. This can send business content to a configured provider and write local files: explain the effects and obtain required authorization. Missing owner or other blocking decisions remain unresolved; do not assert approval. Review all drafts. Jira delivery is separate and requires explicit authorization; never initiate it as part of preparation. Report partial results and blockers.
