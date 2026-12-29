"""Prepare anonymous comparisons from independent, externally collected outputs."""
import json
from pathlib import Path
import secrets
import sys


def prepare(records):
    if not records:
        raise ValueError('No cases')
    public, key = {}, {}
    for case, row in records.items():
        if set(row) != {'off', 'base', 'candidate'} or not all(
                isinstance(v, str) and v.strip() for v in row.values()):
            raise ValueError(f'Incomplete case: {case}')
        names = list(row)
        secrets.SystemRandom().shuffle(names)
        key[case] = dict(zip('ABC', names))
        public[case] = {k: row[v] for k, v in key[case].items()}
    return public, key


if __name__ == '__main__':
    source, dest = map(Path, sys.argv[1:])
    public, key = prepare(json.loads(source.read_text(encoding='utf-8-sig')))
    dest.mkdir()
    for name, data in [('private-key', key), ('review', public)]:
        (dest / (name + '.json')).write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding='utf8')
