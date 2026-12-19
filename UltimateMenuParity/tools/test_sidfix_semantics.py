"""Exact assembled cold-start SID adapter: CPU contracts and native model A/B.

Original engine/assets only. Standalone helper is compiled from sidfix.asm;
native scratch loads never change any production file. Run --native for four
serial PAL/NTSC reSID cases; --raw binds the helper to an integrated PRG too.
"""
from pathlib import Path
import argparse, hashlib, json, struct, subprocess, sys, traceback
from py65.devices.mpu6502 import MPU

ULTIMATE = Path(__file__).resolve().parents[1]
ROOT = ULTIMATE.parent
AUDIT = ROOT/'Analysis/independent-bugfix-20261012'
sys.path.insert(0, str(AUDIT))
from qualify_sid_detector import DetectorVice, resource
sha = lambda data: hashlib.sha256(data).hexdigest()


class Bus:
    def __init__(self, memory, readings):
        self.ram = memory
        self.readings = list(readings)
        self.raster_reads = 0
        self.writes = []

    def __getitem__(self, address):
        if address == 0xd012:
            self.raster_reads += 1
            return (self.ram[address] + self.raster_reads) & 255
        if address == 0xd41b:
            assert self.readings, 'Unexpected oscillator read'
            return self.readings.pop(0)
        return self.ram[address]

    def __setitem__(self, address, value):
        value &= 255
        self.writes.append((address, value))
        # Original/read-only SID stores are electrically ignored.
        if not (0xd419 <= address <= 0xd41c):
            self.ram[address] = value


