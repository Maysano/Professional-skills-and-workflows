---
name: "validate-product-definition"
description: "Validate an existing data product definition and explain schema errors."
---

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

Use the [synthetic example](references/example.md) to explain expected output and unresolved decisions.
