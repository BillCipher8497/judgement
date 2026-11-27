"""Run the frozen separate reader with writes confined to this new task."""
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROUND12 = TASK.parents[1] / 'round12'
sys.path.insert(0, str(ROUND12 / 'N14'))
from lib14 import log, save, sha, stamp


def main():
    assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
    source = ROUND12 / 'N14/verify.py'
    binding = {
        'utc': stamp(), 'reader_sha256': sha(source),
        'adapter_sha256': sha(Path(__file__)),
        'input_source_freeze_sha256': sha(ROUND12 / 'N14/results/sources.json'),
        'scope': 'Only verification-output and logging redirection; no input/source mutation.'
    }
    save(TASK / 'results/binding.json', binding)
    spec = importlib.util.spec_from_file_location('round13_readonly_n14_review', source)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    input_root = (ROUND12 / 'N14/results').resolve()

    def redirected_save(path, value):
        path = Path(path).resolve()
        assert path.parent == input_root
        assert path.name in ('verification_progress.json', 'verification.json')
        save(TASK / 'results' / path.name, value)

    reader.save = redirected_save
    reader.log = lambda folder, message: log(TASK, message)
    reader.main()
    assert sha(source) == binding['reader_sha256']
    result = json.loads((TASK / 'results/verification.json').read_text())
    assert result['n_contexts'] == 34656 and result['n_fits'] == 20
    assert result['scientific_game_blocks'] == 0
    save(TASK / 'results/complete.json', {
        'utc': stamp(), 'binding': binding,
        'verification_sha256': sha(TASK / 'results/verification.json'),
        'scope': 'Separate frozen reader passed; all round12 inputs remained read-only.'
    })
    log(TASK, 'Read-only N14 review complete; raw data, models, source and gates unchanged.')


if __name__ == '__main__':
    main()
