"""Shared, import-safe candidate binding for versioned native input drivers."""
from pathlib import Path
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'Analysis/full-playthrough-20261012/lifecycle'),
                str(ROOT / 'UltimateFixes/tests')]
from hidden_vice import HiddenViceBinary

ROLLBACK_SHA256 = '9680dfeaec25a84d6b792a97034df6220e22576a98b02d764b561bae48d94c81'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def add_candidate_arguments(parser):
    build = ROOT / 'UltimateMenu/build'
    parser.add_argument('--prg', type=Path, default=build / 'SpaceTaxi-Ultimate.dali.prg')
    parser.add_argument('--labels', type=Path, default=build / 'SpaceTaxi.labels')
    parser.add_argument('--menu-labels', type=Path, default=build / 'menu.labels')
    parser.add_argument('--candidate-sha256', default=ROLLBACK_SHA256)
    parser.add_argument('--machine', choices=('pal', 'ntsc'), default='pal')
    parser.add_argument('--sid-model', type=int, choices=(0, 1), default=0)


def bind_candidate(args):
    prg = args.prg.resolve(strict=True)
    label_files = [args.labels.resolve(strict=True), args.menu_labels.resolve(strict=True)]
    pin = args.candidate_sha256.lower()
    if not re.fullmatch('[0-9a-f]{64}', pin):
        raise ValueError('A full 64-digit candidate SHA256 is required')
    actual = digest(prg)
    if actual != pin:
        raise AssertionError('Candidate hash mismatch before VICE launch: ' + actual)
    labels = {}
    for path in label_files:
        for line in path.read_text().splitlines():
            match = re.match(r'al ([0-9a-fA-F]+) \.(\w+)', line)
            if match:
                labels[match[2]] = int(match[1], 16)
    for name in ('TrainerPermissions', 'TrainerRefill', 'MenuRow', 'MenuRedraw', 'MenuPoll'):
        if name not in labels:
            raise AssertionError('Missing required label before VICE launch: ' + name)
    return prg, label_files, labels, pin


class InputOnlyVice(HiddenViceBinary):
    keyboard_roundtrip = False

    def request(self, command, body=b'', timeout=60):
        if command in (0x02, 0x32, 0x72):
            raise AssertionError('Forbidden gameplay RAM, register or GETIN write')
        if command == 0x42 and not self.keyboard_roundtrip:
            raise AssertionError('Only RAM/PC-preserving KEYBOARD snapshot roundtrips allowed')
        return super().request(command, body, timeout)
