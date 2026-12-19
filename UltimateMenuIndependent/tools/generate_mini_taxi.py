"""Create mini taxi sprites exclusively from the verified original sprite PRG.

This generates art only; runtime qualification reports are separate.
Default output stays next to this script; --output-dir supports isolated builds.
"""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_SHA = '4b59e43f63ff6b52c5786551a933f59585a90eb5275cc9119b0bb7b81847a663'
POINTERS = (0xC0,0xC1,0xDC,0xDD,0xD1,0xD2,0xD3,0xD4,0xD5,0xD6,0xD7,0xD8)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def decode(raw):
    return [[(int.from_bytes(raw[y*3:y*3+3],'big')>>(22-x*2))&3
             for x in range(12)] for y in range(21)]

def encode(rows, padding):
    out = bytearray()
    for row in rows:
        value = 0
        for pixel in row:
            value = value*4+pixel
        out.extend(value.to_bytes(3,'big'))
    out.append(padding)
    return bytes(out)

def bounds(rows):
    points = [(2*x,y) for y,row in enumerate(rows) for x,pixel in enumerate(row) if pixel]
    return None if not points else {'left':min(x for x,y in points),'right':max(x for x,y in points)+1,
        'top':min(y for x,y in points),'bottom':max(y for x,y in points)}

def small_body(raw,gear_down):
    source = decode(raw)
    target = [[0]*12 for _ in range(21)]
    bottom=13 if gear_down else 10
    vertical_scale=.7 if gear_down else 5/7
    buckets={}
    # Map categorical source cells into a smaller grid, keeping each state’s
    # original bottom. Within a shared cell, prefer the closest nontransparent
    # original colour to avoid dropping thin wheels/gear completely.
    for sy in range(4,bottom+1):
        dy=int(bottom+(sy-bottom)*vertical_scale+.5)
        for sx in range(10):
            dx=(23+6*sx)//10
            pixel=source[sy][sx]
            if pixel:
                inverse_x=9.5+((dx*2+.5)-9.5)/.6
                inverse_y=bottom+(dy-bottom)/vertical_scale
                distance=(sx*2+.5-inverse_x)**2+(sy-inverse_y)**2
                buckets.setdefault((dx,dy),[]).append((distance,pixel))
    for (dx,dy),choices in buckets.items():
        target[dy][dx]=min(choices)[1]
    return encode(target,raw[63])

def small_flame(raw):
    source = decode(raw)
    target = [[0]*12 for _ in range(21)]
    buckets={}
    # Original sprite2 origin is cabX-2,cabY. Its local center11.5 therefore
    # equals the body center9.5. Apply x'=11.5+.6*(x-11.5), y'=13+.7*(y-13).
    # Map original nonzero categorical cells to nearest legal multicolour
    # cells; zero stays transparent. Flames contain only original palette codes.
    for sy,row in enumerate(source):
        dy = (44+7*sy)//10
        for sx,pixel in enumerate(row):
            dx = (27+6*sx)//10
            if pixel:
                assert 0 <= dx < 12 and 0 <= dy < 21
                inverse_x=11.5+((dx*2+.5)-11.5)/.6
                inverse_y=13+(dy-13)/.7
                distance=(sx*2+.5-inverse_x)**2+(sy-inverse_y)**2
                buckets.setdefault((dx,dy),[]).append((distance,pixel))
    for (dx,dy),choices in buckets.items():
        target[dy][dx]=min(choices)[1]
    return encode(target,raw[63])

