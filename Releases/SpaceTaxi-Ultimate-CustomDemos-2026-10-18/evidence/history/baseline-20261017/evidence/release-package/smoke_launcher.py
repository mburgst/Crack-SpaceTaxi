"""Hidden native smoke of release D64 CLI autostart, without monitor autostart.

The startup, SID and drive arguments match the release launcher. The hidden
harness adds monitor instrumentation and a dummy host audio backend; the user's
Run.cmd retains audible platform-default audio.
Only read-only monitor observations and normal joystick input are used. No RAM,
code, CPU registers, GETIN buffer or gameplay snapshots are written/restored.
"""
from pathlib import Path
import argparse, hashlib, json, shutil, struct, sys, time, traceback

ROOT = Path(r'C:/C64/Source/Space_Taxi')
sys.path.insert(0, str(ROOT / 'Analysis/startup-menu-20261017'))
from qualify_startup_native import (EXE, GAME, FLAGS, InputOnlyVice, symbols,
                                    resource_integer, resource, disk_files)

PIN = 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
DISK_PIN = '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


class LauncherVice(InputOnlyVice):
    def request(self, cmd, body=b'', timeout=60):
        if cmd == 0xdd:
            raise AssertionError('Use real CLI autostart, never monitor autostart')
        return super().request(cmd, body, timeout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--disk', type=Path, required=True)
    parser.add_argument('--folder', type=Path, required=True)
    parser.add_argument('--launcher', type=Path)
    args = parser.parse_args()
    args.disk = args.disk.resolve(strict=True)
    assert sha(args.disk) == DISK_PIN
    args.folder.mkdir(parents=True, exist_ok=False)
    working = args.folder / 'SpaceTaxi-Ultimate.d64'
    shutil.copyfile(args.disk, working)
    files = disk_files(working)
    packed = files[b'SPACE TAXI']
    assert hashlib.sha256(packed).hexdigest() == PIN
    before_score = files[b'TAXI-HISCORES'][2:]
    assert len(before_score) == 250
    labels = symbols(GAME / 'build/SpaceTaxi.labels')
    labels.update(symbols(GAME / 'build/menu.labels'))
    raw = (GAME / 'generated/packed/trainer-menu.raw').read_bytes()
    image = raw[labels['MenuImage'] - 0xd00:labels['MenuImage'] - 0xd00 + 1000]
    assert len(image) == 1000
    # HiddenViceBinary supplies -default -pal -sidenginemodel 256 -sound already.
    cli = ['-drive8type', '1541', '-drive8truedrive', '+trapdevice8',
           '+autostart-handle-tde', '-autostart-delay', '0',
           '+autostart-delay-random', '-autostart-warp', '-attach8rw',
           '-keyset', '-joydev2', '1', '-autostart', str(working.resolve())]
    v = LauncherVice(EXE, args.folder / 'vice.log', warp=False,
                     extra_cli=cli, startup_timeout=90)
    started = time.monotonic()
    report = {'status': 'running', 'scope': __doc__, 'producer_sha256': sha(__file__),
              'source_disk': str(args.disk), 'source_disk_sha256': DISK_PIN,
              'candidate_sha256': PIN, 'inputs': [], 'states': [],
              'no_monitor_autostart': True, 'no_GAME_RAM_code_register_GETIN_writes': True,
              'no_snapshot_restores': True, 'ordinary_joystick_only': True,
              'full_playthrough_claim': False, 'source_bindings': {
                  str(GAME / 'build/SpaceTaxi.labels'): sha(GAME / 'build/SpaceTaxi.labels'),
                  str(GAME / 'build/menu.labels'): sha(GAME / 'build/menu.labels')},
              'harness_audio_delta': 'dummy host audio only; release Run.cmd remains audible'}
    if args.launcher:
        report['launcher'] = str(args.launcher.resolve(strict=True))
        report['launcher_sha256'] = sha(args.launcher)

    def save():
        report['elapsed_seconds'] = round(time.monotonic() - started, 2)
        (args.folder / 'qualification.json').write_text(json.dumps(report, indent=2) + '\n')

    def byte(address):
        return v.memory(address, address, 'ram')[0]

    def to(address, timeout=90):
        v.run_instructions(1)
        return v.resume_until(address, timeout=timeout)

    def pins(buttons, tag):
        v.joystick(1, 255 ^ buttons)
        report['inputs'].append({'buttons': buttons, 'tag': tag, 'PC': v.registers()['PC']})

    def state(tag):
        row = {'tag': tag, 'PC': v.registers()['PC'],
               'startup_state': byte(labels['TrainerStartupMenuState']),
               'permissions': list(v.memory(labels['TrainerPermissions'], labels['TrainerPermissions'] + 21, 'ram')),
               'flags': [byte(labels[name]) for name in FLAGS],
               'tainted': byte(labels['ScoreTainted']),
               'ScoreReadValid': byte(labels['ScoreReadValid']),
               'ScoreDevice': byte(labels['ScoreDevice']),
               'module': chr(byte(0x716b)), 'demo': byte(0x721c),
               'menu_shows': v.checkpoint_info(shows)['hits'],
               'title_entries': v.checkpoint_info(titles)['hits'],
               'cabbie_entries': v.checkpoint_info(cabbies)['hits']}
        report['states'].append(row)
        save()
        return row

    try:
        with v:
            shows = v.checkpoint(labels['TrainerShowMenu'], stop=False)
            titles = v.checkpoint(0x477a, stop=False)
            cabbies = v.checkpoint(0x5295, stop=False)
            report['initial_resources'] = {name: resource(v, name) for name in
                ('Drive8TrueEmulation', 'TrapDevice8', 'Drive8Type',
                 'AutostartHandleTrueDriveEmulation', 'AutostartDelay', 'AutostartDelayRandom')}
            assert report['initial_resources'] == {
                'Drive8TrueEmulation': 1, 'TrapDevice8': 0, 'Drive8Type': 1541,
                'AutostartHandleTrueDriveEmulation': 0, 'AutostartDelay': 0, 'AutostartDelayRandom': 0}
            # SYS2061 is the first Dali SFX instruction, before it modifies the payload.
            v.resume_until(2061, timeout=300)
            origin = int.from_bytes(packed[:2], 'little')
            assert v.memory(origin, origin + len(packed) - 3, 'ram') == packed[2:]
            report['CLI_autostart_all_40008_loaded_payload_bytes_exact'] = True
            report['CLI_autostart_loaded_bytes'] = len(packed) - 2
            save()
            to(labels['MenuPoll'], timeout=240)
            resource_integer(v, 'JoyPort2Device', 37)
            pins(0, 'Cold menu neutral')
            cold = state('automatic-cold-menu-before-title')
            assert cold['startup_state'] == 1 and cold['menu_shows'] == 1
            assert cold['title_entries'] == cold['cabbie_entries'] == 0
            assert cold['permissions'] == [0] * 22 and cold['flags'] == [0] * 14 and cold['tainted'] == 0
            assert cold['ScoreReadValid'] == 1 and cold['ScoreDevice'] == 8
            assert v.memory(0x4a89, 0x4b82, 'ram') == before_score
            v.run_instructions(50000)
            v.resume_until(labels['MenuPoll'])
            expected = bytearray(image)
            for row in range(22):
                at = 114 + 40 * (row + (row >= 16))
                expected[at:at + 3] = bytes([1, 21, 20] if row == 21 else [14, 15, 32])
            colors = bytearray([12] * 1000)
            colors[40:80] = bytes([7]) * 40
            colors[720:760] = bytes([7]) * 40
            colors[80:120] = bytes([5]) * 40
            before = v.memory(0x400, 0x7e7, 'ram')
            assert before == expected
            assert bytes(x & 15 for x in v.memory(0xd800, 0xdbe7, 'cpu')) == colors
            v.run_instructions(50000)
            v.resume_until(labels['MenuPoll'])
            assert v.memory(0x400, 0x7e7, 'ram') == before
            report['all_1000_menu_screen_and_color_cells_match_stable'] = True
            v.screenshot(args.folder / 'automatic-trainer-menu.png')
            save_cp = v.checkpoint(0xffd8, stop=False)
            expression = b'(@cpu:$0001 & $02) != $00'
            v.request(0x22, struct.pack('<IB', save_cp, len(expression)) + expression)
            pins(16, 'Cold menu FIRE')
            to(labels['MenuStart'])
            v.run_instructions(50000)
            assert v.checkpoint_info(titles)['hits'] == 0
            pins(0, 'Cold menu FIRE release')
            v.resume_until(0x47e4)
            assert v.memory(0x400, 0x7e7, 'ram') == (ROOT / 'D64/taxi-title.prg').read_bytes()[2:1002]
            v.screenshot(args.folder / 'original-title.png')
            pins(16, 'First title FIRE')
            to(0x445d)
            pins(0, 'First title FIRE release')
            v.resume_until(0x52f7)
            row = state('first-title-FIRE-original-cabbies')
            assert row['startup_state'] == 2 and row['menu_shows'] == 1
            assert row['flags'] == [0] * 14 and row['tainted'] == 0
            v.screenshot(args.folder / 'original-cabbies.png')
            pins(16, 'One cabbie FIRE')
            to(0x445d)
            pins(0, 'One cabbie FIRE release')
            v.resume_until(0x54f8)
            assert byte(0x7221) == 0
            pins(16, 'Morning shift FIRE')
            to(0x5f18)
            pins(0, 'Morning shift FIRE release')
            v.resume_until(0x5f40)
            row = state('clean-one-cabbie-Morning-Q')
            assert row['module'] == 'Q' and row['demo'] == 0
            assert row['permissions'] == [0] * 22 and row['flags'] == [0] * 14 and row['tainted'] == 0
            v.screenshot(args.folder / 'morning-short-and-sweet.png')
            report['mapped_SAVE_calls'] = v.checkpoint_info(save_cp)['hits']
            assert report['mapped_SAVE_calls'] == 0
            report['final_drive_resources'] = {name: resource(v, name) for name in
                ('Drive8TrueEmulation', 'TrapDevice8', 'Drive8Type')}
            assert report['final_drive_resources'] == {'Drive8TrueEmulation': 1, 'TrapDevice8': 0, 'Drive8Type': 1541}
            v.assert_hidden()
            report['status'] = 'passed'
    except BaseException as error:
        report.update(status='failed', error=repr(error), traceback=traceback.format_exc())
        print(report['traceback'], flush=True)
        if v.process and v.process.poll() is None:
            try:
                v.screenshot(args.folder / 'failure.png')
                report['failure_registers'] = v.registers()
            except Exception:
                pass
    finally:
        v.close()
        report['close'] = v.close_report
        report['source_and_private_D64_unchanged'] = sha(args.disk) == sha(working) == DISK_PIN
        report['all_disk_file_payloads_unchanged'] = disk_files(working) == files
        report['capture_hashes'] = {q.name: sha(q) for q in args.folder.glob('*.png')}
        report['command_line'] = getattr(v, 'command_line', None)
        if not report['source_and_private_D64_unchanged'] or not report['all_disk_file_payloads_unchanged']:
            report['status'] = 'failed'
            report['error'] = 'Unexpected disk mutation during startup smoke'
        save()
    print(json.dumps({'status': report['status'], 'elapsed_seconds': report['elapsed_seconds'],
                      'close': report['close'], 'error': report.get('error')}, indent=2), flush=True)
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    sys.exit(main())
