"""Independent, offline qualification of a COMPLETED updated startup-menu D64 native run.

No emulator is launched and no release/test disk is modified. The audit streams
both trajectories instead of loading them into memory. A running or failed
producer cannot receive a passing audit. Source hashes below are frozen before this updated native run completes.
The auditor rechecks original-only retained code/assets and all 665 original/WIP files.
"""
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import re
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'final-d64-playthrough-20261016'))
from audit_disk_persistence import inspect_disk, verify_saved_scores

ROOT = Path(r'C:/C64/Source/Space_Taxi')
HERE = Path(__file__).resolve().parent
SEQUENCE = 'QOIAXEWMCFLGVNBPKDJSRUHTY'
LOOPS = 88099
PRG_SHA = 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
D64_SHA = '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
REFERENCE = ROOT / 'Analysis/full-playthrough-20261012/menu-attempt-11/trajectory.jsonl'
PINNED_SOURCES = {
    'Analysis/updated-d64-playthrough-20261017/play_updated_disk.py': 'fd5c4ac4420d531e08ceca7f000824b900ef7343fe3f52922ccc58d9b3a6663b',
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.dali.prg': PRG_SHA,
    'UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64': D64_SHA,
    'UltimateStartupMenu/build/SpaceTaxi.labels': '0c50d1ac0af7e7a5506b0c5bd1e7ac2d5ce9632856a494e06ae84b36cb50c434',
    'UltimateStartupMenu/build/menu.labels': 'a62fa8a7966d12c45b4b2f65037049c1f6c75b2663547cbb59ca05ae6a9b9507',
    'Analysis/full-playthrough-20261012/menu-attempt-11/trajectory.jsonl': '1fa0230033cd5d10d46cfa569116b9ba76c46400187c8425bd688f78d0ccc2d7',
    'Analysis/full-playthrough-20261012/pilot_live_menu_v10.py': '4f00f3b8dfc2b0dafd08da044ec7cca23672554c97013ede7adeb99027cf4df8',
}
PINNED_HELPERS = {
    'Analysis/full-playthrough-20261012/lifecycle/hidden_vice.py': '82fa086d0195514278b6910dc279934921af45bc4f6e3a234f9abd117d084283',
    'Analysis/full-playthrough-20261012/lifecycle/host_gap_vice_v1.py': '2867720d8b3ccf2977c70e80e8af76356fc72b4a13274dadb46068aa31cbcecb',
    'Analysis/full-playthrough-20261012/lifecycle/cold_start_vice_v1.py': '47986baba79d3672878cd5e9e1c8c984b7165285e918d594761bb8c903503c43',
    'Analysis/full-playthrough-20261012/pilot_physics/pilot_state.py': '386f80d7196ac95d9a7fc5aeb60c9e98167fa6d384b1ddb5dd8dbbc96f817b26',
    'UltimateFixes/tests/qualify_keyboard.py': 'b5891a7ccb3f3f89bfa9278aafb268acbba7fcf1b7d2c2822038ec6cae957617',
    'UltimateFixes/tests/vice_binary.py': '4aae0539881e398408a70606eb5d692c01a061a716f2f3e6523eb1031750ab0d',
    'Analysis/final-d64-playthrough-20261016/audit_disk_persistence.py': 'f2f4bcaa9117370ed3dd533cf1ce9bb2f84d2bdcb6c1bb36012b22526e8c5aba',
}
PINNED_PROVENANCE = {'UltimateStartupMenu/build/SpaceTaxi-Ultimate.prg': '5da18d16d5f6e859ed07a770fe3f0a2d7a4786dcb203162068ef97a3add4635e', 'UltimateStartupMenu/SpaceTaxi-Standalone.asm': '8bac6cded5c5924901adbfa155427f63b199f4432ad12592b0d2198f56612222', 'UltimateStartupMenu/build/provenance.json': '35a8ef075ccea8d561a8c3f610b9c7ac9069fc4d8ae167b8cb88f190a5e353ad', 'UltimateStartupMenu/tools/original_fixes.json': '84833ef51901d280843a97ad3b7b8412c88854c229f8be5026fb1e0fa27cc3b2', 'UltimateStartupMenu/tools/trainer_patches.json': 'ac4599d7de1e31d410577732210329c03f95bb60260021a24ec1148dbf5c1122', 'UltimateStartupMenu/tools/score_patches.json': '4c0e4770e6842c27d15bf5e471921def05ecac72e77be2cbe7b5d884af577846', 'UltimateStartupMenu/build/byte-verification.json': 'b89e9e4694e3e13918297181c30cd932d1caf7506ff8d890c2ab4cd1a47b1976', 'UltimateStartupMenu/build/clean-rebuild.json': '6f52f2aa5d7971f43f5d3026be3535ec246362b62568600828e3de4c05efb74a', 'Analysis/inventory.json': 'e28dced42b1603d779c29863b228949175830c85c96f04ea2989b689a1ea9c90', 'D64/taxi-cmd.prg': '8c3e6d225e25a28114fadf06cd67f9f56ad0851a3288b06c24126df345a86398'}
STATE_FIELDS = (
    'module', 'level', 'cabbie', 'cabbies', 'demo', 'shift', 'x', 'y', 'vx', 'vy',
    'ax', 'ay', 'gravity', 'wind', 'gear_down', 'gear_fire_latch', 'landed',
    'takeoff_latch', 'crash', 'passenger', 'passenger_description', 'requested_pad',
    'pickup_pad', 'contact_grace', 'landing_bounce', 'used_pad_count',
    'passenger_pad_count', 'fuel_pad', 'fuel_tick', 'fuel_tick_period',
    'fuel_gauge_index', 'fuel_glyphs', 'lives', 'pads', 'cash_screen',
    'fare_screen', 'refill_pacing',
)
DRIVE = {'Drive8TrueEmulation': 1, 'TrapDevice8': 0, 'Drive8Type': 1541}
VICE = Path(r'C:/C64/Tools/GTK3VICE-3.10-win64/bin/x64sc.exe')
VICE_SHA = 'b48f9117916e960ca6a59ca32bc63765f9b30f2b6bb3ef056514c8bcce0a7030'


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def absolute(path):
    path = Path(path)
    return path.resolve() if path.is_absolute() else (ROOT / path).resolve()


