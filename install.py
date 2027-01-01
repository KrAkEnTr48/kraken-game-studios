"""Copy the reviewed skill into a local skills folder. No downloads or replacement."""
import argparse
from pathlib import Path
import shutil
import sys
import tempfile

def main():
    name = 'kraken-game-studios'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skills-dir', type=Path, default=Path.home()/'.agents'/'skills',
                        help='folder containing your local skills')
    parser.add_argument('--check',action='store_true',help='show the destination without copying')
    args = parser.parse_args()
    src = Path(__file__).resolve().parent/'skills'/name
    root = args.skills_dir.expanduser().resolve()
    dst = root/name
    if not (src/'SKILL.md').is_file() or not (src/'LICENSE').is_file():
        parser.error('Expected the complete project archive beside this installer.')
    if dst.is_symlink() or dst.exists():
        parser.error('Destination exists. Move the previous copy aside before installing.')
    if src == root or src in root.parents:
        parser.error('Choose a destination outside the source skill.')
    for file in src.rglob('*'):
        if file.is_symlink() or (not file.is_file() and not file.is_dir()):
            parser.error('Unexpected file type. Use an unmodified source archive.')
    if args.check:
        print('Ready to install at', dst)
        return
    root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as td:
        tmp = Path(td)/name
        shutil.copytree(src,tmp,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.DS_Store'))
        if dst.exists() or dst.is_symlink():
            parser.error('Destination already in use.')
        tmp.rename(dst)
    print('Installed at',dst)
    print('Try $kraken-game-studios in Codex. For ChatGPT use the ZIP upload where supported.')

if __name__=='__main__':
    try:
        main()
    except OSError as exc:
        sys.exit(str(exc))
