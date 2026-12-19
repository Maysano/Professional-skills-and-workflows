---
name: "prepare-product-handover"
description: "Prepare a draft handover from a business brief and identify decisions needing review."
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

Ask for the brief, intended outcome and responsible owner. Check SDK version and the handover guide before running `open-data-products handover prepare --input <path> --json`. This can send business content to a configured provider and write local files: explain the effects and obtain required authorization. Missing owner or other blocking decisions remain unresolved; do not assert approval. Review all drafts. Jira delivery is separate and requires explicit authorization; never initiate it as part of preparation. Report partial results and blockers.

Use the [synthetic example](references/example.md) to explain expected output and unresolved decisions.
