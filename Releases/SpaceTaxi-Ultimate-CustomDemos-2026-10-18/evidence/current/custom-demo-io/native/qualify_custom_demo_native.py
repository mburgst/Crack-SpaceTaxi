"""Native VICE optional custom-demo persistence, original game recording paths.

Private media and fresh processes only. D64 sessions use ordinary BASIC
LOAD/RUN with real 1541 emulation and no traps. The sole snapshot alteration
is the CIA keyboard matrix; RAM and CPU are verified unchanged. The no-device
case uses RAM autostart and records the resulting device state explicitly.
There are no game code, data, register or GETIN writes. These are focused
native components and attract/recording runs, not a full game playthrough.
"""
from pathlib import Path
import argparse, hashlib, json, re, shutil, stat, struct, subprocess, sys, time, traceback

ROOT = Path(r'C:/C64/Source/Space_Taxi')
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT/'Analysis/startup-menu-20261017'),
               str(ROOT/'Analysis/score-disk-20261016/native-policy')]
from qualify_startup_native import BootVice, resource_integer, set_matrix, KEYS
from qualify_scores_native import disk_files
from hidden_vice import HiddenViceBinary
KEYS.update({'STAR': (6, 1), '1': (7, 0), 'RETURN': (0, 1),
             'STOP': (7, 7), 'H': (3, 5), 'M': (4, 4),
             'S': (1, 5), 'T': (2, 6)})

VICE = Path(r'C:/C64/Tools/GTK3VICE-3.10-win64/bin/x64sc.exe')
C1541 = VICE.with_name('c1541.exe')
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


class DemoVice(BootVice):
    component_fixture = False

    def request(self, cmd, body=b'', timeout=60):
        if self.component_fixture and cmd in (0x02, 0x32):
            return HiddenViceBinary.request(self, cmd, body, timeout)
        return super().request(cmd, body, timeout)


def labels(path):
    out = {}
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        m = re.fullmatch(r'al\s+(?:C:)?([0-9a-fA-F]+)\s+\.(\w+)', line.strip())
        if m:
            out[m[2]] = int(m[1], 16)
    return out


