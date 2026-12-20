# Contributing

Submit community skills and workflows through the [store form](https://plugins.maysano.com/skills/submit/). Sign in and upload `SKILL.md`; provide an open licence, confirm contribution rights and include any declared resources. An initial release history is optional. The store links the submission to your account, checks it automatically and sends an email after publication. Use your store profile to submit new versions or manage publication. Do not submit skill files by GitHub pull request.

## Keep prerequisite checks in the skill

Every skill and workflow must retain its own `## Checks for Claude and Codex` section inside its assistant instructions. Write checks for the actual outcome and selected path: inputs, required SDK or plugin commands, and version compatibility when verified. For a missing required SDK or plugin, state its purpose, give a verified installation command and version requirements, help with authorized installation in the user’s chosen environment, recheck and resume. Describe alternatives and which independent steps can continue. If installation or entitlement instructions are unknown, say so rather than guessing. Use the assistant's normal shell for local checks; keep checking instructions in the skill rather than a separate setup file or helper tool. Do not add network checks, installs or credential disclosure by default.

These checks make a skill useful when someone installs it on its own. Contributors should keep and update them as requirements change; users who find a missing or outdated check are encouraged to report it to the owner, who can submit a corrected version through the store. Run the offline checks before submitting. Validation catches a missing, duplicated, misplaced or empty section, but contributors remain responsible for ensuring the instructions are accurate and sufficient. Assistant behavior remains untested until observed.

Each `skills/<id>/SKILL.md` is the only maintained copy of its skill. Plugin-owned skills remain upstream unless redistribution is explicitly permitted and a pinned reviewed copy is agreed. Sync by reviewed change with provenance; never silently replace another installed copy.

Install development requirements with `python3 -m pip install -r requirements-dev.txt`. The pull-request check is read-only and uses no secrets. A separate trusted `main` push workflow regenerates the indexes and commits only those two files. It fails on branch advancement or protected-branch write denial; do not weaken branch protection. Maintainers may use pull requests for repository infrastructure and documentation. Community skill changes must come from the store publisher. The origin check must be required by branch protection; the publisher and index updater also need narrowly scoped permission for their direct catalogue updates.

External listings belong in `catalog/external/<id>.yaml`. They are metadata-only, require a public HTTPS canonical URL, owner, license and explicit permission to link, and are never built into local assistant packages. See the fictional test record in `tests/test_external.py`. Record unknown upstream revision explicitly; do not imply reproducible installation. Source availability, rights and attribution require human review.

Each self-contained skill includes its own task-specific checks. Authors prepare their skill file locally, then submit it through the store form. The published folder can be copied directly into an assistant discovery directory.

Each skill includes product metadata using the Agent Skills string-valued `metadata` map. Keep metadata accurate in the skill file and regenerate the catalog; do not invent ownership, authors, licenses or compatibility. A JSON string value of `null` records unknown information, while `[]` records a confirmed empty list. See [skill authoring](docs/skill-authoring.md) for the encoding.

A skill folder may contain supporting files when needed. Declare each additional path relative to the skill folder in its `odps-resources` metadata as a JSON array and link to it from the skill using a folder-relative path. The catalog validator rejects undeclared files, missing files and symlinks, and release digests include the declared files and the bundled release history. Keep SDK and plugin prerequisite checks and installation guidance in `SKILL.md` itself.

## Form-only community publication

The store creates a narrowly scoped pull request as the configured publisher app. A trusted workflow accepts only that app and branch format, checks the exact commit and merges it after the automated checks pass; it then refreshes the index. A separate origin check rejects direct pull requests that change `skills/`. It runs from the trusted base and uses read-only permissions. It must be a required check under branch protection, with direct pushes restricted, before it can enforce the policy. Configure narrowly scoped bypasses for the publisher app and the trusted index updater as needed for owner publication controls. GitHub administrators and repository settings remain a separate trust boundary.

Automated content checks cannot guarantee that a skill is safe or that its claims, license or compatibility are correct. Contributors remain responsible for the material they submit.
