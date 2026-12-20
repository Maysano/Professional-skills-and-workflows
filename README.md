# Professional skills and workflows

Browse the [skills and workflows](catalog/README.md) or the [machine-readable index](catalog/index.json). Each skill has one folder in `skills/` containing its `SKILL.md`, metadata, checks and instructions. Each folder includes `RELEASE-HISTORY.md` and can contain supporting files when needed. The catalog is generated directly from these skills; there is no second copy.

Copy the chosen folder to the assistant's skills directory; see [installation](docs/installation.md). The initial skills are experimental drafts. Assistant discovery, ownership and licensing remain unverified. See [contribution guidance](CONTRIBUTING.md) and [evidence and gaps](docs/implementation-mapping.md).

Each skill includes its own checks and setup guidance for Claude and Codex. If a check is missing or outdated, please report it or contribute a correction using the [contribution guide](CONTRIBUTING.md).

## Skill metadata and history

`SKILL.md` follows the [Agent Skills format](https://agentskills.io/specification): `name` and `description` are standard fields, and `metadata` is an optional map of string values. The `odps-*` keys are **this library's own convention**, not standardized Agent Skills fields; assistant support for interpreting them is not guaranteed.

The metadata records the skill's version, status, ownership, SDK and plugin requirements, compatibility, effects and other discovery details. Structured values are JSON encoded as strings: `null` means unknown, while `[]` means a confirmed empty list. Unknown ownership, licenses and compatibility are not invented.

A plugin listed in the Maysano store can include its exact stable `store_plugin_id` inside its `odps-plugins` entry. Skills retain their own local prerequisite and installation checks and tell assistants how to resolve a product page through `https://plugins.maysano.com/api/plugin-index`. A store listing does not establish release availability, installation compatibility or a user's entitlement. For plugins outside that store, the skill must supply its own verified product link.

Each skill's `odps-release-history` points to `RELEASE-HISTORY.md` in the same folder. Copy the entire skill folder when installing so the history and any other supporting files remain available. The machine-readable catalog is generated from the skill metadata.

## Submit a community skill

Use the [store submission form](https://plugins.maysano.com/skills/submit/) to add a community skill or workflow. Sign in, provide `SKILL.md`, choose an open licence and confirm contribution rights. Release history is optional for the first submission, and declared supporting resources must be supplied. The store runs automated checks, publishes eligible submissions, and associates them with your profile for updates and publication controls. GitHub is the public source and catalogue; community skill files are not accepted through direct pull requests.

## Store submission checks

Store submissions and new versions are checked automatically. The store app bot must be configured as the `STORE_SKILL_BOT_LOGIN` Actions variable; the merge workflow accepts only that exact bot, the expected branch pattern and changes confined to one skill folder, after the exact commit passes all checks. It then dispatches the catalogue rebuild. The checks do not execute submitted skills. Supporting files are limited to UTF-8 Markdown, text, JSON, YAML and CSV. Submissions are rejected for selected unsafe commands, attempts to override instructions, common profanity or slurs, recognizable credentials, common personal identifiers such as email addresses and phone numbers, malformed metadata and missing declared resources. These conservative checks can reject benign text and cannot guarantee that a skill is safe; maintain them as new risks are identified.