def audit_original_provenance():
    """Repeat original byte checks without invoking a generator or writing output."""
    game, original = ROOT / 'UltimateStartupMenu', ROOT / 'D64'
    inventory = json.loads((ROOT / 'Analysis/inventory.json').read_text())['inventory']
    assert len(inventory) == 665
    for row in inventory:
        assert sha(ROOT / row['file']) == row['sha256'], ('Original/WIP changed', row['file'])
    raw = (game / 'build/SpaceTaxi-Ultimate.prg').read_bytes()
    origin = int.from_bytes(raw[:2], 'little')
    assert origin == 0x0801 and origin + len(raw) - 2 == 0xfffa
    ram = bytearray(65536)
    ram[origin:origin + len(raw) - 2] = raw[2:]
    labels = {match[2]: int(match[1], 16)
              for line in (game / 'build/SpaceTaxi.labels').read_text().splitlines()
              if (match := re.fullmatch(r'al ([0-9a-f]+) \.(\w+)', line.strip()))}
    provenance = json.loads((game / 'build/provenance.json').read_text())
    allowed = set()
    for span in provenance['ranges']:
        allowed.update(range(span['start'], span['end']))
    allowed.update(range(0x5eb3, 0x5ebc))
    core = (original / 'taxi-cmd.prg').read_bytes()[2:]
    fixes = json.loads((game / 'tools/original_fixes.json').read_text())['fixes']
    for fix in fixes:
        for patch in fix['patches']:
            address = patch['address']
            before, after = bytes.fromhex(patch['expected_hex']), bytes.fromhex(patch['replacement_hex'])
            assert len(before) == len(after)
            assert core[address - 0x4000:address - 0x4000 + len(before)] == before
            assert ram[address:address + len(after)] == after
            allowed.update(range(address, address + len(after)))
    for registry in ('trainer_patches.json', 'score_patches.json'):
        for patch in json.loads((game / 'tools' / registry).read_text())['patches']:
            address, size = patch['address'], patch.get('size', 3)
            assert core[address - 0x4000:address - 0x4000 + size].hex().upper() == patch['expected_hex']
            target = labels[patch['target']]
            emitted = bytes([patch['opcode'], target & 255, target >> 8]) + bytes.fromhex(patch.get('trailing_hex', ''))
            assert len(emitted) == size and ram[address:address + size] == emitted
            allowed.update(range(address, address + size))
    retained = 0
    for index, value in enumerate(core):
        address = 0x4000 + index
        if address not in allowed:
            assert ram[address] == value, ('Original engine differs', hex(address))
            retained += 1
    fixed = {}
    for name in ('taxi-end', 'taxi-char', 'taxi-spri', 'taxi-inst', 'taxi-title', 'taxi-voice', 'taxi-voc'):
        data = (original / (name + '.prg')).read_bytes()
        address = int.from_bytes(data[:2], 'little')
        assert ram[address:address + len(data) - 2] == data[2:], name
        fixed[name] = sha(original / (name + '.prg'))
    for start, end in ((0xc160, 0xc75b), (0xcb00, 0xcfa5)):
        music = (original / 'taxi-music.prg').read_bytes()[2:]
        assert ram[start:end] == music[start - 0xc000:end - 0xc000]
    assert len(provenance['sources']) == 39
    for source in provenance['sources']:
        assert sha(original / source['name']) == source['original_sha256']
        stream = game / 'generated/packed' / source['name'].replace('.prg', '.dali')
        assert sha(stream) == source['packed_sha256']
    levels = {}
    for module in 'abcdefghijklmnopqrstuvwxy':
        name = 'taxi-mod-' + module
        data = bytearray((original / (name + '.prg')).read_bytes()[2:])
        for index in range(1000, 2000):
            data[index] &= 15
        cleaned = (game / 'generated' / ('cleaned_taxi_mod_' + module + '.bin')).read_bytes()
        rebuilt = (game / 'generated/levels' / (name + '.raw')).read_bytes()
        assert bytes(data[:len(cleaned)]) == cleaned
        assert len(rebuilt) == 3000 and rebuilt[:len(cleaned)] == cleaned
        assert not any(rebuilt[len(cleaned):])
        levels[module] = sha(game / 'generated/levels' / (name + '.raw'))
    return {'original_and_WIP_files_unchanged': len(inventory),
            'retained_original_main_bytes_compared': retained,
            'all_declared_hooks_match_original_before_and_emitted_after_bytes': True,
            'fixed_original_assets_identical': fixed,
            'compressed_original_asset_streams_verified': 39,
            'original_level_reconstructions_verified': levels,
            'level_cleanup_scope': 'Color high nibbles masked; omitted unused tails reconstruct as zero.',
            'raw_prg_sha256': sha(game / 'build/SpaceTaxi-Ultimate.prg')}


