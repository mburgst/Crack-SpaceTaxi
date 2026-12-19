"""Bounded equivalence of compact draw proposal against original engine calls.

This diagnostic changes no build input. It executes the original text primitive,
not a mock, and checks ordered draw arguments and all screen/colour bytes.
"""
import hashlib
import json
import random
import re
import sys
from pathlib import Path
from py65.devices.mpu6502 import MPU

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
raw = (ROOT / 'UltimateStartupMenu/build/SpaceTaxi-Ultimate.prg').read_bytes()
memory = bytearray(65536)
origin = int.from_bytes(raw[:2], 'little')
memory[origin:origin + len(raw) - 2] = raw[2:]
stem = sys.argv[1] if len(sys.argv)>1 else 'compact-original-text'
v2 = stem.endswith('-v2')
candidate_base = 0x4e55 if v2 else 0x5642
candidate = (HERE / (stem+'.bin')).read_bytes()
labels = {m[2]: int(m[1], 16)
          for line in (HERE / (stem+'.labels')).read_text().splitlines()
          if (m := re.match(r'al ([\da-f]+) \.(\w+)', line))}
ranges = [(0x5642, labels['CompactCreditsEnd']),
          (0x57ea, labels['CompactSecretEnd'])]
cases = [('credits', 0x5642, 0x56ca), ('secret', 0x57ea, 0x5883)]
holes = [(labels['CompactCreditsEnd'], 0x56ca), (labels['CompactSecretEnd'], 0x5883)]
if v2:
    ranges += [(0x545e, labels['CompactShiftEnd']), (0x4e55, labels['CompactPromptEnd'])]
    cases += [('shift', 0x545e, 0x54e6), ('name_prompt', 0x4e55, 0x4e99)]
    holes += [(labels['CompactShiftEnd'], 0x54e6), (labels['CompactPromptEnd'], 0x4e99)]

def execute(initial, start, stop, compact):
    ram = bytearray(initial)
    if compact:
        for a, b in ranges:
            ram[a:b] = candidate[a - candidate_base:b - candidate_base]
    cpu = MPU(memory=ram)
    cpu.pc, cpu.sp, cpu.p = start, 0xd7, 0x20
    draws = []
    for step in range(200000):
        if cpu.pc == stop:
            return ram, cpu, draws, step
        if cpu.pc == 0x41c2:
            draws.append({'pointer': ram[0x68] | ram[0x69] << 8,
                          'x': cpu.x, 'y': cpu.y, 'colour': cpu.a,
                          'sp': cpu.sp})
        cpu.step()
    raise AssertionError(('did not finish', hex(cpu.pc), compact))

rows = []
for seed in range(32):
    rng = random.Random(seed)
    initial = bytearray(memory)
    initial[0x400:0x800] = bytes(rng.randrange(256) for _ in range(1024))
    initial[0xd800:0xdc00] = bytes(rng.randrange(16) for _ in range(1024))
    initial[0x71b7] = 4
    initial[0x71b8] = 0
    initial[0x71bb] = 255
    initial[0x71bc] = 0
    # Cover all original mutable secret-menu marker combinations.
    initial[0x595c] = 0x2a if seed & 1 else 0x20
    initial[0x5975] = 0x20 if seed & 1 else 0x2a
    initial[0x5997] = 0x2a if seed & 2 else 0x20
    initial[0x59bc] = 0x20 if seed & 2 else 0x2a
    for kind, start, stop in cases:
        before, old, old_draws, old_steps = execute(initial, start, stop, False)
        after, new, new_draws, new_steps = execute(initial, start, stop, True)
        for a, b in [(0x400, 0x800), (0xd800, 0xdc00)]:
            assert before[a:b] == after[a:b], (kind, seed, hex(a))
        assert old.pc == new.pc == stop
        assert old.sp == new.sp == 0xd7
        # Original $4056's exhausted multiplier at65 retains entry-carry noise;
        # it is reinitialized on every use, and is dead after original plotting.
        allowed = set(range(0x100,0x200)) | {0x65,0x68,0x69}
        for a,b in ranges:
            allowed.update(range(a,b))
        other_changes = [a for a in range(65536) if before[a] != after[a] and a not in allowed]
        assert not other_changes, (kind, seed, [hex(a) for a in other_changes])
        # The helper has one extra JSR and one saved index on the stack.
        # The original primitive receives identical pointers/coordinates/colours.
        def logical(draw):
            return {k: v for k, v in draw.items() if k != 'sp'}
        assert list(map(logical, old_draws)) == list(map(logical, new_draws))
        rows.append({'seed': seed, 'screen': kind,
                     'draws': list(map(logical, new_draws)),
                     'original_steps': old_steps, 'compact_steps': new_steps,
                     'screen_and_colour_identical': True,
                     'ending_pc': hex(new.pc), 'ending_sp': hex(new.sp),
                     'same_ordered_original_draws': True})

report = {'status': 'passed', 'candidate_base_prg_sha256': hashlib.sha256(raw).hexdigest(),
          'cases': len(rows), 'screen_and_colour_bytes_compared': len(rows) * 2048,
          'replacement_ranges': [{'start': hex(a), 'end_exclusive': hex(b), 'bytes': b-a}
                                 for a, b in ranges],
          'new_reusable_holes': [{'start': hex(a), 'end_exclusive': hex(b), 'bytes': b-a}
                                 for a, b in holes],
          'reclaimed_bytes': sum(b-a for a,b in holes),
          'rows': rows,
          'limits': ['Bounded py65 execution of the draw spans, not native VICE.',
                     'Zero-page 68/69 advances past the last string; exhausted multiplier65 may retain different entry carry. All are dead plot scratch at the boundary.',
                     'A/X/Y/P and dead stack cells need not match at the pre-poll boundary; PC and SP do.',
                     'Only normal original text mode with 71B8=0, 71BB=FF and 71BC=0 is claimed.']}
(HERE/('COMPACT_TEXT_EQUIVALENCE_V2.json' if v2 else 'COMPACT_TEXT_EQUIVALENCE.json')).write_bytes(json.dumps(report, indent=2).encode('utf-8'))
print(json.dumps({k:v for k,v in report.items() if k != 'rows'}, indent=2))
