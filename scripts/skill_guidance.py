"""Check that skills retain actionable inline assistant prerequisite guidance."""
import re
import shlex
from pathlib import PurePosixPath

from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import InvalidWheelFilename, canonicalize_name, parse_wheel_filename

STORE_PURCHASE_GUIDANCE = 'If the user wants to buy a required commercial license, show the verified `details_url` for that exact plugin in the Maysano store. Let the user complete the purchase there. Never submit an order or request payment details.'

SHARED_GUIDANCE = "**NOTE — Required: keep this section and mandatory Claude and Codex guidance:** Keep this shared guidance unchanged in every skill and workflow. Add task-specific checks after this block.\n\nBefore starting, use your normal shell to check task inputs, the output location, and required SDK and plugins. If a required SDK or plugin is missing, explain its purpose and use the verified installation instructions in this skill with the user's authorization, then recheck it and resume the original task. If installation or compatibility is unknown, stop only the affected steps and report the blocker. Do not ask for or expose credentials.\n\nFor each required commercial plugin, check whether the user already has a valid license through the documented local check or existing account. If access is missing, explain which capability requires it and suggest checking with their organization’s license administrator. Never request license secrets. Optional plugins do not block unrelated tasks. For a declared Maysano plugin, match its `store_plugin_id` exactly in https://plugins.maysano.com/api/plugin-index. For setup or access information, use only the matching `codex_info_url` from the index. If the index, ID or information URL is unavailable, report that the information link is unavailable and continue any supported local work. Do not guess a link. A listing does not establish compatibility or entitlement." + "\n\n" + STORE_PURCHASE_GUIDANCE


def _install_packages(text):
    """Read package operands in documented pip commands without executing them."""
    packages = set()
    code = re.findall(r"`{3}(?:sh|bash|shell|console)?[ \t]*\n(.*?)^`{3}[ \t]*$|`([^`\n]+)`", text, re.S | re.M)
    for block, inline in code:
        for line in (block or inline).replace("\\\n", " ").splitlines():
            match = re.fullmatch(r"\s*(?:\$ )?(?:python(?:3(?:\.\d+)?)? -m pip|(?:uv )?pip3?) install (.+)", line)
            if not match:
                continue
            try:
                args = iter(shlex.split(match[1], comments=True))
            except ValueError:
                continue
            for arg in args:
                if arg in {"-f", "--find-links", "-i", "--index-url", "--extra-index-url", "-c", "--constraint", "-r", "--requirement", "--target"}:
                    next(args, None)
                    continue
                try:
                    if arg.endswith(".whl"):
                        name = parse_wheel_filename(PurePosixPath(arg).name)[0]
                    else:
                        name = Requirement(arg).name
                    packages.add(canonicalize_name(name))
                except (InvalidRequirement, InvalidWheelFilename):
                    continue
    return packages


def check_install_commands(text, plugins):
    packages = _install_packages(text)
    expected = {"open-data-products"}
    for plugin in plugins or []:
        if isinstance(plugin, dict):
            name = plugin.get("package") or plugin.get("id")
            if name:
                expected.add(name)
    missing = sorted(name for name in expected if canonicalize_name(name) not in packages)
    if missing:
        raise ValueError("Include a copyable install command in the checks for " + ", ".join(missing))


def check_guidance(body, plugins=None, sdk=None, *, kind="skill"):
    """Reject missing, empty, placeholder or non-actionable prerequisite guidance."""
    matches=list(re.finditer(r'^## Checks for Claude and Codex[ \t]*$',body,re.MULTILINE))
    if len(matches)!=1:
        raise ValueError('Include one Checks for Claude and Codex section in SKILL.md')
    remainder=body[matches[0].end():]
    following=re.search(r'^#{1,2}[ \t]+',remainder,re.MULTILINE)
    text=remainder[:following.start()] if following else remainder
    text=re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL).strip()
    if SHARED_GUIDANCE not in text:
        raise ValueError('Keep the mandatory shared Claude and Codex guidance unchanged from the template')
    full_text=text
    text=text.replace(SHARED_GUIDANCE, '', 1).strip()
    if 'Add the local input and output checks needed for this task.' in text:
        raise ValueError('Replace the task-specific template placeholder with actual checks')
    if len(text)<40 or not re.search(r'\b(?:check|checks|verify|confirm|inspect|test)\b',text,re.I):
        raise ValueError('Add task-specific local prerequisite checks for Claude and Codex')
    action=r'\b(?:install(?:ation|ed|ing)?|setup|missing|unavailable|not required|no (?:additional |external )?(?:sdk|plugins?|dependencies|prerequisites)|none (?:are |is )?required)\b'
    if not re.search(action,text,re.I):
        raise ValueError('Explain installation, missing prerequisites or that none are required in the checking section')
    if isinstance(sdk,dict) and sdk.get('constraint') and not (re.search(r'\b(?:sdk|open-data-products)\b',text,re.I) and re.search(r'\b(?:install(?:ation|ed|ing)?|missing|unavailable)\b',text,re.I)):
        raise ValueError('Explain how to check and install the required SDK in the checking section')
    for plugin in plugins or []:
        if not isinstance(plugin,dict) or plugin.get('required') is not True:
            continue
        ident=plugin.get('id')
        if not isinstance(ident,str) or ident.lower() not in text.lower() or not re.search(r'\b(?:install(?:ation|ed|ing)?|missing|unavailable)\b',text,re.I):
            raise ValueError('Include checks and installation guidance for each required plugin')
        store_id=plugin.get('store_plugin_id')
        if store_id and (not isinstance(store_id,str) or store_id.lower() not in text.lower() or 'https://plugins.maysano.com/api/plugin-index' not in full_text):
            raise ValueError('Include the required plugin store ID and product lookup guidance')
        if plugin.get('license_class') == 'commercial' and not (re.search(r'\blicen[cs]e\b',text,re.I) and re.search(r'\b(?:check|verify|confirm|inspect|valid|entitlement|access|licensed)\b',text,re.I)):
            raise ValueError('Explain how to check existing access to the required commercial plugin')
    if kind == "skill":
        check_install_commands(text, plugins)
    return True
