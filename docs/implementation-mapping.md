# Evidence and gaps

- SDK checkout inspected: `odps-python/README.md`, `pyproject.toml`, and `docs/integrations/handoff.md`. Package and command are `open-data-products`; README documents validation and handover prepare. Handover may transmit business content and write files; agent mode has consequential side effects.
- The target repository began at commit `65539f7` with only a README.
- Official Codex and Claude Code skill documentation describes a folder containing `SKILL.md`; their discovery paths differ. No product-specific smoke test has been run.
- Marketplace contract, plugin source-of-truth and ODPR specification have not been verified. Owner, maintainer, license and product versions require review. No price or plugin capability is inferred.
- This is a partial foundation: the complete schema, dependency and release checks, approved marketplace snapshots and full behavior evaluations need further work. Draft records must not be published as approved products.

## Additional local inspection

- The SDK's `python3 -m open_data_products.cli validate --help` reports a document argument and `--json` for ODPS, ODPC or ODPG. This is a help/interface check, not an end-to-end product validation test.
- `plugins/semantics/pyproject.toml` declares an `open_data_products.config_setup` entry point; this alone does not establish packaging rights, marketplace availability or tested versions.
- The available Maysano website stores a plugin array in `src/content/sdkPlugins.json`, consumed by `src/components/SdkPlugins.tsx`. Its entries include prices and some explicit unconfirmed prerequisites. It is not yet a verified versioned public plugin-index contract; no website changes were made.
- Codex CLI `0.178.0-alpha.5` is installed; Claude Code was not found on PATH. Neither assistant's generated skill discovery and behavior has been smoke-tested. Layout tests do not establish support.
- A basic safe-by-default offline helper, JSON Schema, contribution forms, read-only PR checks, trusted post-merge updater and fictional cost fixture have been added. These need further acceptance work: complete source/resource/link and dependency constraint validation, external listings, approved-baseline release checks, plugin closure and pinned metadata, comprehensive examples and behavior evaluations.

## Continued implementation

- Added external metadata-only listing parsing with duplicate-ID checks, public HTTPS structure and explicit linking permission. Source access and redistribution rights still need human review.
- Added SemVer comparator/precedence handling, explicit release-baseline digest checks and selected dependency/SDK checks. The release command verifies selected files against the recorded Git commit; it does not prove the baseline was actually approved.
- Added an offline dependency-closure example with provenance and selected plugin version checks. It uses explicitly supplied index data; no marketplace service is called. Full verified plugin-index snapshots and release artifacts are not yet available.
- `install-set` now checks the complete explicit version set before installation and attempts reverse rollback; it cannot guarantee recovery from process termination or filesystem failure.
- Still open: complete release provenance and version-history automation; verified links and plugin index contract; catalog external schema hardening; comprehensive first-use behavior evaluations; assistant smoke tests; actual CI execution; owner/license and security-contact decisions.

- Local SDK integration check: `python3 -m open_data_products.cli validate examples/product.yaml --json` returned valid ODPS 4.1 with SDK source version 0.9.0, based on commit `98df68c1cccaf582b6cf01fb916216ba82a97d33` in a dirty checkout. This is one example, not a tested compatibility range or assistant smoke test.

- GitHub Actions `Validate contributions` and `Update catalog` succeeded for merge commit `edfd8c58f72a3ab138ba9f60727147d6c6ae28dc`; these are CI checks, not assistant behavior tests.
- `backup-replace` now requires a separate destination and explicit apply, verifies a copied backup, and attempts to restore the old tree if replacement fails. Concurrent changes and process termination remain limitations.
