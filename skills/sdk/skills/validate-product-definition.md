---
{
  "id": "validate-product-definition",
  "name": "Validate a product definition",
  "purpose": "Validate an existing data product definition and explain schema errors.",
  "kind": "capability",
  "scope": "sdk",
  "domains": [],
  "version": "0.1.4",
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

## Goal

Validate an existing product definition and explain its schema diagnostics.

## Inputs

The user’s product definition file. Ask which file to use if it is unclear.

## Checks for Claude and Codex

Use the normal shell to check `open-data-products --version` and `open-data-products validate --help`, and confirm the requested input file is accessible. If the SDK is missing, identify the user's project Python environment and explain that `python3 -m pip install open-data-products` installs the SDK there; with appropriate authorization, run it using that environment's Python. Recheck the version and validation command, then resume the requested validation. If the installed version lacks the command, explain the incompatibility and help select an appropriate version without silently replacing it. If installation is unavailable or fails, report the blocker. No additional SDK plugin is required for this validation path. These checks do not establish that the document is valid.

## Steps

Run `open-data-products validate <file>` against the supplied path. Inspect the exit status, errors and warnings. Do not modify the input unless requested.

## Decisions and review

Ask the user to identify the intended file when ambiguous. Schema validation does not constitute business approval.

## Output

Report the validation outcome, errors and warnings. Identify missing prerequisites and unresolved business decisions separately.

## Example

A synthetic product may pass schema validation while its proposed owner still needs business review; report both outcomes separately.
