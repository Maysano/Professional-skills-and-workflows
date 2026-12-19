# Professional skills and workflows

Browse the [skills and workflows](catalog/README.md) or the [machine-readable index](catalog/index.json). Each skill has one folder in `skills/` containing its `SKILL.md`, metadata, checks and instructions. Each folder includes `RELEASE-HISTORY.md` and can contain supporting files when needed. The catalog is generated directly from these skills; there is no second copy.

Copy the chosen folder to the assistant's skills directory; see [installation](docs/installation.md). The initial skills are experimental drafts. Assistant discovery, ownership and licensing remain unverified. See [contribution guidance](CONTRIBUTING.md) and [evidence and gaps](docs/implementation-mapping.md).

Each skill includes its own checks and setup guidance for Claude and Codex. If a check is missing or outdated, please report it or contribute a correction using the [contribution guide](CONTRIBUTING.md).

## Skill metadata and history

`SKILL.md` follows the [Agent Skills format](https://agentskills.io/specification): `name` and `description` are standard fields, and `metadata` is an optional map of string values. The `odps-*` keys are **this library's own convention**, not standardized Agent Skills fields; assistant support for interpreting them is not guaranteed.

The metadata records the skill's version, status, ownership, SDK and plugin requirements, compatibility, effects and other discovery details. Structured values are JSON encoded as strings: `null` means unknown, while `[]` means a confirmed empty list. Unknown ownership, licenses and compatibility are not invented.

Each skill's `odps-release-history` points to `RELEASE-HISTORY.md` in the same folder. Copy the entire skill folder when installing so the history and any other supporting files remain available. The machine-readable catalog is generated from the skill metadata.

## Request a skill or workflow

[Open a request](https://github.com/Maysano/Professional-skills-and-workflows/issues/new?template=skill-workflow-request.yml) with a unique skill ID. GitHub prepares a draft pull request from the appropriate template. A contributor completes the actual instructions and metadata and marks it ready; after all checks pass, the request automation merges that PR and refreshes the catalog. See [the contribution guide](CONTRIBUTING.md#request-to-pr-automation) for the checks, permissions and limitations.