def audit_trajectory(path, report):
    old_hash, current_hash = hashlib.sha256(), hashlib.sha256()
    transitions = []
    rows = 0
    with REFERENCE.open('rb') as frozen, path.open('rb') as native:
        for index, pair in enumerate(itertools.zip_longest(frozen, native)):
            expected_line, actual_line = pair
            assert expected_line is not None and actual_line is not None, ('Trajectory length mismatch', index)
            old_hash.update(expected_line)
            current_hash.update(actual_line)
            old, new = json.loads(expected_line), json.loads(actual_line)
            assert old['loop'] == new['loop'] == index, ('Loop sequence differs', index)
            assert old['buttons'] == new['buttons'] and 0 <= new['buttons'] <= 31, ('Joystick differs', index)
            expected, actual = old['state'], new['state']
            assert set(expected) == set(actual) == set(STATE_FIELDS), ('State field schema differs', index)
            differences = {field: {'expected': expected[field], 'actual': actual[field]}
                           for field in STATE_FIELDS if expected[field] != actual[field]}
            assert not differences, ('Native state differs', index, differences)
            assert actual['demo'] == 0 and actual['shift'] == 4 and actual['cabbie'] == actual['cabbies'] == 1
            key = (actual['module'], actual['level'])
            if not transitions or key != (transitions[-1]['module'], transitions[-1]['counter']):
                transitions.append({'module': key[0], 'counter': key[1],
                                    'first_loop': index, 'initial_state': actual})
            if index == 0:
                assert report['natural_start'] == actual
            rows += 1
    assert rows == LOOPS == report['loops'], ('Observation count differs', rows, report['loops'])
    assert old_hash.hexdigest() == PINNED_SOURCES['Analysis/full-playthrough-20261012/menu-attempt-11/trajectory.jsonl']
    assert transitions == report['levels'], 'Reported level transitions differ from native trajectory'
    assert ''.join(x['module'] for x in transitions) == SEQUENCE
    assert [x['counter'] for x in transitions] == list(range(1, 26))
    assert report['observed_sequence'] == SEQUENCE
    assert len(report['comparison_fields']) == 31 and set(report['comparison_fields']) <= set(STATE_FIELDS)
    assert report['compared_values'] == rows * len(report['comparison_fields'])
    return {'rows': rows, 'state_fields_per_row': len(STATE_FIELDS),
            'all_state_field_comparisons': rows * len(STATE_FIELDS),
            'loop_and_joystick_comparisons': rows * 2,
            'total_scalar_or_structured_field_comparisons': rows * (len(STATE_FIELDS) + 2),
            'reference_sha256': old_hash.hexdigest(), 'native_sha256': current_hash.hexdigest(),
            'all_state_fields_and_inputs_identical': True,
            'state_fields': STATE_FIELDS,
            'level_first_loops': [{'module': x['module'], 'level': x['counter'], 'loop': x['first_loop']}
                                  for x in transitions]}


