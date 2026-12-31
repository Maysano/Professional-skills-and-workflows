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

For each required commercial plugin, check whether the user already has a valid license. If not, guide them to purchase or obtain access through the verified product page. Do not purchase automatically or ask for license secrets. Optional plugins do not block unrelated tasks. For a declared Maysano store plugin, read https://plugins.maysano.com/api/plugin-index, match its `store_plugin_id` exactly, and show its `details_url`. If the index, ID or URL is unavailable, report the blocker; do not guess a link. A store listing does not establish installation compatibility or entitlement.

### Task-specific checks

Add the local input and output checks needed for this task. Always include a copyable installation command for the Open Data Products SDK and one for every plugin this skill uses. A single command may install both. Name the compatible distributions and versions or pinned source revisions. For a private release, explain where to obtain its authorized wheel and dependencies. Identify optional plugins by task. Show the local command to verify the capability and resume the task. For example, an SDK-only validation skill can install `python -m pip install open-data-products==0.9.0` and verify `open-data-products validate --help`. Replace this example with the commands verified for your skill. Keep this task-specific guidance inside the skill. Test available and missing prerequisites.


## Steps

Provide the ordered, task-specific instructions.

## Decisions and review

Describe blocking questions, review points and authorization before external changes.

## Output

Describe deliverables and how to report blocked or partially completed work.

## Example

Provide a concise synthetic input and expected outcome without implying approval.
