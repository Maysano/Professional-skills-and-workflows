"""Refresh checked-in installable folders from the reviewed product definitions."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from library import ROOT

def main():
    with tempfile.TemporaryDirectory() as temp:
        out=Path(temp)/'packages'
        subprocess.run([sys.executable,str(ROOT/'scripts/build_skills.py'),str(out)],check=True)
        for package in out.iterdir():
            destination=ROOT/'skills'/package.name
            if destination.is_symlink(): raise ValueError(f'refusing symlink destination: {destination}')
            # Generated files can be replaced, but unrelated files are not removed.
            shutil.copytree(package,destination,dirs_exist_ok=True)
    print('Refreshed checked-in skill folders. Review changes and remove obsolete files explicitly.')
if __name__=='__main__': main()