def audit_exits(report):
    events = report['events']
    assert len(events) == 25, ('Not all geometric exits were observed', len(events))
    last_loop = -1
    result = []
    for index, event in enumerate(events):
        loop, state = event['loop'], event['normal_exit']
        assert last_loop < loop < LOOPS
        assert (state['module'], state['level']) == (SEQUENCE[index], index + 1)
        assert state['demo'] == 0 and state['shift'] == 4
        assert state['cabbie'] == state['cabbies'] == 1
        assert 0 < state['y'] < 27 and state['vy'] < 0
        assert state['requested_pad'] == 11 and state['passenger'] == 5
        assert state['used_pad_count'] == state['passenger_pad_count'] > 0
        assert state['crash'] == 0
        assert loop >= report['levels'][index]['first_loop']
        if index < 24:
            assert loop < report['levels'][index + 1]['first_loop']
        result.append({'level': index + 1, 'module': SEQUENCE[index], 'loop': loop,
                       'y': state['y'], 'vy': state['vy'], 'all_passenger_pads_used': True})
        last_loop = loop
    assert events[-1]['loop'] == LOOPS - 1
    assert report['ending_state'] == events[-1]['normal_exit']
    for field in ('new_full_playthrough', 'secret_level_naturally_completed',
                  'ending_reached', 'highscore_prompt_reached', 'returned_to_title'):
        assert report.get(field) is True, ('Required endpoint missing', field)
    samples = report['title_samples']
    assert len(samples) == 2 and [x['index'] for x in samples] == [0, 32]
    assert all(x['title_cells_equal_original'] is True for x in samples)
    assert samples[0]['animation_state'] != samples[1]['animation_state']
    return {'natural_level_exits': result, 'secret_Y_completed_before_ending': True,
            'original_ending_highscore_and_animated_title_reached': True}


