---
{
  "id": "prepare-product-handover",
  "name": "Prepare a product handover",
  "purpose": "Prepare a draft handover from a business brief and identify decisions needing review.",
  "kind": "workflow",
  "scope": "sdk",
  "domains": [],
  "version": "0.1.2",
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
    "local-write",
    "network"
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

Use the normal shell to check `open-data-products --version` and `open-data-products handover prepare --help`. Handover requires SDK 0.9.0 or later. If the SDK is missing, identify the user's project Python environment, explain `python3 -m pip install open-data-products`, and, with appropriate authorization, run it using that environment's Python. Recheck the version and command, then resume the original request. If the installed version is incompatible, help select a compatible version without silently replacing the existing installation. If setup fails, report the blocker. This SDK handover path does not require an additional SDK plugin; optional discovery and delivery are separate paths.

Confirm the brief and intended output location are accessible. Use `open-data-products config status --json` to inspect local readiness without exposing credentials; do not add `--test` or contact a provider merely to check setup. If provider configuration is missing, guide the user through `open-data-products config setup` in an interactive terminal; do not request or display secret values. Local configuration does not establish provider access.

## Prepare the handover

Ask for the intended outcome and responsible owner; keep missing decisions explicit. Explain that preparation can send business content to a configured provider and write local files, and obtain the required authorization first. With the appropriate review mode and authorization, run `open-data-products handover prepare --input <path> --json` and review the draft output. The default human mode requires an interactive terminal; do not switch to agent mode silently. Jira delivery is a separate action requiring explicit authorization. Report partial results and unresolved questions; do not claim approval.

For a synthetic enrollment brief that omits ownership and enrollment definitions, ask those questions and label any resulting handover as a draft.
