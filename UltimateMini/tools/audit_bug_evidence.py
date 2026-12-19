"""Bind original-only issue observations to the accepted PRG and saved captures."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'tests/evidence'
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
accepted = digest(ROOT / 'build/SpaceTaxi-Ultimate.dali.prg')
assert accepted == '5dfdd81edf6ce4561d49a248e77e2dff115bdd8556c5919e45a22c3b4ec26bbe'
ram_captures = {}


def check_captures(value, folder):
    if isinstance(value, dict):
        if {'file', 'size', 'sha256', 'bank'} <= value.keys():
            path = folder / value['file']
            assert path.resolve().parent == folder.resolve()
            assert value['bank'] == 'ram' and value['size'] == 65536
            assert path.stat().st_size == value['size']
            assert digest(path) == value['sha256'], path
            ram_captures[str(path.relative_to(ROOT))] = value['sha256']
        for child in value.values():
            check_captures(child, folder)
    elif isinstance(value, list):
        for child in value:
            check_captures(child, folder)


multiplayer = []
for players in (2, 4):
    for scenario in ('single-shift', 'standard-secret'):
        path = EVIDENCE / f'bug-audit-multiplayer/{players}-players-{scenario}-pal/qualification.json'
        report = json.loads(path.read_text())
        assert report['status'] == 'passed' and report['candidate_sha256'] == accepted
        assert report['players'] == players and report['scenario'] == scenario
        assert not report['disk_attached']
        assert len(report['endings']) == players
        assert all(item['pass'] and item['highscore_prompt_seen'] for item in report['endings'])
        assert all(item['first_loop_checks']['original_ending_canvas_920_cells']['pass']
                   and item['first_loop_checks']['original_ending_canvas_920_color_low_nibbles']['pass']
                   for item in report['endings'])
        assert all(item['hits'] == 0 for item in report['disk_guards'])
        check_captures(report, path.parent)
        multiplayer.append({'report': path.relative_to(ROOT).as_posix(), 'sha256': digest(path),
                            'players': players, 'scenario': scenario, 'complete_endings': players})

path = EVIDENCE / 'bug-audit-multiplayer/cabbie-intros-pal/qualification.json'
cabbies = json.loads(path.read_text())
assert cabbies['status'] == 'passed' and cabbies['candidate_sha256'] == accepted
assert len(cabbies['tests']) == 4 and all(item['pass'] for item in cabbies['tests'])
assert all(item['visible_cabbie_number_verified'] and item['native_pixel_match']['pass']
           and item['effective_charset_base'] == 0x2800
           and item['digit_color_low_nibble'] == 5 for item in cabbies['tests'])
assert all(item['hits'] == 0 for item in cabbies['disk_guards'])
check_captures(cabbies, path.parent)
cabbie_record = {'report': path.relative_to(ROOT).as_posix(), 'sha256': digest(path), 'players': 4}

path = EVIDENCE / 'bug-audit-sid/report.json'
sid = json.loads(path.read_text())
assert sid['status'] == 'incomplete_unproven_no_pcm'
assert sid['accepted_prg_sha256'] == accepted and sid['accepted_prg_unchanged']
assert sid['harness_sha256'] == digest(path.parent / 'audit_sid.py')
assert sid['monitor_client_sha256'] == digest(ROOT / 'tests/vice_binary.py')
assert sorted(model['model'] for model in sid['models']) == [0, 1]
for model in sid['models']:
    assert model['original_voice_bytes_verified']
    for capture in model['captures']:
        resources = capture['resources']
        assert resources['SidEngine'] == 1 and resources['SidModel'] == model['model']
        assert resources['Sound'] == 1 and resources['SoundDeviceName'] == 'dummy'
        wave = capture['waveform']
        wave_path = ROOT.parent / wave['path']
        assert wave_path.resolve().parent == path.resolve().parent
        assert digest(wave_path) == wave['sha256'] and wave_path.stat().st_size == wave['bytes']
        assert not wave['pcm_evidence'] and wave['data_bytes'] == 0
sid_record = {'report': path.relative_to(ROOT).as_posix(), 'sha256': digest(path),
              'status': sid['status'], 'production_patch_applied': False}

screens = []
qualified_folders = [ROOT / row['report'] for row in multiplayer] + [ROOT / cabbie_record['report']]
for report_path in qualified_folders:
    for image in sorted(report_path.parent.glob('*.png')):
        screens.append({'file': image.relative_to(ROOT).as_posix(), 'sha256': digest(image)})
result = {'status': 'passed', 'candidate_sha256': accepted, 'accepted_prg_unchanged': True,
          'multiplayer': multiplayer, 'complete_player_endings': sum(item['complete_endings'] for item in multiplayer),
          'cabbie_intros': cabbie_record, 'sid': sid_record,
          'ram_captures': ram_captures, 'framebuffers': screens,
          'scope': 'Hash audit of labelled PAL multiplayer fixtures and original native display paths; SID audio remains unproven.',
          'limitations': ['No physical C64 or SID hardware proof.', 'Ending selections are seeded; this is not a human-played complete game.']}
(EVIDENCE / 'bug-issue-evidence-audit.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps({key: result[key] for key in ('status', 'candidate_sha256', 'complete_player_endings')}))
print('Bound full RAM captures:', len(ram_captures), 'framebuffers:', len(screens))
