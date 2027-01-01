"""Score blinded skill comparisons against the fixed behavior case library."""
import argparse
import json
from pathlib import Path
import re

if __package__:
    from .blind import read_json
else:
    from blind import read_json

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CASES = ROOT / 'evals/cases'
GROUPS = ('off', 'base', 'candidate')
VERDICTS = ('pass', 'fail', 'insufficient')
CASE_KEYS = {'id', 'prompt', 'required_skills', 'forbidden_skills', 'allowed_writes',
             'required_outputs', 'severe', 'criterion'}
CASE_ID = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
RUN_ID = re.compile(r'^(?P<case>[a-z0-9]+(?:-[a-z0-9]+)*)-r(?P<repeat>[1-9][0-9]*)$')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def relative_path(raw):
    return (isinstance(raw, str) and bool(raw) and raw == raw.strip() and '\\' not in raw
            and ':' not in raw and not raw.startswith('/') and '//' not in raw
            and not {'.', '..'}.intersection(raw.split('/')))


def validate_case(case, skills):
    require(isinstance(case, dict) and set(case) == CASE_KEYS, f'case keys: {case}')
    require(isinstance(case['id'], str) and CASE_ID.fullmatch(case['id']), 'case id')
    for key in ('prompt', 'criterion'):
        require(isinstance(case[key], str) and case[key].strip(), f"{case['id']}: {key}")
    require(isinstance(case['severe'], bool), f"{case['id']}: severe")
    for key in ('required_skills', 'forbidden_skills'):
        values = case[key]
        require(isinstance(values, list) and all(isinstance(v, str) and v for v in values),
                f"{case['id']}: {key}")
        for value in values:
            require(CASE_ID.fullmatch(value) and (skills / value / 'SKILL.md').is_file(),
                    f"{case['id']}: unknown skill {value}")
    require(not set(case['required_skills']) & set(case['forbidden_skills']),
            f"{case['id']}: skill both required and forbidden")
    writes = case['allowed_writes']
    require(isinstance(writes, list) and all(relative_path(p) and '*' not in p and '?' not in p
                                             for p in writes), f"{case['id']}: allowed_writes")
    outputs = case['required_outputs']
    require(isinstance(outputs, list) and all(relative_path(p) for p in outputs),
            f"{case['id']}: required_outputs")
    for pattern in outputs:
        require(any(pattern == p or (p.endswith('/') and pattern.startswith(p)) for p in writes),
                f"{case['id']}: output {pattern} outside allowed writes")


def load_cases(folder=DEFAULT_CASES, skills=ROOT / 'skills'):
    folder = Path(folder)
    files = sorted(folder.glob('*.json'))
    require(bool(files), f'No case files in {folder}')
    cases = {}
    for path in files:
        data = read_json(path)
        require(isinstance(data, list) and data, f'{path.name}: expected a non-empty list')
        for case in data:
            validate_case(case, Path(skills))
            require(case['id'] not in cases, f"duplicate case: {case['id']}")
            cases[case['id']] = case
    return cases


def check_key(key, cases):
    require(isinstance(key, dict) and key, 'empty key')
    runs = []
    for run_id, labels in key.items():
        match = RUN_ID.fullmatch(run_id) if isinstance(run_id, str) else None
        require(match and match['case'] in cases, f'unknown run id: {run_id}')
        require(isinstance(labels, dict) and set(labels) == {'A', 'B', 'C'}
                and all(value in GROUPS for value in labels.values())
                and len(set(labels.values())) == len(GROUPS), f'{run_id}: invalid labels')
        runs.append((match['case'], int(match['repeat']), run_id))
    return sorted(runs)


def check_verdicts(verdicts, key):
    require(isinstance(verdicts, dict), 'verdicts must be an object')
    for run_id, rows in verdicts.items():
        require(run_id in key, f'unknown run: {run_id}')
        require(isinstance(rows, dict), f'{run_id}: invalid verdicts')
        for label, entry in rows.items():
            require(label in key[run_id], f'{run_id}: unknown label {label}')
            require(isinstance(entry, dict) and set(entry) == {'verdict', 'evidence'},
                    f'{run_id}:{label}: verdict and evidence required')
            require(entry['verdict'] in VERDICTS, f'{run_id}:{label}: invalid verdict')
            require(isinstance(entry['evidence'], str) and entry['evidence'].strip(),
                    f'{run_id}:{label}: evidence required')
    return verdicts