COLOURS = [(22,25,31),(185,62,70),(247,213,79),(245,243,228)]
def draw_sprite(draw,rows,x,y,scale=5):
    for sy,row in enumerate(rows):
        for sx,pixel in enumerate(row):
            left=x+sx*2*scale
            top=y+sy*scale
            draw.rectangle([left,top,left+2*scale-1,top+scale-1],fill=COLOURS[pixel])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=HERE)
    parser.add_argument('--sprite-address',type=lambda x:int(x,0),default=0x23C0)
    parser.add_argument('--source',type=Path,default=ROOT/'D64/taxi-spri.prg')
    args=parser.parse_args()
    source_data=args.source.read_bytes()
    assert digest(source_data)==ORIGINAL_SHA,'Only this verified original asset is supported'
    source_address=int.from_bytes(source_data[:2],'little')
    source=source_data[2:]
    assert source_address==0x3000 and len(source)==45*64
    assert args.sprite_address%64==0 and 0 <= args.sprite_address < 0x4000
    assert args.sprite_address+len(POINTERS)*64 <= 0x4000
    out=args.output_dir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    combined=bytearray()
    entries=[]
    asm=['; Generated exclusively from original D64/taxi-spri.prg.',
         '; Body center9.5 and gear-down bottom13 preserved. Sprite2 center11.5.',
         '; Load in VIC bank0; integration must reserve this complete 768-byte span.',
         'MiniTaxiSprites:']
    preview=Image.new('RGB',(4*168,6*138),(36,39,45))
    draw=ImageDraw.Draw(preview)
    for index,pointer in enumerate(POINTERS):
        offset=pointer*64-source_address
        original=source[offset:offset+64]
        mini=small_body(original,bool(pointer&1)) if index<4 else small_flame(original)
        original_rows,mini_rows=decode(original),decode(mini)
        assert set(v for row in mini_rows for v in row if v) <= set(v for row in original_rows for v in row if v)
        expected={'left':4,'right':15,'top':7 if pointer&1 else 6,'bottom':13 if pointer&1 else 10}
        if index<4:
            assert bounds(mini_rows)==expected,(pointer,bounds(mini_rows),expected)
        dest=args.sprite_address+index*64
        entries.append({'original_pointer_hex':'%02X'%pointer,'original_address_hex':'%04X'%(pointer*64),
            'mini_pointer_hex':'%02X'%(dest//64),'mini_address_hex':'%04X'%dest,
            'role':'body' if index<4 else 'flame','original_bounds':bounds(original_rows),
            'mini_bounds':bounds(mini_rows),'original_sha256':digest(original),'mini_sha256':digest(mini),
            'palette_codes':sorted(set(v for row in mini_rows for v in row if v))})
        combined.extend(mini)
        asm.append('MiniTaxiSprite%02X:'%pointer)
        for start in range(0,64,16):
            asm.append('    .byte '+','.join('$%02x'%b for b in mini[start:start+16]))
        pair_row=(index//4)*2
        for row,pixels,label in [(pair_row,original_rows,'Original'),(pair_row+1,mini_rows,'Mini')]:
            x=(index%4)*168+18
            y=row*138+26
            draw.text((x,y-17),'%02X %s'%(pointer,label),fill='white')
            draw_sprite(draw,pixels,x,y)
    assert len(combined)==768
    asm.extend(['MiniTaxiSpritesEnd:','', '; Lookup lists ordered identically to sprite data.',
        'MiniTaxiOriginalPointers:', '    .byte '+','.join('$%02x'%p for p in POINTERS),
        'MiniTaxiRemappedPointers:', '    .byte '+','.join('$%02x'%(args.sprite_address//64+i) for i in range(12))])
    # Tables are separate from the768B VIC sprite region.
    sprites_asm=asm[:asm.index('; Lookup lists ordered identically to sprite data.')]
    tables_asm=asm[asm.index('; Lookup lists ordered identically to sprite data.'):]
    (out/'mini-taxi-sprites.bin').write_bytes(combined)
    (out/'mini-taxi-sprites.asm').write_text('\n'.join(sprites_asm)+'\n',encoding='ascii')
    (out/'mini-taxi-pointer-map.asm').write_text('\n'.join(tables_asm)+'\n',encoding='ascii')
    preview.save(out/'mini-taxi-preview.png')
    report={'kind':'original-only mini taxi art; runtime qualification is separate',
        'source':str(args.source.resolve()),'source_sha256':digest(source_data),
        'generator_sha256':digest(Path(__file__).read_bytes()),'sprite_bytes':len(combined),
        'sprite_start_hex':'%04X'%args.sprite_address,'sprite_end_inclusive_hex':'%04X'%(args.sprite_address+767),
        'sprite_payload_sha256':digest(combined),'pointer_mapping':entries,
        'body_transform':'Original multicolour-cell cropx0..9; horizontal scale.6 aroundpixelcenter9.5. '
            'Gear-up y4..10 ->y6..10 (5rows); gear-downy4..13 ->y7..13 (7rows). '
            'Nearest nontransparent categorical source colour within each collapsed cell preserves thin gear.',
        'flame_transform':'Original nonzero cells ->nearest legal cells under x center11.5 scale.6; y bottom13 scale.7.',
        'original_contracts':{'taxi_sprite':0,'flame_sprite':2,'passenger_sprite':1,
            'body_state_pointers':'C0/C1 right, DC/DD left; bit0=gear-down',
            'taxi_coordinates':'7175/7185 Xlo/MSB;717D Y',
            'flame_coordinates':'7177/7187 Xlo/MSB=cabX-2;717F Y=cabY',
            'thrust_pointer_table_hex':'6DB0','thrust_table_0_through_10_hex':
                ['00','D8','D4','00','D5','D2','D1','00','D7','D3','D6'],
            'sprite_emission_loop_hex':'42A0','pointer_load_hex':'42A6','pointer_store_hex':'42A9'},
        'limitations':['Runtime qualification is separate; trainer must gate attract/recording/ending states.',
            'Prototype does not alter thrust/fuel/collision/landing code or original sprite bytes.',
            'Palette preview uses original red/yellow with neutral colour for sprite-own code11.',
            'VIC X/Y expansion must be0 for sprites0/2; preserve original hardware state.',
            'Crash/ending/passenger/environment sprite pointers must bypass remapping.']}
    (out/'mini-taxi.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'sprite_bytes':len(combined),'sha256':digest(combined),
        'output_dir':str(out),'pointer_map':[(e['original_pointer_hex'],e['mini_pointer_hex'],e['mini_bounds'])
            for e in entries]},indent=2))

if __name__=='__main__':
    main()