def assemble(folder):
    exe = Path(r'C:\C64\Tools\64tass-1.60.3243\64tass.exe')
    output = folder/'sidfix.prg'
    labels = folder/'sidfix.labels'
    command = [str(exe), '-i', '--cbm-prg', '-o', str(output),
               '-l', str(labels), '--vice-labels', str(ULTIMATE/'sidfix.asm')]
    result = subprocess.run(command, capture_output=True, text=True, check=True,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    data = output.read_bytes()
    symbols = {}
    for line in labels.read_text().splitlines():
        fields = line.split()
        if len(fields) == 3 and fields[0] == 'al':
            symbols[fields[2].lstrip('.')] = int(fields[1], 16)
    assert int.from_bytes(data[:2], 'little') == 0x5dce
    assert len(data)-2 == 96 and symbols['SidSpeechCodeEnd'] == 0x5e2e
    assert symbols['SidSpeechSecondRead'] == symbols['SidSpeechFirstRead']+6
    return data[2:], symbols, {'command': command, 'assembler_sha256': sha(exe.read_bytes()),
        'stdout': result.stdout, 'stderr': result.stderr, 'prg_sha256': sha(data)}


def fixture(code):
    memory = bytearray((i*37+19) & 255 for i in range(65536))
    original = (ROOT/'D64/taxi-cmd.prg').read_bytes()
    assert sha(original) == '8c3e6d225e25a28114fadf06cd67f9f56ad0851a3288b06c24126df345a86398'
    start = int.from_bytes(original[:2], 'little')
    memory[start:start+len(original)-2] = original[2:]
    # Current independently proven title-click fix is the production reset.
    for address, value in [(0x40a0, 5), (0x40a2, 24), (0x40a4, 0xfb), (0x40a5, 0xd3)]:
        memory[address] = value
    memory[0x5dce:0x5dce+len(code)] = code
    memory[0x9813] = 0x60
    memory[0xd011] = 0x1b
    memory[0xd015] = 0
    return memory


def call_cpu(bus, symbols, registers, sp):
    cpu = MPU(memory=bus)
    cpu.a, cpu.x, cpu.y, cpu.p = registers
    sentinel = 0x02ff
    bus.ram[0x100+sp] = (sentinel-1) >> 8
    bus.ram[0x100+((sp-1)&255)] = (sentinel-1) & 255
    cpu.sp = (sp-2) & 255
    cpu.pc = symbols['SidSpeechInit']
    steps = 0
    while cpu.pc != sentinel:
        assert steps < 1000, 'Unbounded startup adapter'
        cpu.step()
        steps += 1
    return cpu, steps


def cpu_cases(code, symbols):
    cases = 0
    template = fixture(code)
    pair_cases = [(2, 10), (3, 11), (2, 11), (3, 10), (2, 9), (0, 10), (255, 10), (2, 255)]
    expected_sid = {i: 0 for i in range(25)}
    expected_sid.update({14: 0x17, 15: 6, 18: 0x80, 20: 0x64, 24: 15})
    for pair in pair_cases:
        for status in range(256):
            for sp in [0, 1, 2, 7, 0x7f, 0xf9, 0xfe, 0xff]:
                registers = [(status*13+sp) & 255, (status*17+29) & 255,
                             (status*23+sp*5) & 255, status]
                memory = bytearray(template)
                # CPU-contract cases also confirm arbitrary saved VIC controls.
                memory[0xd011] = (status & 0x7f) | (0x80 if sp & 1 else 0)
                memory[0xd015] = (status*7+sp) & 255
                initial_vic = [memory[0xd011], memory[0xd015]]
                bus = Bus(memory, pair)
                before = bytes(memory)
                cpu, steps = call_cpu(bus, symbols, registers, sp)
                assert (cpu.a, cpu.x, cpu.y, cpu.sp) == (*registers[:3], sp)
                # NMOS B/unused bits are stack encodings, not hardware P flags.
                assert (cpu.p ^ status) & 0xcf == 0
                assert [memory[0xd011], memory[0xd015]] == initial_vic
                assert not bus.readings
                expected_gain = 0xf0 if pair == (2, 10) else 0x60
                assert memory[0x9813] == expected_gain
                assert memory[0x7171] == 6 and memory[0x7172] == 0x17
                assert {i: memory[0xd400+i] for i in range(25)} == expected_sid
                allowed = set(range(0x100, 0x200)) | {0x7171, 0x7172, 0x9813,
                    symbols['SidSpeechFirstValue'], 0xd011, 0xd015} | set(range(0xd400, 0xd419))
                assert all(a in allowed for a, _ in bus.writes), bus.writes
                normalized = bytearray(memory)
                normalized[0x100:0x200] = before[0x100:0x200]
                normalized[0xd400:0xd419] = before[0xd400:0xd419]
                for a in [0x7171, 0x7172, 0x9813, symbols['SidSpeechFirstValue'], 0xd011, 0xd015]:
                    normalized[a] = before[a]
                assert bytes(normalized) == before, 'Unexpected noncontract RAM effect'
                # Fixed helper guard canary and adjacent original bytes are kept.
                assert memory[0x5e2e:0x5e40] == before[0x5e2e:0x5e40]
                assert memory[0x5db0:0x5dce] == before[0x5db0:0x5dce]
                cases += 1
    return {'status': 'passed', 'abi_cases': cases, 'entry_P_values': 256,
        'stack_pointer_cases': [0, 1, 2, 7, 127, 249, 254, 255], 'oscillator_pairs': pair_cases,
        'preserved': 'A/X/Y, SP, all hardware P flags including D/I, saved VIC controls/D015',
        'effects': 'Only recognized02/0A changes speech60->F0; original reset SID/RNG registers and7171/7172; private operand+stack.',
        'scope': 'CPU logical/ABI proof; Bus injects oscillator values and raster progression, not analog SID or VIC DMA.'}


def native_cases(code, symbols, folder):
    baseline = (ROOT/'SourceBaseline/build/SpaceTaxi-original-baseline.prg').read_bytes()
    start = int.from_bytes(baseline[:2], 'little')
    results = []
    for machine in ['pal', 'ntsc']:
        for model in [0, 1]:
            name = machine+'-'+str(6581 if model == 0 else 8580)
            row = {'case': name, 'status': 'running', 'abi_trials': []}
            results.append(row)
            try:
                with DetectorVice(folder/(name+'.log'), folder/(name+'.wav'), model, machine) as v:
                    v.resume_until(0xa474, timeout=90)
                    row['command_line'] = v.command_line
                    row['resources'] = {k: resource(v, k) for k in
                        ['SidEngine', 'SidModel', 'MachineVideoStandard']}
                    assert row['resources']['SidEngine'] == 1 and row['resources']['SidModel'] == model
                    v.write(start, baseline[2:])
                    v.write(0x5dce, code)
                    for address, value in [(0x40a0, 5), (0x40a2, 24), (0x40a4, 0xfb), (0x40a5, 0xd3)]:
                        v.write(address, bytes([value]))
                    for index, sp in enumerate([0, 1, 2, 0xf9, 0xff]):
                        # These are repeated independent COLD fixtures, not model switches.
                        v.write(0x9813, b'\x60')
                        before_vic = list(v.memory(0xd011, 0xd015, 'cpu'))
                        assert before_vic[4] == 0, 'Cold fixture must have no sprites enabled'
                        values = {'A': (index*79+0x37)&255, 'X': (index*53+17)&255,
                                  'Y': (index*83+31)&255, 'FL': 0xcd if index & 1 else 0x25, 'SP': sp}
                        v.set_registers(**values)
                        v.call(symbols['SidSpeechInit'], timeout=30)
                        after = v.registers()
                        gain = v.memory(0x9813, 0x9813)[0]
                        first = v.memory(symbols['SidSpeechFirstValue'], symbols['SidSpeechFirstValue'])[0]
                        after_vic = list(v.memory(0xd011, 0xd015, 'cpu'))
                        assert all(after[k] == values[k] for k in ['A', 'X', 'Y', 'SP']), (values, after)
                        assert (after['FL'] ^ values['FL']) & 0xcf == 0, (values, after)
                        assert (before_vic[0] ^ after_vic[0]) & 0x7f == 0 and after_vic[4] == 0
                        assert first == (3 if model == 0 else 2)
                        assert gain == (0x60 if model == 0 else 0xf0)
                        assert v.memory(0x7171, 0x7172) == b'\x06\x17'
                        row['abi_trials'].append({'input_registers': values, 'returned_registers': after,
                            'first_native_oscillator': first, 'gain_immediate': gain,
                            'before_vic_11_to15': before_vic, 'after_vic_11_to15': after_vic})
                    # Separate trace captures second real CPU oscillator read.
                    v.write(0x9813, b'\x60')
                    v.set_registers(FL=0x25, A=0x37, X=23, Y=31, SP=0xff)
                    v.begin_call(symbols['SidSpeechInit'])
                    v.resume_until(symbols['SidSpeechSecondRead'], timeout=30)
                    before = v.registers()
                    v.run_instructions(1)
                    after = v.registers()
                    assert after['A'] == (11 if model == 0 else 10)
                    row['second_read_trace'] = {'before': before, 'after': after,
                        'native_second_value': after['A']}
                    v.resume_until(0x02ff, timeout=30)
                    assert v.memory(0x9813, 0x9813)[0] == (0x60 if model == 0 else 0xf0)
                    row['status'] = 'passed'
                print(name, row['status'], flush=True)
            except Exception as error:
                row.update(status='failed', error=str(error), traceback=traceback.format_exc())
                print(name, 'FAILED', str(error), flush=True)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--native', action='store_true')
    parser.add_argument('--raw', type=Path)
    args = parser.parse_args()
    folder = ULTIMATE/'tests/evidence/sid-startup'
    folder.mkdir(parents=True, exist_ok=True)
    source = ULTIMATE/'sidfix.asm'
    source_hash = sha(source.read_bytes())
    script_hash = sha(Path(__file__).read_bytes())
    code, symbols, build = assemble(folder)
    report = {'status': 'running', 'source_sha256': source_hash, 'script_sha256': script_hash,
        'code_sha256': sha(code), 'code_hex': code.hex(), 'code_bytes': len(code),
        'start': 0x5dce, 'end_exclusive': 0x5e2e, 'symbols': symbols, 'standalone_build': build,
        'baseline_sha256': sha((ROOT/'SourceBaseline/build/SpaceTaxi-original-baseline.prg').read_bytes()),
        'original_engine_sha256': sha((ROOT/'D64/taxi-cmd.prg').read_bytes()),
        'scope': 'Exact assembled96B helper, original-only engine fixture; native model proof is not physical SID proof.',
        'limitations': ['Cold-start only, I/O visible and no pre-existing sprite DMA.',
            'D011 bit7 is live raster read, not unreadable compareMSB; startup rasterIRQ unused.',
            'CPU model does not simulate analog/audio envelope or real DMA.',
            'Native evidence is reSID, not physical-hardware or subjective speech-intelligibility qualification.']}
    if args.raw:
        raw = args.raw.read_bytes()
        start = int.from_bytes(raw[:2], 'little')
        assert raw[2+0x5dce-start:2+0x5dce-start+len(code)] == code
        assert raw[2+0x9813-start] == 0x60, 'Production cold image must remain original60'
        report['integrated_raw_sha256'] = sha(raw)
    report['cpu'] = cpu_cases(code, symbols)
    print('CPU PASS', report['cpu']['abi_cases'], 'cases', flush=True)
    (folder/'qualification.json').write_text(json.dumps(report, indent=2)+'\n')
    if args.native:
        report['native'] = native_cases(code, symbols, folder)
    report['status'] = 'passed' if all(c['status'] == 'passed' for c in report.get('native', [])) else 'failed'
    assert sha(source.read_bytes()) == source_hash and sha(Path(__file__).read_bytes()) == script_hash
    (folder/'qualification.json').write_text(json.dumps(report, indent=2)+'\n')
    raise SystemExit(0 if report['status'] == 'passed' else 1)


if __name__ == '__main__':
    main()
