"""Independent read-only path enumeration of the current emitted 6502 score policy.

This is a bounded emitted-code audit, not native VICE qualification. The tiny
interpreter rejects every unsupported opcode; ROM setup calls are spies and
the only scoring boundary observed is a mapped call of KERNAL SAVE $FFD8.
No production file is written. Native disk tests remain independently required.
"""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(r'C:/C64/Source/Space_Taxi')
HERE = Path(__file__).resolve().parent
GAME = ROOT / 'UltimateStartupMenu'
PIN = 'c77d1dad79690841750b417241b9d8ea77418bebca8003cce2137efa3fa3de55'
DPIN = '6ff37b59a03e204b86b3d6b62241a472fff18bc42cf84d39d285d4b0babcb237'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class CPU:
    def __init__(self, memory, pc, stops=()):
        self.ram = bytearray(memory)
        self.pc = pc
        self.a = self.x = self.y = 0
        self.z = self.n = False
        self.calls = []
        self.writes = []
        self.stack = []
        self.stops = set(stops)
        self.terminal = None

    def nz(self, value):
        value &= 255
        self.z = value == 0
        self.n = bool(value & 128)
        return value

    def word(self, at):
        return self.ram[at] | self.ram[at + 1] << 8

    def write(self, at, value):
        value &= 255
        self.ram[at] = value
        self.writes.append((at, value))

    def run(self):
        for _ in range(10000):
            if self.pc in self.stops:
                self.terminal = self.pc
                return self
            p = self.pc
            op = self.ram[p]
            self.pc += 1
            if op in (0xA9, 0xA2, 0xA0):
                value = self.nz(self.ram[self.pc]); self.pc += 1
                if op == 0xA9: self.a = value
                elif op == 0xA2: self.x = value
                else: self.y = value
            elif op in (0xAD, 0xAE, 0xBD):
                at = self.word(self.pc); self.pc += 2
                if op == 0xBD: at = (at + self.x) & 65535
                value = self.nz(self.ram[at])
                if op == 0xAE: self.x = value
                else: self.a = value
            elif op in (0x8D, 0x9D, 0x85):
                if op == 0x85:
                    at = self.ram[self.pc]; self.pc += 1
                else:
                    at = self.word(self.pc); self.pc += 2
                    if op == 0x9D: at = (at + self.x) & 65535
                self.write(at, self.a)
            elif op in (0x1D, 0x0D):
                at = self.word(self.pc); self.pc += 2
                if op == 0x1D: at = (at + self.x) & 65535
                self.a = self.nz(self.a | self.ram[at])
            elif op in (0x49, 0x29, 0xC9, 0xE0):
                value = self.ram[self.pc]; self.pc += 1
                if op == 0x49: self.a = self.nz(self.a ^ value)
                elif op == 0x29: self.a = self.nz(self.a & value)
                elif op == 0xC9: self.nz(self.a - value)
                else: self.nz(self.x - value)
            elif op == 0xCD:
                self.nz(self.a - self.ram[self.word(self.pc)]); self.pc += 2
            elif op in (0xCA, 0xE8, 0x88):
                if op == 0xCA: self.x = self.nz(self.x - 1)
                elif op == 0xE8: self.x = self.nz(self.x + 1)
                else: self.y = self.nz(self.y - 1)
            elif op in (0xEE, 0xC6):
                if op == 0xEE:
                    at = self.word(self.pc); self.pc += 2
                    value = self.nz(self.ram[at] + 1)
                else:
                    at = self.ram[self.pc]; self.pc += 1
                    value = self.nz(self.ram[at] - 1)
                self.write(at, value)
            elif op in (0xD0, 0xF0, 0x10):
                offset = self.ram[self.pc]; self.pc += 1
                take = (not self.z) if op == 0xD0 else (self.z if op == 0xF0 else not self.n)
                if take: self.pc += offset if offset < 128 else offset - 256
            elif op == 0x4C:
                self.pc = self.word(self.pc)
            elif op == 0x20:
                target = self.word(self.pc); self.pc += 2
                self.calls.append({'address': target, 'a': self.a, 'x': self.x, 'y': self.y})
                if target in (0xFFBA, 0xFFBD, 0xFFD8):
                    pass  # register-preserving spies; no branch depends on ROM flags
                else:
                    self.stack.append(self.pc); self.pc = target
            elif op == 0x60:
                if self.stack: self.pc = self.stack.pop()
                else:
                    self.terminal = 'RTS'; return self
            elif op == 0xEA:
                pass
            else:
                raise AssertionError(('Unsupported emitted opcode', hex(p), hex(op)))
        raise AssertionError('Interpreter bound exceeded')


