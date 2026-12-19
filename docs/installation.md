# Installation and compatibility

The package builder produces local folders for review, not releases. Both environments are untested. Codex documents repository discovery under `.agents/skills`; Claude Code documents project skills under `.claude/skills`. Copy one reviewed generated `<id>` folder, including `references`, into the appropriate location; consult the current official documentation and restart if discovery does not refresh. Skill installation does not install the SDK or plugins, configure credentials, or grant access.

- https://developers.openai.com/codex/skills/
- https://code.claude.com/docs/en/skills

## Offline helper

`python3 scripts/skill_install.py inspect --destination DIR --id ID` reads a receipt. Use `install`, `upgrade`, or `rollback` with `--manifest MANIFEST --version VERSION --source FOLDER --destination DIR --id ID`; without `--apply` these commands show a preview. `uninstall --destination DIR --id ID` is also a preview until `--apply` is provided. The folder must be named for the ID and the local manifest must mark the exact version approved, include a 40-hex source revision, tree digest and explicitly selected dependency versions. Dependencies must already be installed and receipt-matched; the helper does not install them, solve ranges, fetch anything or manage SDKs and plugins.

Receipts reside outside packages in `.sdk-skills/receipts`. The digest frames each sorted UTF-8 relative file or directory path and file contents with lengths and type; permissions are excluded and symlinks are rejected. The digest detects local edits; it is not proof of publisher identity. Missing, invalid or changed receipts stop replacement or removal. Manually move modified content outside the destination after reviewing its path, then install; no automatic backup-and-replace option exists yet. The helper does not prove discovery by an assistant. Run only in a trusted local workspace; concurrent modifications are not locked.

For a reviewed dependency set, use `install-set --destination DIR --manifest MANIFEST --id ID --version VERSION --source-root FOLDERS` to preview, then add `--apply`. `FOLDERS` contains one folder per explicitly selected product ID. The manifest must include the exact version and digest for every required dependency. The helper validates the full set before changing anything, installs dependencies before dependents, reuses matching receipt-verified copies and attempts to remove newly installed folders in reverse order if an installation fails. It never removes copies that existed before the operation. If recovery fails it reports the failure; process termination, concurrent changes or filesystem failures can still require manual recovery. Optional dependencies remain uninstalled.
