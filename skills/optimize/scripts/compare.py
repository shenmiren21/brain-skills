"""Compare paired, lower-is-better measurements from one project."""
import argparse
import json
import math
from pathlib import Path
from statistics import median


def compare(records, project):
    if not isinstance(records, list) or not records:
        raise ValueError('Expected a nonempty array')
    pairs = {}
    context = None
    for row in records:
        if not isinstance(row, dict) or row.get('project') != project or not project.strip():
            raise ValueError('Invalid record or project mismatch')
        current = tuple(row.get(key) for key in ('workload', 'environment', 'unit', 'checks'))
        run = row.get('run')
        if not all(isinstance(field, str) and field.strip() for field in (*current, run)):
            raise ValueError('Missing context or pair ID')
        if context is not None and current != context:
            raise ValueError('Workload, environment, unit or checks changed')
        context = current
        value = row.get('value')
        if row.get('passed') is not True or type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError('Failed check or invalid measurement')
        phase = row.get('phase')
        pair = pairs.setdefault(run, {})
        if phase not in ('before', 'after') or phase in pair:
            raise ValueError('Unknown or duplicate phase')
        pair[phase] = value
    if len(pairs) < 3 or any(len(pair) != 2 for pair in pairs.values()):
        raise ValueError('Require at least three pairs and no incomplete runs')
    savings = [pair['before'] - pair['after'] for pair in pairs.values()]
    return dict(unit=context[2], pairs=len(pairs),
                before=median(pair['before'] for pair in pairs.values()),
                after=median(pair['after'] for pair in pairs.values()),
                median_saving=median(savings), slower_pairs=sum(value < 0 for value in savings),
                worst_saving=min(savings))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('metrics', type=Path)
    parser.add_argument('--project', required=True)
    args = parser.parse_args()
    try:
        records = json.loads(args.metrics.read_text(encoding='utf-8-sig'))
        print(json.dumps(compare(records, args.project), allow_nan=False))
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
