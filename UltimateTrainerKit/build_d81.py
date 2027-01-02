"""Copies the files of the release D64 unchanged to a D81 for a 1581: python build_d81.py"""
from pathlib import Path
import hashlib, os, subprocess, tempfile
HERE = Path(__file__).resolve().parent
RELEASE = HERE.parent/'Releases/SpaceTaxi-Ultimate-TrainerKit-r5-2026-12-25'
C1541 = os.environ.get('C1541', r'C:\C64\Tools\GTK3VICE-3.10-win64\bin\c1541.exe')
D64, D81, LABEL, FILES = 'SpaceTaxi-Ultimate.d64', 'SpaceTaxi-Ultimate.d81', 'space taxi,st', ('space taxi', 'taxi docs', 'taxi-hiscores')


def run(*args):
    r = subprocess.run([C1541, *map(str, args)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout+r.stderr


def main():
    with tempfile.TemporaryDirectory() as t:
        t, image = Path(t), RELEASE/D81
        run('-format', LABEL, 'd81', image)
        for i, name in enumerate(FILES):
            run('-attach', RELEASE/D64, '-read', name, t/f'{i}.prg')
            run('-attach', image, '-write', t/f'{i}.prg', name)
            run('-attach', image, '-read', name, t/'back.prg')
            assert (t/'back.prg').read_bytes() == (t/f'{i}.prg').read_bytes(), name
    sums = [x for x in (RELEASE/'SHA256SUMS.txt').read_text().splitlines() if not x.endswith(D81)]
    sums.append(hashlib.sha256(image.read_bytes()).hexdigest()+' *'+D81)
    (RELEASE/'SHA256SUMS.txt').write_bytes(('\n'.join(sums)+'\n').encode())
    print(image)


if __name__ == '__main__':
    main()
