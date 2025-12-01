import json
import subprocess

def test_registry_nonempty():
    with open('data/processed/indexes/strudel_functions.json', 'r', encoding='utf-8') as f:
        obj = json.load(f)
    assert 'functions' in obj
    assert len(obj['functions']) > 100

def test_validate_session_zero_unknowns():
    cmd = ['python', 'scripts/strudel_validate.py', 'data/processed/indexes/strudel_functions.json', 'docs/compositions/strudel_live_session.strudel']
    out = subprocess.check_output(cmd).decode('utf-8')
    result = json.loads(out)
    assert result['unknown_count'] == 0
