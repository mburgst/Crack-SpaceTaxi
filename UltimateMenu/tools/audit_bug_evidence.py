"""Bind original-only issue observations to the accepted PRG and saved captures."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'tests/evidence'
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
accepted = digest(ROOT / 'build/SpaceTaxi-Ultimate.dali.prg')
assert accepted == '13051251fd6b84ee324f84639e9a1272aff5dac48d2650af42ba68bd2ac5ba61'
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

path=EVIDENCE/'final-audio/qualification.json'
sid=json.loads(path.read_text())
assert sid['status']=='passed' and sid['candidate_sha256']==accepted
assert len(sid['cases'])==4
assert {(c['machine'],c['sid_model']) for c in sid['cases']}=={('pal',0),('pal',1),('ntsc',0),('ntsc',1)}
for case in sid['cases']:
 assert case['status']=='passed' and case['natural_attract_reached'] and len(case['original_fragment_traversals'])==15
 assert case['automatic_speech_sustain']==(0x60 if case['sid_model']==0 else 0xf0)
 assert case['reset_pcm']['peak']<150 and case['clipped_samples']==0
 assert all(g['hits']==0 for g in case['disk_guards'])
 assert digest(path.parent/case['wav'])==case['sha256']
sid_record={'report':path.relative_to(ROOT).as_posix(),'sha256':digest(path),'status':'passed','production_patch_applied':True,'model_cases':4}

screens = []
qualified_folders = [ROOT / row['report'] for row in multiplayer] + [ROOT / cabbie_record['report']]
for report_path in qualified_folders:
    for image in sorted(report_path.parent.glob('*.png')):
        screens.append({'file': image.relative_to(ROOT).as_posix(), 'sha256': digest(image)})
result = {'status': 'passed', 'producer_sha256': digest(Path(__file__)), 'candidate_sha256': accepted, 'accepted_prg_unchanged': True,
          'multiplayer': multiplayer, 'complete_player_endings': sum(item['complete_endings'] for item in multiplayer),
          'cabbie_intros': cabbie_record, 'sid': sid_record,
          'ram_captures': ram_captures, 'framebuffers': screens,
          'scope': 'Hash audit of labelled PAL multiplayer fixtures and original native display paths; current no-drive Dali coldboot and real PCM original-speech/reset checks on PAL/NTSC6581/8580.',
          'limitations': ['No physical C64 or SID hardware proof.', 'Ending selections are seeded; this is not a human-played complete game.']}
(EVIDENCE / 'bug-issue-evidence-audit.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print(json.dumps({key: result[key] for key in ('status', 'candidate_sha256', 'complete_player_endings')}))
print('Bound full RAM captures:', len(ram_captures), 'framebuffers:', len(screens))
