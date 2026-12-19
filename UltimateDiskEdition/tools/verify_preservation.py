"""Verify all inventoried original and WIP files without modifying them."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];project=R.parent
original=json.loads((project/'Analysis/inventory.json').read_text())['inventory']
fail=[]
for row in original:
    file=project/row['file']
    h=hashlib.sha256()
    with file.open('rb') as handle:
        for block in iter(lambda:handle.read(1024*1024),b''):h.update(block)
    if h.hexdigest()!=row['sha256']:fail.append(row['file'])
report={'status':'passed' if not fail else 'failed','original_manifest':'Analysis/inventory.json','files_compared':len(original),'changed_files':fail}
(R/'build/source-preservation.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
assert not fail
