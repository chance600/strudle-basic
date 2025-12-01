import os

def test_conductor_files_exist():
    assert os.path.exists('docs/editor/conductor.html')
    assert os.path.exists('docs/editor/assets/conductor.js')
    assert os.path.exists('docs/editor/presets/controller_launchpad.json')
    assert os.path.exists('docs/editor/presets/controller_keyboard.json')
    assert os.path.exists('data/processed/indexes/hydra_harness/index.html')

def test_conductor_html_has_scene_and_audit():
    with open('docs/editor/conductor.html','r',encoding='utf-8') as f:
        html=f.read()
    assert 'id="sceneMode"' in html
    assert 'id="sceneStability"' in html
    assert 'id="transitions"' in html
    assert 'id="exportAudit"' in html
    assert 'id="sceneStatus"' in html
    assert 'id="fps"' in html
    assert 'id="stability"' in html
    assert 'id="comp_key"' in html
    assert 'id="comp_scale"' in html
    assert 'id="comp_style"' in html
    assert 'id="comp_bars"' in html
    assert 'id="comp_density"' in html
    assert 'id="generate"' in html
    assert 'id="comp_match"' in html
    assert 'id="comp_model"' in html
    assert 'id="comp_model_name"' in html
    assert 'id="comp_max_tokens"' in html

def test_conductor_js_has_audit_and_prefs():
    with open('docs/editor/assets/conductor.js','r',encoding='utf-8') as f:
        js=f.read()
    assert 'function audit(' in js
    assert 'function exportAudit(' in js
    assert 'conductor_audit_log' in js
    assert 'conductor_prefs' in js
    assert 'SCENE_STABILITY' in js
    assert 'TRANSITIONS' in js
    assert 'function generatePattern(' in js
    assert 'match = !!' in js
    assert 'parsePrompt(' in js
    assert '/api/generate' in js