class Test:
    def __init__(self, a):
        self.a = a
        self.folder = a.folder.resolve()
        self.folder.mkdir(parents=True, exist_ok=False)
        self.game = a.game.resolve()
        self.prg = self.game/'build/SpaceTaxi-Ultimate.dali.prg'
        self.source_disk = self.game/'build/SpaceTaxi-Ultimate.d64'
        self.labelpaths = [self.game/'build/SpaceTaxi.labels', self.game/'build/menu.labels']
        self.L = {}
        for p in self.labelpaths:
            self.L.update(labels(p))
        bindings = [Path(__file__), self.prg, self.source_disk, VICE] + self.labelpaths
        self.r = {'status': 'running', 'scope': __doc__, 'case': a.case,
                  'bindings': {str(p): sha(p) for p in bindings},
                  'sessions': [], 'states': [], 'inputs': [], 'matrix': [],
                  'checks': [], 'demos': [], 'full_playthrough_claim': False,
                  'no_game_code_RAM_register_GETIN_writes': True}
        self.began = time.monotonic()
        self.v = None
        self.cp = {}
        self.disk = None
        self.before = None
        self.protected = None
        self.save()

    def save(self):
        self.r['elapsed_seconds'] = round(time.monotonic()-self.began, 3)
        (self.folder/'qualification.json').write_bytes((json.dumps(self.r, indent=2)+'\n').encode('utf-8'))

    def b(self, a):
        return self.v.memory(a, a, 'ram')[0]

    def mem(self, a, z):
        return self.v.memory(a, z, 'ram')

    def to(self, pc, timeout=120):
        self.v.run_instructions(1)
        return self.v.resume_until(pc, timeout=timeout)

    def pins(self, bits, tag):
        resource_integer(self.v, 'JoyPort2Device', 37)
        self.v.joystick(1, 255 ^ bits)
        self.r['inputs'].append({'tag': tag, 'bits': bits, 'PC': self.v.registers()['PC']})

    def matrix(self, keys, tag):
        resource_integer(self.v, 'JoyPort2Device', 1)
        self.v.keyboard_roundtrip = True
        try:
            z = set_matrix(self.v, self.folder, '%03d-%s' % (len(self.r['matrix']), tag), keys)
        finally:
            self.v.keyboard_roundtrip = False
        assert all(z[k] for k in ('c64_ram_unchanged', 'pc_unchanged', 'other_snapshot_bytes_unchanged'))
        z['tag'] = tag
        self.r['matrix'].append(z)
        self.save()

    def keyto(self, keys, pc, tag):
        self.matrix(keys, tag+'-down')
        self.to(pc)
        self.matrix([], tag+'-up')

    def counts(self):
        return {n: self.v.checkpoint_info(cp)['hits'] for n, cp in self.cp.items()}

    def state(self, tag):
        z = {'tag': tag, 'registers': self.v.registers(),
             'module': chr(self.b(0x716b)), 'attract': self.b(0x721c),
             'recording': self.b(0x5e9d), 'pointer': self.b(0x3f) | self.b(0x40) << 8,
             'score_device': self.b(self.L['ScoreDevice']),
             'score_tainted': self.b(self.L['ScoreTainted']), 'io_counts': self.counts()}
        for n in ('DemoReadValid', 'DemoReadStatus', 'DemoSaveStatus', 'DemoDevice',
                  'DemoResult', 'DemoLoadResult', 'DemoSaveResult', 'DemoFileLength',
                  'DemoOperation', 'DemoStatus'):
            if n in self.L:
                z[n] = self.b(self.L[n])
        if 'DemoEnd' in self.L:
            z['DemoEnd'] = self.b(self.L['DemoEnd']) | self.b(self.L['DemoEnd']+1) << 8
        self.r['states'].append(z)
        self.save()
        return z

    def demo_name(self, letter):
        return (self.a.demo_prefix + letter).upper().encode('ascii')

    def c1541(self, args):
        r = subprocess.run([str(C1541)]+list(map(str, args)), stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, check=True)
        with (self.folder/'c1541.log').open('ab') as f:
            f.write(r.stdout)

    def prepare(self):
        if self.a.case in ('no-device', 'reset-no-device'):
            self.r['no_D64_attached'] = True
            return
        self.disk = self.folder/'private-test.d64'
        shutil.copyfile(self.source_disk, self.disk)
        initial = disk_files(self.disk)
        assert initial[b'SPACE TAXI'] == self.prg.read_bytes()
        assert not any(k.startswith(self.a.demo_prefix.upper().encode()) for k in initial)
        if self.a.case in ('valid-slots', 'malformed', 'bad-controls', 'end-guard', 'max-size',
                           'reset', 'reset-readonly', 'reset-offline'):
            for letter in 'HMST':
                # Original SAVE included one unpaired trailing byte. A clean
                # custom file comprises only the original complete event pairs.
                data = (ROOT/('D64/demo-'+letter.lower()+'.prg')).read_bytes()[:-1]
                if self.a.case == 'malformed':
                    data = {'H': b'\x03\x09'+data[2:],
                            'M': b'\x02',
                            'S': b'\x02\x09'+data[2:10],
                            'T': b'\x02\x09'+b'\x80\x01'*1665}[letter]
                    if letter == 'S':
                        data += b'\x80'  # Odd event bytes after a valid prefix.
                if self.a.case == 'bad-controls':
                    data = {'H': b'\x02\x09\x80\x00',
                            'M': b'\x02\x09\xa0\x01',
                            'S': b'\x02\x09\x80\xc9',
                            'T': b'\x02\x09'}[letter]
                if self.a.case == 'end-guard':
                    data = b'\x02\x09\x80\x01'
                if self.a.case == 'max-size':
                    data = b'\x02\x09'+b'\x80\x01'*1664
                path = self.folder/('seed-demo-'+letter+'.prg')
                path.write_bytes(data)
                self.c1541(['-attach', self.disk, '-write', path, self.demo_name(letter).decode().lower()])
        if self.a.case == 'disk-full':
            # Read the actual BAM count; the current base image has 460 free blocks.
            d = self.disk.read_bytes()
            counts = [0]+[21]*17+[19]*7+[18]*6+[17]*5
            bam = d[256*sum(counts[:18]):256*(sum(counts[:18])+1)]
            free = sum(bam[4*t] for t in range(1, 36) if t != 18)
            path = self.folder/'filler.dat'
            path.write_bytes(bytes(free*254))
            self.c1541(['-attach', self.disk, '-write', path, 'filler'])
            self.r['full_disk_filler_blocks'] = free
        self.before = disk_files(self.disk)
        self.r['disk_before_sha256'] = sha(self.disk)
        self.r['disk_file_names_before'] = [n.decode() for n in self.before]
        if self.a.case in ('readonly', 'reset-readonly'):
            self.disk.chmod(stat.S_IREAD)
        self.save()

    def open(self, tag, fresh=False):
        extra = ['-drive8type', '1541', '-8', str(self.disk.resolve())] if self.disk else ['-drive8type', '0']
        self.v = DemoVice(VICE, self.folder/(tag+'-vice.log'), extra_cli=extra, startup_timeout=90)
        self.v.__enter__()
        if self.disk:
            for n, val in [('Speed', 0), ('Drive8TrueEmulation', 1), ('TrapDevice8', 0),
                           ('AutostartHandleTrueDriveEmulation', 0)]:
                resource_integer(self.v, n, val)
            self.v.resume_until(0xe5cd, timeout=90)
            self.v.basic_command('LOAD"SPACE TAXI",8,1\r')
            self.to(0xa486)
            self.to(0xe5cd, timeout=240)
            p = self.prg.read_bytes()
            origin = int.from_bytes(p[:2], 'little')
            assert self.mem(origin, origin+len(p)-3) == p[2:]
            self.v.basic_command('RUN\r')
            self.v.run_instructions(1)
        else:
            self.v.autostart(self.prg)
        self.v.resume_until(self.L['MenuPoll'], timeout=240)
        self.pins(0, 'cold trainer menu neutral')
        assert self.mem(self.L['TrainerPermissions'], self.L['TrainerPermissions']+21) == bytes(22)
        self.cp = {n: self.v.checkpoint(a, stop=False) for n, a in
                   [('OPEN', 0xffc0), ('LOAD', 0xffd5), ('SAVE', 0xffd8)]}
        for cp in self.cp.values():
            expr = b'(@cpu:$0001 & $02) != $00'
            self.v.request(0x22, struct.pack('<IB', cp, len(expr))+expr)
        self.protected = self.mem(0x1604, 0x176f)
        self.state(tag+'-cold-menu')
        self.v.screenshot(self.folder/(tag+'-automatic-menu.png'))
        if self.a.case in ('offline', 'reset-offline') and not fresh:
            resource_integer(self.v, 'Drive8Type', 0)
            self.r['device_disabled_after_cold_score_read'] = True

    def close(self):
        if self.v:
            self.v.assert_hidden()
            self.v.close()
            self.r['sessions'].append(self.v.close_report)
            z = self.v.close_report
            assert z['process_closed'] and z['quit_acknowledged'] and z['returncode'] == 0 and not z['kill_used']
            self.v = None
            self.cp = {}
            self.save()

    def menu_tap(self, bits, tag):
        self.pins(bits, tag)
        self.to(self.L['MenuRedraw'])
        self.pins(0, 'release '+tag)
        self.v.resume_until(self.L['MenuPoll'])
        self.to(self.L['MenuPoll'])

    def menu_set(self, row, wanted):
        for _ in range(23):
            if self.b(self.L['MenuRow']) == row:
                break
            self.menu_tap(2, 'menu DOWN')
        else:
            raise AssertionError('Menu row missing')
        for _ in range(3):
            if self.b(self.L['TrainerPermissions']+row) == wanted:
                break
            self.menu_tap(8, 'menu RIGHT row '+str(row))
        assert self.b(self.L['TrainerPermissions']+row) == wanted

    def title(self, secret=False):
        if secret:
            self.menu_set(16, 1)
        self.keyto(['RETURN'], self.L['MenuStart'], 'cold menu RETURN')
        self.v.resume_until(0x47e4, timeout=180)
        self.state('original-title')
        self.v.screenshot(self.folder/'original-title.png')

    def record(self):
        self.title(secret=True)
        self.pins(2, 'title DOWN original instructions')
        self.to(0x55aa)
        self.pins(0, 'release instructions DOWN')
        self.keyto(['STAR'], 0x5887, 'original secret menu STAR')
        self.keyto(['1'], 0x58ae, 'original record option 1')
        self.v.resume_until(0x5086)
        self.v.screenshot(self.folder/'record-screen-selector.png')
        self.keyto(['H'], 0x509d, 'original record screen H')
        self.v.resume_until(0x5f40, timeout=180)
        self.pins(9, 'record UP+LEFT naturally into wall')
        assert self.b(0x5e9d) == 1 and self.b(0x721c) == 1
        self.state('recording-native-start')
        self.v.resume_until(0x4955, timeout=180)
        z = self.state('original-recording-natural-finish')
        self.r['recording_finish_buffer'] = self.mem(0x0902, 0x1603).hex()
        self.r['recording_finish_pointer'] = z['pointer']
        self.v.screenshot(self.folder/'recording-natural-finish.png')
        self.v.resume_until(0x47e4, timeout=180)
        self.pins(0, 'recording returned title neutral')
        assert self.mem(0x1604, 0x176f) == self.protected
        self.state('after-original-recording-save-return')
        self.v.screenshot(self.folder/'title-after-record-save.png')
        # Prove that the returned original program still runs and polls input.
        for _ in range(10):
            self.to(0x47e4)
        self.r['recording_returned_to_original_title_ten_iterations'] = True

    def attract(self, expected, cycles=4):
        self.title()
        for _ in range(cycles):
            self.v.resume_until(0x621f, timeout=180)
            letter = chr(self.b(0x716b))
            self.v.resume_until(0x5f40, timeout=180)
            assert letter in 'HMST', letter
            payload = expected.get(letter)
            if payload is None:
                payload = (ROOT/('D64/demo-'+letter.lower()+'.prg')).read_bytes()
            assert payload[:2] == b'\x02\x09'
            actual = self.mem(0x0902, 0x0902+len(payload)-3)
            assert actual == payload[2:], (letter, len(payload), actual.hex()[:80], payload[2:].hex()[:80])
            assert self.b(0x721c) != 0 and self.b(0x5e9d) == 0
            assert self.mem(0x1604, 0x176f) == self.protected
            state = self.state('native-attract-'+letter)
            if 'DemoReadValid' in self.L:
                assert state['DemoReadValid'] == int(letter in expected), state
            self.v.screenshot(self.folder/('native-attract-'+letter+'.png'))
            # Execute enough genuine original playback iterations to expose
            # immediate decode/state errors while retaining ordinary timing.
            for _ in range(20):
                self.to(0x5f40)
            self.r['demos'].append({'module': letter, 'file_payload_bytes_exact': len(payload)-2,
                                   'payload_sha256': hashlib.sha256(payload).hexdigest(),
                                   'twenty_original_game_loop_iterations': True, 'state': state})
            self.save()
        assert sorted(x['module'] for x in self.r['demos']) == list('HMST')

    def endpoint_guard(self):
        self.title()
        for _ in range(4):
            self.v.resume_until(0x621f, timeout=180)
            letter = chr(self.b(0x716b))
            self.v.resume_until(0x5f40, timeout=180)
            assert self.mem(0x0902, 0x0903) == b'\x80\x01'
            z = self.state('short-custom-demo-'+letter)
            assert z['DemoReadValid'] == 1 and z['DemoEnd'] == 0x0904
            self.v.resume_until(0x47e4, timeout=120)
            assert self.mem(0x1604, 0x176f) == self.protected
            self.state('short-demo-returned-title-'+letter)
            self.r['demos'].append({'module': letter, 'bounded_end': 0x0904,
                                   'returned_to_original_title': True})
        assert sorted(x['module'] for x in self.r['demos']) == list('HMST')
        self.r['checks'].append('Four minimum-size custom streams exhausted safely and returned to title through the original engine')

    def reset_demos(self):
        self.menu_set(20, 1)
        self.v.screenshot(self.folder/'reset-demo-files-selected.png')
        self.title()
        assert self.b(0x5e9d) == 0 and self.mem(0x5564, 0x5565) == bytes(2)
        assert self.b(self.L['ScoreTainted']) == 0
        self.state('actual-trainer-menu-reset-returned-title')
        self.v.screenshot(self.folder/'title-after-demo-reset.png')
        self.close()
        if self.disk:
            self.disk.chmod(stat.S_IREAD | stat.S_IWRITE)
            after = disk_files(self.disk)
            for n, data in self.before.items():
                if not n.startswith(self.a.demo_prefix.upper().encode()) or self.a.case != 'reset':
                    assert after[n] == data
            if self.a.case == 'reset':
                assert not any(n.startswith(self.a.demo_prefix.upper().encode()) for n in after)
            else:
                assert after == self.before
            self.r['disk_after_sha256'] = sha(self.disk)
            self.r['disk_file_names_after'] = [n.decode() for n in after]
            self.open('fresh-after-reset', fresh=True)
            expected = ({k: (ROOT/('D64/demo-'+k.lower()+'.prg')).read_bytes()[:-1] for k in 'HMST'}
                        if self.a.case != 'reset' else {})
            self.attract(expected)
            self.close()
            assert disk_files(self.disk) == after
        self.r['checks'].append('Actual physical trainer RESET DEMO FILES returned safely; media contents and fresh demo selection match the reset outcome')

    def component(self, name):
        # Only the explicit score-gate case uses synthetic native callers.
        # The true title CPU stack/registers are restored after each component.
        context = self.v.registers()
        stack = self.mem(0x100, 0x1ff)
        before = self.state(name+'-component-before')
        self.v.component_fixture = True
        try:
            self.v.call(self.L[name], sentinel=0x02ff, timeout=90)
            after = self.state(name+'-component-returned')
            self.v.write(0x100, stack)
            self.v.set_registers(**{k: context[k] for k in ('A', 'X', 'Y', 'PC', 'SP', 'FL')})
        finally:
            self.v.component_fixture = False
        self.r.setdefault('synthetic_score_gate_calls', []).append({
            'routine': name, 'entry': self.L[name], 'return': 0x02ff,
            'before': before, 'after': after, 'title_stack_and_registers_restored': True})
        return after

    def score_gate(self):
        self.r['score_gate_component_exception'] = ('Native score routines use declared synthetic CPU callers; '
                                                  'no gameplay or score-table data are injected')
        self.record()  # Exercise new demo SAVE at its actual original boundary first.
        table = self.mem(0x4a89, 0x4b82)
        assert self.b(self.L['ScoreTainted']) == 0
        baseline = self.counts()['SAVE']
        self.component('ScoreSave')
        assert self.counts()['SAVE'] == baseline+1
        self.component('ScoreMarkUsed')
        assert self.b(self.L['ScoreTainted']) == 1
        before = self.counts()['SAVE']
        self.component('ScoreSave')
        assert self.counts()['SAVE'] == before
        # All effect flags and permissions are still disabled; the used latch
        # alone must keep a preceding trained run ineligible.
        assert self.mem(self.L['TrainerPermissions'], self.L['TrainerPermissions']+13) == bytes(14)
        self.component('ScoreSave')
        assert self.counts()['SAVE'] == before and self.b(self.L['ScoreTainted']) == 1
        self.component('ScoreRunBegin')
        assert self.b(self.L['ScoreTainted']) == 0
        self.component('ScoreSave')
        assert self.counts()['SAVE'] == before+1
        self.component('ScoreMarkUsed')
        self.component('ScoreResetBegin')
        assert self.b(self.L['ScoreForceReset']) == 1
        self.component('ScoreSave')
        assert self.counts()['SAVE'] == before+2
        assert self.b(self.L['ScoreForceReset']) == 0
        assert self.mem(0x4a89, 0x4b82) == table
        for _ in range(10):
            self.to(0x47e4)
        self.r['checks'].append('After actual custom-demo SAVE, native score gate permits clean/new/reset saves and rejects the persistent used-cheat latch with all trainers disabled')
        self.close()
        after = disk_files(self.disk)
        assert after[b'TAXI-HISCORES'] == self.before[b'TAXI-HISCORES']
        self.r['score_table_and_score_file_unchanged'] = True

    def run(self):
        try:
            self.prepare()
            self.open('initial')
            if self.a.case.startswith('reset'):
                self.reset_demos()
            elif self.a.case == 'score-gate':
                self.score_gate()
            elif self.a.case in ('missing', 'valid-slots', 'malformed', 'bad-controls', 'end-guard', 'max-size'):
                expected = {k: (ROOT/('D64/demo-'+k.lower()+'.prg')).read_bytes()[:-1]
                            for k in 'HMST'} if self.a.case == 'valid-slots' else {}
                if self.a.case == 'max-size':
                    expected = {k: b'\x02\x09'+b'\x80\x01'*1664 for k in 'HMST'}
                if self.a.case == 'end-guard':
                    self.endpoint_guard()
                else:
                    self.attract(expected)
                self.r['checks'].append('Four original attract screens loaded and ran; all expected demo payload bytes match')
                self.close()
                assert disk_files(self.disk) == self.before
            else:
                self.record()
                self.close()
                if self.disk:
                    self.disk.chmod(stat.S_IREAD | stat.S_IWRITE)
                    after = disk_files(self.disk)
                    self.r['disk_file_names_after'] = [k.decode() for k in after]
                    self.r['disk_after_sha256'] = sha(self.disk)
                if self.a.case == 'roundtrip':
                    name = self.demo_name('H')
                    assert name in after, list(after)
                    saved = after[name]
                    assert saved[:2] == b'\x02\x09' and 4 <= len(saved) <= 0x0d02
                    captured = bytes.fromhex(self.r['recording_finish_buffer'])
                    assert saved[2:] == captured[:len(saved)-2]
                    for name0, data in self.before.items():
                        assert after[name0] == data
                    self.r['saved_demo'] = {'name': name.decode(), 'bytes': len(saved),
                                            'sha256': hashlib.sha256(saved).hexdigest(), 'hex': saved.hex()}
                    self.open('fresh', fresh=True)
                    self.attract({'H': saved})
                    self.close()
                    assert disk_files(self.disk) == after
                    self.r['checks'].append('Real original recording created one custom file; fresh process reloaded it exactly and ran native playback')
                elif self.disk:
                    for n, data in self.before.items():
                        assert after[n] == data
                    assert not any(n.startswith(self.a.demo_prefix.upper().encode()) and data for n, data in after.items())
                    self.r['checks'].append('Native original record/save failure returned safely; all preexisting file payloads unchanged')
                else:
                    self.r['checks'].append('RAM PRG without media completed native original recording and returned safely')
            assert all(sha(p) == h for p, h in self.r['bindings'].items())
            self.r['status'] = 'passed'
        except BaseException as e:
            self.r.update(status='failed', error=repr(e), traceback=traceback.format_exc())
            print(self.r['traceback'], flush=True)
        finally:
            if self.v:
                try:
                    self.close()
                except BaseException as e:
                    self.r['closing_error'] = repr(e)
            if self.disk:
                self.disk.chmod(stat.S_IREAD | stat.S_IWRITE)
            self.r['capture_hashes'] = {p.name: sha(p) for p in self.folder.glob('*.png')}
            self.save()
        print(json.dumps({k: self.r.get(k) for k in ('case', 'status', 'error', 'elapsed_seconds', 'sessions')}, indent=2), flush=True)
        return int(self.r['status'] != 'passed')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game', type=Path, default=ROOT/'UltimateCustomDemos')
    p.add_argument('--case', choices=('roundtrip', 'missing', 'valid-slots', 'malformed', 'bad-controls', 'end-guard', 'max-size',
                                    'readonly', 'disk-full', 'offline', 'no-device',
                                    'reset', 'reset-readonly', 'reset-offline', 'reset-no-device', 'score-gate'), required=True)
    p.add_argument('--folder', type=Path, required=True)
    p.add_argument('--demo-prefix', default='TAXI-DEMO-')
    return Test(p.parse_args()).run()


if __name__ == '__main__':
    raise SystemExit(main())
