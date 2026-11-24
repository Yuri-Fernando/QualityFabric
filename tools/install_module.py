"""Non-destructive, auditable installer for a second repository."""
import argparse
from pathlib import Path
import shutil
import sys

SOURCE = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    target = args.target.resolve()
    if not target.is_dir():
        sys.exit(f'ERROR: Target directory does not exist: {target}')
    pairs = [
        (SOURCE / 'packages/qa-core', target / 'packages/qa-core'),
        (SOURCE / 'skills/quality-fabric', target / '.claude/skills/quality-fabric'),
    ]
    for src, dst in pairs:
        if dst.exists():
            print(f'SKIP existing destination (never overwrite): {dst}')
            continue
        print(f'{"INSTALL" if args.apply else "DRY RUN"}: {src} -> {dst}')
        if args.apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(src, dst)
    if not args.apply:
        print('No files changed. Pass --apply to install.')


if __name__ == '__main__':
    main()