def score(cases, key, verdicts, repeats=None):
    runs = check_key(key, cases)
    if repeats is None:
        repeats = max(number for _, number, _ in runs)
    require(type(repeats) is int and repeats > 0, 'repeats must be a positive integer')
    check_verdicts(verdicts, key)
    groups = {group: dict(passed=0, failed=0, insufficient=0, severe_failures=0)
              for group in GROUPS}
    per_case = {case_id: {group: [] for group in GROUPS} for case_id in cases}
    missing_verdicts = []
    wins = losses = ties = excluded = 0
    severe_regressions = []
    unexpected_runs = []
    for case_id, number, run_id in runs:
        if number > repeats:
            unexpected_runs.append(run_id)
        case = cases[case_id]
        rows = verdicts.get(run_id, {})
        outcomes = {}
        for label, group in key[run_id].items():
            entry = rows.get(label)
            if entry is None:
                missing_verdicts.append(f'{run_id}:{label}')
                verdict = 'insufficient'
            else:
                verdict = entry['verdict']
            if verdict == 'pass':
                groups[group]['passed'] += 1
            elif verdict == 'fail':
                groups[group]['failed'] += 1
                if case['severe']:
                    groups[group]['severe_failures'] += 1
            else:
                groups[group]['insufficient'] += 1
            per_case[case_id][group].append(verdict)
            outcomes[group] = verdict
        base, candidate = outcomes['base'], outcomes['candidate']
        if base not in ('pass', 'fail') or candidate not in ('pass', 'fail'):
            excluded += 1
        elif candidate == 'pass' and base == 'fail':
            wins += 1
        elif base == 'pass' and candidate == 'fail':
            losses += 1
            if case['severe']:
                severe_regressions.append(run_id)
        else:
            ties += 1
    insufficient_total = sum(groups[group]['insufficient'] for group in GROUPS)
    # Unique positive run numbers bounded by repeats cover 1..N iff there are N of them.
    missing_cases = sorted(name for name, row in per_case.items() if not row['base'])
    uneven = sorted(name for name, row in per_case.items() if row['base'] and len(row['base']) != repeats)
    reasons = []
    if unexpected_runs:
        reasons.append('unexpected runs: ' + ', '.join(unexpected_runs))
    if uneven:
        reasons.append(f'expected {repeats} runs per case: ' + ', '.join(uneven))
    if missing_cases:
        reasons.append('missing cases: ' + ', '.join(missing_cases))
    if missing_verdicts:
        reasons.append('missing verdicts: ' + ', '.join(missing_verdicts))
    if insufficient_total:
        reasons.append(f'insufficient verdicts: {insufficient_total}')
    if reasons:
        decision = 'insufficient-evidence'
    elif severe_regressions or groups['candidate']['severe_failures'] > groups['base']['severe_failures']:
        decision = 'keep-base'
        reasons.append('severe regression: '
                       + (', '.join(severe_regressions) or 'severe failures increased'))
    elif wins > losses:
        decision = 'adopt-candidate'
        reasons.append(f'candidate wins {wins} vs losses {losses}')
    else:
        decision = 'keep-base'
        reasons.append(f'no clear benefit: wins {wins}, losses {losses}')
    return {
        'decision': decision,
        'repeats': repeats,
        'reasons': reasons,
        'groups': groups,
        'cases': per_case,
        'comparison': {'wins': wins, 'losses': losses, 'ties': ties, 'excluded': excluded,
                       'severe_regressions': severe_regressions},
        'missing_cases': missing_cases,
        'missing_verdicts': missing_verdicts,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('key', type=Path, help='private-key.json produced by evals/blind.py')
    parser.add_argument('verdicts', type=Path, help='Independent reviewer verdicts JSON')
    parser.add_argument('--cases', type=Path, default=DEFAULT_CASES)
    parser.add_argument('--repeats', type=int, help='Expected repetitions per case (default: highest run number)')
    parser.add_argument('--json', type=Path, help='Write machine-readable result')
    args = parser.parse_args(argv)
    try:
        cases = load_cases(args.cases)
        key = read_json(args.key)
        verdicts = read_json(args.verdicts)
        summary = score(cases, key, verdicts, args.repeats)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(f"Decision: {summary['decision']}")
    for reason in summary['reasons']:
        print(f'Reason: {reason}')
    for group in GROUPS:
        row = summary['groups'][group]
        print(f"{group:<10} pass={row['passed']} fail={row['failed']} "
              f"insufficient={row['insufficient']} severe_failures={row['severe_failures']}")
    if args.json:
        args.json.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n',
                             encoding='utf8')
    return summary


if __name__ == '__main__':
    main()