def audit_name_and_score(report):
    keys = report['physical_keys']
    expected = [(name, [name]) for name in ('C', 'O', 'D', 'E', 'X', 'RETURN')]
    expected = [part for name, pressed in expected
                for part in [(f'name {name} down', pressed), (f'name {name} up', [])]]
    assert len(keys) == 12
    for actual, (label, pressed) in zip(keys, expected):
        assert actual['label'] == label and actual['pressed'] == pressed
        for field in ('other_snapshot_bytes_unchanged', 'c64_ram_unchanged', 'pc_unchanged'):
            assert actual.get(field) is True, (label, field)
        assert len(actual['changed_byte_offsets']) == 2, (label, actual['changed_byte_offsets'])
        assert actual['module']['major'] == actual['module']['minor'] == 1
    before = bytes.fromhex(report['score_entry_table_before_name'])
    earned = bytes.fromhex(report['earned_table'])
    assert len(before) == len(earned) == 250
    assert re.fullmatch(rb'[ 0-9]{4}\.[0-9]{2}', earned[:7]), earned[:7]
    assert earned[:7] == b'1032.82', ('Earned total differs from matched full trajectory', earned[:7])
    assert earned[8:13] == b'CODEX'
    assert earned[:8] == before[:8] and earned[24:] == before[24:]
    assert {index for index, pair in enumerate(zip(before, earned)) if pair[0] != pair[1]} <= set(range(8, 24))
    assert earned[23] == 4, ('Original score shift field is not standard shift', earned[23])
    unlock = report['natural_secret_unlock']
    assert unlock['original_516F_hits'] == unlock['ScoreSave_hits'] == 1
    assert unlock['mapped_disk_calls'] == {'LOAD': 0, 'SAVE': 1}
    seed = bytes.fromhex(report['cold_boot']['table'])
    unlocked = bytes.fromhex(unlock['table'])
    assert len(seed) == len(unlocked) == 250
    assert unlocked[:244] == seed[:244] and unlocked[245:] == seed[245:]
    assert unlocked[244] == earned[244] == 0x69
    assert report['gameplay_disk_calls'] == {'LOAD': 0, 'SAVE': 1}
    assert report['mapped_disk_calls'] == {'LOAD': 0, 'SAVE': 2}
    assert report['score_policy_calls'] == {'ScoreEntryGate': 1, 'ScoreSave': 2, 'ScoreMarkUsed': 0}
    for key in ('score_file_matches_earned_table', 'other_disk_files_unchanged',
                'fresh_process_disk_reload_equal_earned_table'):
        assert report.get(key) is True, key
    assert report['drive_before_boot'] == report['drive_after_play'] == DRIVE
    for key in ('cold_boot', 'reload'):
        assert report[key]['ScoreReadValid'] == 1 and report[key]['ScoreDevice'] == 8
        assert report[key]['drive'] == DRIVE
    assert report['reload']['table'] == report['earned_table']
    assert report['ordinary_BASIC_disk_LOAD_all_payload_bytes_match'] is True
    assert report['loaded_packed_payload_bytes'] == 40008
    assert report['automatic_menu_before_original_title'] is True
    assert report['first_title_FIRE_direct_cabbies_no_duplicate_menu'] is True
    assert report['startup_commands'] == ['LOAD"SPACE TAXI",8,1\\r', 'RUN\\r']
    return {'physical_matrix_roundtrips': 12, 'physical_name': 'CODEX',
            'original_score_ASCII': earned[:7].decode('ascii'),
            'original_standard_shift_field': earned[23],
            'mapped_gameplay_LOAD_SAVE_calls': report['gameplay_disk_calls'],
            'mapped_end_to_title_LOAD_SAVE_calls': report['mapped_disk_calls'],
            'original_secret_unlock_516F_hits': 1,
            'original_metadata_unlock_SAVE_calls_before_Y': 1,
            'original_earned_highscore_SAVE_calls_after_ending': 1,
            'secret_unlock_only_changed_metadata_offset244_to69': True,
            'score_policy_calls': report['score_policy_calls'],
            'fresh_process_true1541_reload_matches_all_250_earned_bytes': True,
            'startup_input_scope': 'Official VICE keyboard buffer for BASIC LOAD/RUN only; original name entry uses physical CIA matrix.'}


def audit_lifecycle(path, expected, working):
    events = [json.loads(line) for line in path.read_text().splitlines()]
    launches = [x for x in events if x['event'] == 'launched']
    closes = [x for x in events if x['event'] == 'closed']
    assert len(launches) == len(closes) == 1
    launch, close = launches[0], closes[0]
    pid = launch['owned_pid']
    assert isinstance(pid, int) and pid > 0 and close['owned_pid'] == expected['owned_pid'] == pid
    for field in ('quit_attempted', 'quit_acknowledged', 'process_closed'):
        assert close[field] is expected[field] is True
    assert close['kill_used'] is expected['kill_used'] is False
    assert close['returncode'] == expected['returncode'] == 0
    assert launch['job_assigned'] is True and launch['exe_sha256'] == VICE_SHA
    assert sha(VICE) == VICE_SHA
    command = launch['command_line']
    assert Path(command[0]).resolve() == VICE.resolve()
    assert '-nativemonitor' in command and '+keepmonopen' in command and '-pal' in command
    assert [command[n + 1] for n, word in enumerate(command[:-1]) if word == '-drive8type'][-1] == '1541'
    assert Path(command[command.index('-8') + 1]).resolve() == working.resolve()
    assert command[command.index('-sidenginemodel') + 1] == '256'
    assert command[command.index('-sounddev') + 1] == 'dummy'
    checks = [x for x in events if x['event'] == 'hidden_window_check']
    assert checks
    windows = [x for x in events if x['event'] == 'owned_window']
    windows += [window for check in checks for window in check['windows']]
    assert windows and any('VICE' in x['title'] for x in windows)
    for window in windows:
        assert window['owner_pid'] == pid
        assert window['visible_before'] is window['visible_after'] is False
    assert all(x.get('owned_pid') in (None, pid) for x in events)
    assert not any(x['event'] in ('window_guard_error', 'startup_exception') for x in events)
    assert len([x for x in events if x['event'] == 'system_awake_acquired']) == 1
    assert len([x for x in events if x['event'] == 'system_awake_restored']) == 1
    assert close['monotonic'] > launch['monotonic']
    return {'path': str(path.resolve()), 'sha256': sha(path), 'owned_pid': pid,
            'normal_quit_acknowledged': True, 'returncode': 0, 'kill_used': False,
            'all_observed_owned_windows_hidden': True,
            'window_observations': len(windows), 'explicit_hidden_checks': len(checks)}


