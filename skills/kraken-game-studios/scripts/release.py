"""Check a build checklist and local file presence. Never approve releases."""
import argparse
import csv
import json
import stat
from pathlib import Path

FIELDS = ['gate', 'build', 'required', 'status', 'evidence']


def evidence_issue(root, name, checklist):
    if not name:
        return 'missing evidence path'
    parts = name.replace('\\', '/').split('/')
    if ':' in name or any(p in ('', '.', '..') or p.endswith((' ', '.')) for p in parts):
        raise ValueError('use a relative evidence path inside the checklist directory')
    target = root
    for part in parts:
        target = target / part
        if target.is_symlink() or getattr(target, 'is_junction', lambda: False)():
            raise ValueError('links are not evidence')
    if root not in target.resolve().parents:
        raise ValueError('evidence escapes the checklist directory')
    try:
        info = target.stat()
    except (FileNotFoundError, NotADirectoryError):
        return 'file missing'
    if not stat.S_ISREG(info.st_mode) or not info.st_size:
        return 'expected a nonempty regular file'
    if target.samefile(checklist):
        raise ValueError('the checklist cannot serve as evidence')


def check(path, build):
    if not build.strip() or path.is_symlink() or not path.is_file():
        raise ValueError('expected a build ID and a regular checklist file')
    root = path.parent.resolve()
    required, seen, blockers, optional = 0, set(), {}, {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != FIELDS:
            raise ValueError('expected ' + ','.join(FIELDS))
        for row in reader:
            if len(row) != len(FIELDS) or any('\0' in v or '\n' in v or '\r' in v for v in row):
                raise ValueError(f'bad fields on line {reader.line_num}')
            gate, version, need, status, file = (v.strip() for v in row)
            if not gate or gate.casefold() in seen:
                raise ValueError(f'empty or duplicate gate on line {reader.line_num}')
            seen.add(gate.casefold())
            if version != build:
                raise ValueError(f'{gate} has the wrong build')
            if need not in ('yes', 'no') or status not in ('pass', 'fail', 'partial', 'untested'):
                raise ValueError(f'{gate} has invalid required or status value')
            required += need == 'yes'
            issue = evidence_issue(root, file, path) if file or status == 'pass' else None
            if status != 'pass' or issue:
                dest = blockers if need == 'yes' else optional
                dest[gate] = {'status': status, 'evidence_issue': issue}
    if not required:
        raise ValueError('include at least one required gate')
    return {'build': build, 'total': len(seen), 'required': required,
            'blockers': blockers, 'optional_issues': optional,
            'scope': 'Checklist and file presence only. Review evidence before deciding.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checklist', type=Path)
    parser.add_argument('--build', required=True)
    args = parser.parse_args()
    try:
        report = check(args.checklist, args.build)
    except (OSError, ValueError, RuntimeError, csv.Error) as exc:
        print(json.dumps({'error': str(exc)}))
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return int(bool(report['blockers']))


if __name__ == '__main__':
    raise SystemExit(main())