def main():
    assert sha(GAME/'build/SpaceTaxi-Ultimate.dali.prg') == PIN
    assert sha(GAME/'build/SpaceTaxi-Ultimate.d64') == DPIN
    labels = {}
    for line in (GAME/'build/SpaceTaxi.labels').read_text().splitlines():
        m = re.fullmatch(r'al ([0-9a-fA-F]+) \.(\w+)', line)
        if m: labels[m[2]] = int(m[1], 16)
    image = (GAME/'build/SpaceTaxi-Ultimate.prg').read_bytes()
    load = int.from_bytes(image[:2], 'little')
    base = bytearray(65536)
    base[load:load+len(image)-2] = image[2:]
    runtime = labels['ScoreRuntimeStart']
    install = labels['ScoreInstallImage']
    length = labels['ScoreRuntimeEnd'] - runtime
    base[runtime:runtime+length] = base[install:install+length]
    taint, force, device = (labels[x] for x in ('ScoreTainted', 'ScoreForceReset', 'ScoreDevice'))
    perms = labels['TrainerPermissions']
    report = {'status': 'running', 'scope': __doc__, 'candidate_sha256': PIN,
              'd64_sha256': DPIN, 'producer_sha256': sha(__file__),
              'raw_sha256': sha(GAME/'build/SpaceTaxi-Ultimate.prg'),
              'labels_sha256': sha(GAME/'build/SpaceTaxi.labels'), 'checks': {}}
    checks = report['checks']

    # Every combination of the fourteen menu-continuous flags, with the
    # original sprite-kill cheat both enabled and disabled, uses real bytes.
    for mask in range(1 << 14):
        for secret in (0, 1):
            c = CPU(base, labels['ScoreRunBegin'])
            for bit in range(14): c.ram[perms+bit] = (mask >> bit) & 1
            c.ram[0x5569] = secret
            c.ram[taint] = 255
            c.run()
            assert c.terminal == 'RTS'
            assert c.ram[taint] == int(bool(mask or secret))
            assert {ad for ad, _ in c.writes} == {taint}
    checks['new_game_all_32768_continuous_and_original_kill_combinations'] = True

    for old in range(256):
        c = CPU(base, labels['ScoreMarkUsed']); c.ram[taint] = old; c.run()
        assert c.ram[taint] == 1 and c.writes == [(taint, 1)]
        c = CPU(base, labels['ScoreEntryGate'], (0x4D55,)); c.ram[taint] = old; c.run()
        assert c.terminal == (0x4D55 if old == 0 else 'RTS')
        assert not c.writes
    checks['mark_latches_all256_incoming_values_and_all_nonzero_states_deny_entry'] = True

    flag_addresses = [base[labels['TrainerFlagLo']+i] | base[labels['TrainerFlagHi']+i] << 8 for i in range(14)]
    # Start at the shared permission boundary after the keyboard lookup has
    # independently resolved a physical key. Native tests verify the lookup.
    for index in range(16):
        for allowed in (0, 1):
            for old_active in (0, 1):
                c = CPU(base, labels['TrainerPermission'], (labels['TrainerFeedback'], 0x68F2))
                c.x = index; c.ram[perms+index] = allowed
                if index < 14: c.ram[flag_addresses[index]] = old_active
                c.run()
                assert c.ram[taint] == allowed
                if index < 14: assert c.ram[flag_addresses[index]] == (old_active ^ allowed)
                elif index == 14: assert c.terminal == (0x68F2 if allowed else 'RTS')
                else: assert c.ram[labels['TrainerSkipPending']] == allowed
    checks['all14_toggle_OFF_ON_plus_F7_and_skip_permission_boundaries_mark_first'] = True

    for allowed in (0, 1):
        for pressed, held in ((2, 0), (0, 2), (2, 2)):
            c = CPU(base, labels['TrainerCommodore'], (0x68F2,))
            c.ram[perms+14] = allowed; c.ram[0x028D] = pressed
            c.ram[labels['TrainerCommodoreHeld']] = held; c.run()
            effect = allowed and pressed == 2 and held == 0
            assert c.ram[taint] == int(bool(effect))
    checks['Commodore_refill_marks_only_allowed_rising_edge'] = True

    for dirty in range(256):
        for reset in (0, 1, 255):
            for dev in (0, 8, 30):
                c = CPU(base, labels['ScoreSave'])
                c.ram[taint] = dirty; c.ram[force] = reset; c.ram[device] = dev; c.run()
                saves = [x for x in c.calls if x['address'] == 0xFFD8]
                allowed = bool(dev and (reset or not dirty))
                assert len(saves) == int(allowed)
                assert c.ram[taint] == dirty
                assert c.ram[force] == (reset if dirty and not reset else 0)
                if allowed:
                    assert saves == [{'address': 0xFFD8, 'a': 0xFB, 'x': 0x83, 'y': 0x4B}]
                    assert c.ram[0xFB:0xFD] == bytes([0x89, 0x4A])
    checks['save_denies_every_nonzero_taint_except_explicit_reset_and_exact250byte_range'] = True

    initial = bytes((i*37+19) & 255 for i in range(250))
    blank_record = b' '*7+b'\0'+b' '*15+b'\0'
    for dirty in (0, 1, 255):
        c = CPU(base, 0x4F9C)
        c.ram[taint] = dirty; c.ram[device] = 8
        c.ram[0x4A89:0x4B83] = initial; c.run()
        assert c.ram[0x4A89:0x4B79] == blank_record*10
        assert c.ram[0x4B79:0x4B83] == initial[240:]
        assert c.ram[taint] == dirty and c.ram[force] == 0
        assert sum(x['address'] == 0xFFD8 for x in c.calls) == 1
    checks['original_reset_blanks_all10_records_retains10_metadata_bytes_saves_once_without_untaint'] = True

    for mode in (0, 1, 255):
        c = CPU(base, labels['ScoreManualSelector'], (0x51A9,))
        c.ram[0x5568] = mode; c.run()
        assert c.terminal == 0x51A9 and c.ram[taint] == mode
        assert c.z == (mode == 0) and c.n == bool(mode & 128)
    checks['original_manual_selector_taints_when_used_and_retains_original_branch_flags'] = True

    expected_hooks = {0x4D52: ('ScoreEntryGate', 0x4C), 0x4E11: ('ScoreSave', 0x4C),
                      0x4F9C: ('ScoreResetBegin', 0x20), 0x51A6: ('ScoreManualSelector', 0x4C)}
    for at, (name, op) in expected_hooks.items():
        assert base[at:at+3] == bytes([op])+labels[name].to_bytes(2, 'little')
    checks['all4_original_policy_hooks_match_current_emitted_targets'] = True
    start = labels['TrainerBeginGame']
    assert base[start:start+9] == b'\x20'+labels['TrainerMenuCommit'].to_bytes(2,'little')+b'\x20'+labels['ScoreRunBegin'].to_bytes(2,'little')+b'\x4c\x95\x52'
    checks['new_game_commits_flags_then_new_latch_before_original_cabbie_setup'] = True
    report['status'] = 'passed_read_only_emitted_score_policy_audit'
    report['review_notes'] = [
        'No production bug found. The persistent game-wide latch is cleared only at actual new-game setup, not at deaths or cabbie changes.',
        'Original $6017..$602B final-player scoring reaches $4D52, shared with all original score insertion paths. ScoreEntryGate acts before comparison/insertion/name entry.',
        'Continuous menu YES starts active and already taints the game. Permission alone for unused refill/skip remains eligible. Physical key denial and actual effects require the separate native receipt.',
        'Explicit score reset is intentionally a SAVE even after cheating: it saves a freshly cleared table, not the cheated cash, consumes ForceReset, and preserves game taint.',
        'Native crash fixtures may set only original cash glyphs $07C2..$07C8, lives $71CF..$71D2, velocities $714C..$714F and taxi pose $7D61..$7D65/$7175/$717D/$7185. They must be disclosed as accelerated component tests, not naturally earned-score proof.'
    ]
    out = HERE/'emitted-score-policy-audit.json'
    out.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'status': report['status'], 'checks': len(checks), 'path': str(out)}))


if __name__ == '__main__':
    main()