def audit(folder):
    receipt = folder / 'qualification.json'
    source_bytes = receipt.read_bytes()
    report = json.loads(source_bytes)
    assert report['status'] == 'passed', ('Native producer is not complete/passed', report['status'])
    assert report['sources_unchanged'] is True
    assert report['candidate_sha256'] == PRG_SHA and report['final_d64_sha256'] == D64_SHA
    recorded = {absolute(name): value for name, value in report['source_bindings'].items()}
    expected = {(ROOT / name).resolve(): value for name, value in PINNED_SOURCES.items()}
    assert recorded == expected, 'Source-binding set/digests differ from frozen updated producer'
    sources = {}
    for relative, pin in {**PINNED_SOURCES, **PINNED_HELPERS, **PINNED_PROVENANCE}.items():
        actual = sha(ROOT / relative)
        assert actual == pin, ('Bound source changed', relative, pin, actual)
        sources[relative] = pin
    result = {
        'status': 'auditing', 'scope': __doc__, 'audit_producer_sha256': sha(__file__),
        'native_receipt': str(receipt.resolve()),
        'native_receipt_sha256': hashlib.sha256(source_bytes).hexdigest(),
        'native_producer_sha256': PINNED_SOURCES['Analysis/updated-d64-playthrough-20261017/play_updated_disk.py'],
        'all_frozen_sources_and_helpers_unchanged': True, 'frozen_sources': sources,
    }
    result['original_provenance'] = audit_original_provenance()
    result['trajectory'] = audit_trajectory(folder / 'trajectory.jsonl', report)
    result['levels_and_endpoints'] = audit_exits(report)
    result['earned_highscore'] = audit_name_and_score(report)
    original = ROOT / 'UltimateStartupMenu/build/SpaceTaxi-Ultimate.d64'
    working = absolute(report['working_disk'])
    assert working.resolve() == (folder / 'SpaceTaxi-Ultimate-played.d64').resolve()
    assert sha(working) == report['played_disk_sha256'] and sha(original) == D64_SHA
    seed = inspect_disk(original)['files'][b'TAXI-HISCORES']
    assert report['cold_boot']['table'] == seed[2:].hex()
    result['disk_persistence'] = verify_saved_scores(original, working, report['earned_table'])
    sessions = report['sessions']
    assert len(sessions) == 2 and sessions[0]['owned_pid'] != sessions[1]['owned_pid']
    result['lifecycles'] = [audit_lifecycle(folder / name, session, working)
                            for name, session in zip(('vice.lifecycle.jsonl', 'reload-vice.lifecycle.jsonl'), sessions)]
    screenshots = ['title.png', 'trainer-menu.png', 'standard-shift.png', 'natural-ending.png',
                   'earned-highscore-entry.png', 'earned-highscore-name.png', 'final-title.png',
                   'cold-reload-title.png', 'cold-reload-menu.png']
    screenshots += [f'level-{index:02}-{module}.png' for index, module in enumerate(SEQUENCE, 1)]
    images = {}
    for name in screenshots:
        image = folder / name
        assert image.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n'
        images[name] = sha(image)
    result['native_screenshot_sha256'] = images
    assert receipt.read_bytes() == source_bytes, 'Native receipt changed during offline audit'
    assert sha(original) == D64_SHA and sha(working) == report['played_disk_sha256']
    result['status'] = 'passed_independent_full25_secret_ending_native_score_save_and_fresh_D64_reload'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, required=True)
    parser.add_argument('--receipt', type=Path)
    args = parser.parse_args()
    folder = absolute(args.folder)
    destination = absolute(args.receipt) if args.receipt else folder / 'independent-audit.json'
    try:
        result = audit(folder)
    except BaseException as error:
        result = {'status': 'failed_or_native_run_incomplete', 'scope': __doc__,
                  'audit_producer_sha256': sha(__file__), 'error': str(error),
                  'traceback': traceback.format_exc()}
    destination.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'status': result['status'], 'receipt': str(destination),
                      'error': result.get('error')}), flush=True)
    return 0 if result['status'].startswith('passed_') else 1


if __name__ == '__main__':
    sys.exit(main())
