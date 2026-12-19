---
name: "validate-product-definition"
description: "Validate an existing data product definition and explain schema errors."
---

## Checks for Claude and Codex

Use the normal shell. Check that `open-data-products --version` succeeds and `open-data-products validate --help` is available. Confirm the user has supplied an accessible product definition and the intended file is the one to validate. These checks do not establish that its content is valid. If the command or file is unavailable, report the missing prerequisite and stop validation; do not guess an installation or schema.

## Validate

Run `open-data-products validate <file>` using the supplied path. Report the outcome, errors and warnings. Do not modify the file unless requested. Schema validation does not constitute business approval.

For example, a schema-valid synthetic product can still need an owner and business review; identify those as separate decisions.
