---
name: "prepare-product-handover"
description: "Prepare a draft handover from a business brief and identify decisions needing review."
---

## Checks for Claude and Codex

Use the normal shell. Check that `open-data-products --version` succeeds and `open-data-products handover prepare --help` is available. Confirm the brief and intended output location are accessible. Use `open-data-products config status --json` to inspect local readiness without revealing credentials; do not add `--test` or contact a provider merely to check setup. A local status does not prove provider access. If a required command, configuration or input is missing, report the blocker without guessing settings or asking for secrets.

## Prepare the handover

Ask for the intended outcome and responsible owner; keep missing decisions explicit. Explain that preparation can send business content to a configured provider and write local files, and obtain the required authorization first. With the appropriate review mode and authorization, run `open-data-products handover prepare --input <path> --json` and review the draft output. The default human mode requires an interactive terminal; do not switch to agent mode silently. Jira delivery is a separate action requiring explicit authorization. Report partial results and unresolved questions; do not claim approval.

For a synthetic enrollment brief that omits ownership and enrollment definitions, ask those questions and label any resulting handover as a draft.
