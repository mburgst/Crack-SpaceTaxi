"""Original-only sprite inspection and a 2/3-size cab art experiment.

Outputs only beside this script. No accepted build/source modifications.
"""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'D64/taxi-spri.prg'
data = SOURCE.read_bytes()
address = int.from_bytes(data[:2], 'little')
payload = data[2:]
assert address == 0x3000 and len(payload) == 45*64

def decode(raw):
    rows = []
    for y in range(21):
        row = int.from_bytes(raw[y*3:y*3+3], 'big')
        rows.append([(row >> (22-x*2)) & 3 for x in range(12)])
    return rows

def encode(rows, pad=0):
    out = bytearray()
    for row in rows:
        value = 0
        for pixel in row:
            value = value*4+pixel
        out.extend(value.to_bytes(3, 'big'))
    out.append(pad)
    return bytes(out)

def bounds(rows):
    points = [(x*2,y) for y,row in enumerate(rows) for x,pixel in enumerate(row) if pixel]
    if not points:
        return None
    return {'left':min(x for x,y in points),'top':min(y for x,y in points),
        'right':max(x for x,y in points)+1,'bottom':max(y for x,y in points)}

def sprite(pointer):
    offset = pointer*64-address
    return payload[offset:offset+64]

# Shrink the whole 24x21 grid to 16x14, centered horizontally and with original
# ground/gear bottom anchored at y=20. This preserves logical VIC coordinates.
# Source pixels are categorical two-bit SID/VIC colour values: nearest sample
# rather than image resampling that invents colours.
def shrink(raw):
    original = decode(raw)
    result = [[0]*12 for _ in range(21)]
    for dy in range(14):
        sy = min(20, (dy*21+7)//14)
        for dx in range(8):
            sx = min(11, (dx*12+4)//8)
            result[7+dy][2+dx] = original[sy][sx]
    return encode(result,raw[63])

COLOURS = [(22,25,31),(185,62,70),(247,213,79),(245,243,228)]
def draw_sprite(draw, rows, x, y, scale=4):
    for sy,row in enumerate(rows):
        for sx,pixel in enumerate(row):
            left = x+sx*2*scale
            top = y+sy*scale
            draw.rectangle([left,top,left+2*scale-1,top+scale-1],fill=COLOURS[pixel])

sheet = Image.new('RGB',(8*116,6*116),(36,39,45))
draw = ImageDraw.Draw(sheet)
entries=[]
for index in range(45):
    pointer = 0xC0+index
    raw=sprite(pointer)
    rows=decode(raw)
    x=(index%8)*116+10
    y=(index//8)*116+22
    draw.text((x,y-17),'%02X $%04X'%(pointer,pointer*64),fill='white')
    draw_sprite(draw,rows,x,y)
    entries.append({'pointer_hex':'%02X'%pointer,'address_hex':'%04X'%(pointer*64),
        'bounds_pixels':bounds(rows),'sha256':hashlib.sha256(raw).hexdigest()})
sheet.save(HERE/'original-multicolour-sprites.png')

cab_pointers=(0xC0,0xC1,0xDC,0xDD)
small_payload=bytearray()
small_entries=[]
comparison=Image.new('RGB',(4*224,2*120),(36,39,45))
draw=ImageDraw.Draw(comparison)
asm=['; Scratch sprite data derived only from D64/taxi-spri.prg.',
     '; Multicolour 24x21 grid ->16x14 pixels in the same grid.',
     '; Place in scratch integration; no fixed memory address is allocated here.',
     'SmallTaxiSpriteData:']
for i,pointer in enumerate(cab_pointers):
    original=sprite(pointer)
    reduced=shrink(original)
    small_payload.extend(reduced)
    for row,raw,label in [(0,original,'Original'),(1,reduced,'Small')]:
        x=i*224+16
        y=row*120+28
        draw.text((x,y-18),'%02X %s'%(pointer,label),fill='white')
        draw_sprite(draw,decode(raw),x,y,scale=6)
    small_entries.append({'pointer_hex':'%02X'%pointer,'original_address_hex':'%04X'%(pointer*64),
        'original_bounds':bounds(decode(original)), 'small_bounds':bounds(decode(reduced)),
        'original_sha256':hashlib.sha256(original).hexdigest(),
        'small_sha256':hashlib.sha256(reduced).hexdigest()})
    asm.append('SmallTaxiSprite%02X:'%pointer)
    for start in range(0,64,16):
        asm.append('    .byte '+','.join('$%02x'%b for b in reduced[start:start+16]))
comparison.save(HERE/'cab-comparison.png')
(HERE/'small-taxi-sprites.bin').write_bytes(small_payload)
(HERE/'small-taxi-sprites.asm').write_text('\n'.join(asm)+'\n',encoding='ascii')
report={'kind':'scratch original-only cab art derivation; unqualified prototype',
    'source':str(SOURCE.relative_to(ROOT)),'source_sha256':hashlib.sha256(data).hexdigest(),
    'source_load_address_hex':'3000','source_bytes':len(payload),
    'generator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'method':'Nearest categorical 2bit sample from full12x21 multicolour-cell grid to8x14 cells; '
        'placed at destination cellx2,y7; original VIC X/Y unchanged, frame bottom anchored.',
    'all_original_multicolour_sprite_bounds':entries,'cab_frames':small_entries,
    'small_payload_sha256':hashlib.sha256(small_payload).hexdigest(),
    'limitations':['No native or production integration verification yet.',
        'Palette in inspection sheet uses standard original red/yellow with neutral sprite-own colour.',
        'Exhaust/crash/ending frames are not altered by this initial art prototype.']}
(HERE/'sprites.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(small_entries,indent=2))
