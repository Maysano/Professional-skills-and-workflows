---
name: example-skill
description: Describe what this skill does and when to use it.
metadata:
  version: 0.1.0
  odps-display-name: Example skill
  odps-status: experimental
  odps-kind: skill
  odps-scope: sdk
  odps-source-type: local
  odps-release-history: RELEASE-HISTORY.md
  odps-domains: '[]'
  odps-license: 'null'
  odps-owner: 'null'
  odps-creators: '[]'
  odps-maintainers: '[]'
  odps-sdk: '{"constraint":null,"evidence":null,"package":"open-data-products","version_scheme":"pep440"}'
  odps-plugins: 'null'
  odps-dependencies: '[]'
  odps-environments: '{"claude-code":{"evidence":null,"status":"untested","tested_versions":null},"codex":{"evidence":null,"status":"untested","tested_versions":null}}'
  odps-effects: '["read"]'
  odps-execution-paths: '["cli"]'
  odps-workflow-paths: '[]'
  odps-resources: '[]'
  odps-catalog-url: https://raw.githubusercontent.com/Maysano/Professional-skills-and-workflows/main/catalog/index.json
---

# Skill title

## Goal

Describe the outcome and when to use this skill.

## Inputs

List required and optional inputs and questions to ask when information is missing.

## Checks for Claude and Codex

**NOTE — Required: keep this section and mandatory Claude and Codex guidance:** Keep this shared guidance unchanged in every skill and workflow. Add task-specific checks after this block.

Before starting, use your normal shell to check task inputs, the output location, and required SDK and plugins. If a required SDK or plugin is missing, explain its purpose and use the verified installation instructions in this skill with the user's authorization, then recheck it and resume the original task. If installation or compatibility is unknown, stop only the affected steps and report the blocker. Do not ask for or expose credentials.

For each required commercial plugin, check whether the user already has a valid license through the documented local check or existing account. If access is missing, explain which capability requires it and suggest checking with their organization’s license administrator. Never request license secrets. Optional plugins do not block unrelated tasks. For a declared Maysano plugin, match its `store_plugin_id` exactly in https://plugins.maysano.com/api/plugin-index. For setup or access information, use only the matching `codex_info_url` from the index. If the index, ID or information URL is unavailable, report that the information link is unavailable and continue any supported local work. Do not guess a link. A listing does not establish compatibility or entitlement.

If the user wants to buy a required commercial license, show the verified `details_url` for that exact plugin in the Maysano store. Let the user complete the purchase there. Never submit an order or request payment details.

### Task-specific checks

<!-- For skills.sh, add a visible [Maysano Shop](https://maysano.com/shop) link to every published skill. Use https://maysano.com/shop in the repository grouping description. Keep product-specific license and installation links with their respective instructions. -->

<!-- For each commercial path distributed through Maysano or skills.sh, put its access instructions inside this skill. Name the plugin and its exact store ID. Show how to check the user's existing license. If access is missing, explain how the user can obtain it on the matching Maysano product page. Include the authorized distribution, copyable SDK and plugin install commands, and a local verification command. Leave payment and license secrets with the user. Keep the store purchase guidance in the store edition when exporting to another directory. -->

Add the local input and output checks needed for this task. Always include a copyable installation command for the Open Data Products SDK and one for every plugin this skill uses. A single command may install both. Name the compatible distributions and versions or pinned source revisions. For a private release, explain where to obtain its authorized wheel and dependencies. Identify optional plugins by task. Show the local command to verify the capability and resume the task. For example, an SDK-only validation skill can install `python -m pip install open-data-products==0.9.0` and verify `open-data-products validate --help`. Replace this example with the commands verified for your skill. Keep this task-specific guidance inside the skill. Test available and missing prerequisites.


## Steps

Provide the ordered, task-specific instructions.

## Decisions and review

Describe blocking questions, review points and authorization before external changes.

## Output

Describe deliverables and how to report blocked or partially completed work.

## Example

Provide a concise synthetic input and expected outcome without implying approval.
