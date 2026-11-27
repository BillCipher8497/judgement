"""Read-only access to the previously frozen finite decision population."""
import hashlib
import json
import os
import sys
import time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND13 = HERE.parent
ROUND12 = ROUND13.parent / 'round12'
sys.path.insert(0, str(ROUND12 / 'N9'))
import n9lib as B
from common import log, save, sha, stamp
sys.path.insert(0, str(HERE))

TAGS = B.TAGS


def check():
    assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])


def conditions():
    for tag in TAGS:
        cached = {r.kid: r for r in B.rows(B.load(ROUND12 / 'N9/results' / tag / 'data.npz'))}
        records = json.loads((ROUND13 / 'N19/results' / tag / 'contexts.json').read_text())
        yield tag, cached, records


def moment_constraints(r):
    rows = [[1]*len(r.F)]
    rhs = [F(1)]
    for card in range(r.F.shape[1]):
        for owner in range(3):
            row = [int(value == owner) for value in r.F[:, card]]
            rows.append(row)
            rhs.append(F(sum(row[int(i)] for i in r.posterior), r.count))
    return rows, rhs


def action_data(tag, r):
    data = B.load(ROUND12 / 'N12/results' / tag / f'{r.kid:07d}.npz')
    assert len(data['Q']) == len(r.F)
    assert B.np.array_equal(data['posterior'], r.posterior)
    difference = [int(row[1]) - int(row[0]) for row in data['Q']]
    true = sum((F(difference[int(i)], r.count) for i in r.posterior), F(0))
    assert true != 0
    return difference, true, data


def inputs():
    paths = []
    for tag in TAGS:
        paths += [ROUND12 / 'N9/results' / tag / 'data.npz',
                  ROUND13 / 'N19/results' / tag / 'contexts.json',
                  ROUND13 / 'N19/results' / tag / 'summary.json']
        for rec in json.loads((ROUND13 / 'N19/results' / tag / 'contexts.json').read_text()):
            paths.append(ROUND12 / 'N12/results' / tag / f"{rec['key_id']:07d}.npz")
    return paths


def freeze(folder, source_paths, input_paths):
    record = {'sources': {str(p.resolve()): sha(p) for p in source_paths},
              'inputs': {str(p.resolve()): sha(p) for p in input_paths}}
    path = folder / 'sources.json'
    if path.exists():
        assert json.loads(path.read_text()) == record
    else:
        save(path, record)
    return record


def guard(record):
    check()
    assert all(sha(Path(p)) == value for p, value in record['sources'].items())


def full_input_check(record):
    assert all(sha(Path(p)) == value for p, value in record['inputs'].items())
