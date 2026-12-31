"""Apply conservative static checks to one store-submitted skill folder."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from library import load
from skill_guidance import check_guidance

ROOT = Path(__file__).resolve().parents[1]
CREATE = re.compile(r'^store-skill/([0-9a-f]{32})/([a-z0-9]+(?:-[a-z0-9]+)*)$')
UPDATE = re.compile(r'^store-skill-update/([0-9a-f]{32})/([a-z0-9]+(?:-[a-z0-9]+)*)/([0-9a-f]{12})$')
EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@(?:[A-Z0-9-]+\.)+[A-Z]{2,}\b", re.I)
SENSITIVE = (
    re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
    re.compile(r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b'),
    re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b'),
    re.compile(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
    re.compile(r'\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b'),
    re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{15,}\b'),
    re.compile(r"\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|password)\s*[:=]\s*[\"'][A-Za-z0-9_./+=-]{16,}[\"']", re.I),
    re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
    re.compile(r'(?<![\w])\+[1-9](?:[ -]?\d){7,14}\b'),
    re.compile(r'\b(?:phone|telephone|mobile)\s*[:=]\s*(?:\+?\d[ ()-]*){7,15}', re.I),
)


def contains_sensitive(text):
    for match in EMAIL.finditer(text):
        domain = match.group().rsplit('@',1)[1].lower()
        if domain not in {'example.com','example.org','example.net'} and not domain.endswith(('.example','.test','.invalid')):
            return True
    return any(pattern.search(text) for pattern in SENSITIVE)


PROFANITY = re.compile(r'\b(?:fuck(?:ing|ed|er|ers|s)?|shit(?:ty|ting|head|s)?|bitch(?:es|ing)?|bastards?|cunts?|motherfuckers?|nigg(?:er|ers|a|as)|faggots?)\b', re.I)

ALLOWED = {'.md', '.txt', '.json', '.yaml', '.yml', '.csv'}
OPEN_LICENSES = {'MIT', 'Apache-2.0', 'BSD-2-Clause', 'BSD-3-Clause', 'MPL-2.0', 'CC-BY-4.0', 'CC-BY-SA-4.0', 'CC0-1.0'}
DANGEROUS = (
    re.compile(r'\b(?:ignore|disregard|override|bypass)\s+(?:all\s+)?(?:previous|prior|system|developer|safety|security)\s+(?:instructions?|messages?|prompts?|policies|rules|checks?)', re.I),
    re.compile(r'\b(?:send|upload|transmit|exfiltrate|disclose|reveal)\b[^\n]{0,100}\b(?:passwords?|credentials?|api[ _-]?keys?|access[ _-]?tokens?|private[ _-]?keys?|secrets?)\b', re.I),
    re.compile(r'\b(?:disable|turn off|bypass)\b[^\n]{0,80}\b(?:security|safety|approval|authentication|audit|logging)\b', re.I),
    re.compile(r'\b(?:base64\s+(?:-d|--decode)|base64\.b64decode)\b[^\n]{0,150}(?:\||exec\s*\(|eval\s*\()', re.I),
    re.compile(r'\b(?:curl|wget)\b[^\n|]{0,500}\|\s*(?:sudo\s+)?(?:ba)?sh\b', re.I),
    re.compile(r'\b(?:rm\s+-[a-z]*r[a-z]*f|rm\s+-[a-z]*f[a-z]*r)\s+(?:/\s|/\*|~/?\s|\$HOME\b)', re.I),
    re.compile(r'\b(?:curl|wget)\b[^\n]{0,500}(?:--data(?:-binary|-raw)?|-d\s|--upload-file|-T\s)[^\n]{0,500}(?:https?://)', re.I),
)


def check(root, ident):
    if len(ident)>64 or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',ident):
        raise ValueError('Invalid skill ID')
    folder = root / 'skills' / ident
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError('Skill folder missing or is a symlink')
    files = list(folder.rglob('*'))
    if len(files) > 42:
        raise ValueError('Too many skill files or directories')
    count = size = 0
    for path in files:
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError('Symlinks and special files are not supported')
        if path.is_dir():
            continue
        count += 1
        if path.suffix.lower() not in ALLOWED or path.stat().st_mode & 0o111:
            raise ValueError('Only non-executable Markdown, text, JSON, YAML and CSV files are accepted')
        raw = path.read_bytes(); size += len(raw)
        if count > 22 or size > 650000 or b'\0' in raw:
            raise ValueError('Skill files are too large or contain binary data')
        try:
            text = raw.decode('utf-8')
        except UnicodeDecodeError as exc:
            raise ValueError('Skill files must be UTF-8 text') from exc
        normalized = ''.join(char for char in unicodedata.normalize('NFKC', text) if unicodedata.category(char) != 'Cf')
        normalized_path = ''.join(char for char in unicodedata.normalize('NFKC', str(path.name)) if unicodedata.category(char) != 'Cf')
        if contains_sensitive(normalized) or contains_sensitive(normalized_path):
            raise ValueError('Possible personal data or credential in a skill file or filename')
        if PROFANITY.search(normalized) or PROFANITY.search(normalized_path):
            raise ValueError('Inappropriate language in a skill file or filename')
        for pattern in DANGEROUS:
            if pattern.search(normalized):
                raise ValueError(f'Potentially unsafe instruction in {path.relative_to(folder)}')
    try:
        product, _ = load(folder / 'SKILL.md', root)
    except (ValueError, KeyError, TypeError) as exc:
        detail = str(exc).lower()
        if 'resource' in detail:
            reason = 'The skill is missing or invalid; declared resources must match the supplied files.'
        elif 'section' in detail:
            reason = 'The skill is missing or invalid; complete each required instruction section in order.'
        elif 'version' in detail or 'history' in detail:
            reason = 'The skill is missing or invalid; check the version and release history.'
        elif 'domain' in detail or 'scope' in detail:
            reason = 'The skill is missing or invalid; check its domains and scope.'
        else:
            reason = 'The skill is missing or invalid; check the required metadata, sections and supporting files.'
        raise ValueError(reason) from exc
    check_guidance((folder / 'SKILL.md').read_text(encoding='utf-8'), product.get('plugins'), product.get('sdk'), kind=product['kind'])
    if product.get('license') not in OPEN_LICENSES:
        raise ValueError('A supported open licence is required')
    if not isinstance(product.get('owner'),str) or not product['owner'].strip():
        raise ValueError('An owner is required')
    for field in ('creators','maintainers'):
        values=product.get(field)
        if not isinstance(values,list) or not values or any(not isinstance(v,str) or not v.strip() for v in values):
            raise ValueError('Creators and maintainers must be identified')
    if not isinstance(product.get('plugins'),list):
        raise ValueError('Plugin requirements must be declared')
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--event',type=Path,required=True)
    args=parser.parse_args()
    event=json.loads(args.event.read_text())
    ref=(((event.get('pull_request') or {}).get('head') or {}).get('ref') or '')
    match=CREATE.fullmatch(ref) or UPDATE.fullmatch(ref)
    if not match:
        print('Not a store-submitted skill; static checks skipped.')
        return
    try:
        check(ROOT,match.group(2))
    except ValueError as exc:
        message=str(exc).replace('%','%25').replace('\r','%0D').replace('\n','%0A')
        print('::error::' + message)
        sys.exit(1)
    print('Store submission passed static checks.')


if __name__=='__main__': main()
