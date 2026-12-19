---
name: "validate-product-definition"
description: "Validate an existing data product definition and explain schema errors."
---

## Checks for Claude and Codex

Use the normal shell to check `open-data-products --version` and `open-data-products validate --help`, and confirm the requested input file is accessible. If the SDK is missing, identify the user's project Python environment and explain that `python3 -m pip install open-data-products` installs the SDK there; with appropriate authorization, run it using that environment's Python. Recheck the version and validation command, then resume the requested validation. If the installed version lacks the command, explain the incompatibility and help select an appropriate version without silently replacing it. If installation is unavailable or fails, report the blocker. No additional SDK plugin is required for this validation path. These checks do not establish that the document is valid.

## Validate

Run `open-data-products validate <file>` using the supplied path. Report the outcome, errors and warnings. Do not modify the file unless requested. Schema validation does not constitute business approval.

For example, a schema-valid synthetic product can still need an owner and business review; identify those as separate decisions.
