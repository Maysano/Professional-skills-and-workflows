"""Strict SemVer precedence and a small explicit comparator-range grammar."""
import re
from functools import total_ordering

PATTERN = re.compile(r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$')
COMPARATOR = re.compile(r'^(>=|<=|>|<|==|=)?(.+)$')

@total_ordering
class Version:
    def __init__(self, value):
        if not isinstance(value,str): raise ValueError('version must be text')
        m=PATTERN.fullmatch(value)
        if not m: raise ValueError(f'invalid SemVer: {value}')
        self.core=tuple(int(x) for x in m.group(1,2,3)); self.pre=m.group(4)
        if self.pre and any(p.isdigit() and len(p)>1 and p[0]=='0' for p in self.pre.split('.')):
            raise ValueError(f'invalid SemVer prerelease: {value}')
        self.value=value
    def _prekey(self):
        if self.pre is None: return (1, ())
        return (0, tuple((0,int(x)) if x.isdigit() else (1,x) for x in self.pre.split('.')))
    def __eq__(self,other):
        if not isinstance(other,Version): return NotImplemented
        return self.core==other.core and self._prekey()==other._prekey()
    def __lt__(self,other):
        if not isinstance(other,Version): return NotImplemented
        return (self.core,self._prekey()) < (other.core,other._prekey())

def satisfies(value, constraint):
    """All whitespace/comma separated exact or comparison terms must match."""
    if not isinstance(constraint,str) or not constraint.strip(): raise ValueError('constraint is unknown')
    version=Version(value)
    checks=[]
    for token in constraint.replace(',',' ').split():
        match=COMPARATOR.fullmatch(token)
        if not match: raise ValueError(f'invalid comparator {token}')
        op=match.group(1) or '='; other=Version(match.group(2))
        checks.append({'=':version==other,'==':version==other,'>':version>other,'>=':version>=other,'<':version<other,'<=':version<=other}[op])
    return all(checks)
