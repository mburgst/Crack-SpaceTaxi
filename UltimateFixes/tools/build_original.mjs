// Generates readable, address-stable engine source and packs original assets.
// No files from Legacy, Downloads or third-party game releases are inputs.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const parent=path.dirname(root);
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const hex=n=>'$'+n.toString(16).padStart(4,'0');
const run=(exe,args,cwd=root)=>new Promise((resolve,reject)=>{
  const c=spawn(exe,args,{cwd,windowsHide:true}); let out='';
  c.stdout.on('data',x=>out+=x);c.stderr.on('data',x=>out+=x);
  c.on('error',reject);c.on('close',code=>code?reject(new Error(`${exe}: ${code}\n${out}`)):resolve(out));
});
const tass=process.env.SPACETAXI_64TASS||'C:/C64/Tools/64tass-1.60.3243/64tass.exe';
const dali=process.env.SPACETAXI_DALI||'C:/C64/Tools/dali035-win_x64/dali035.exe';
const python=process.env.SPACETAXI_PYTHON||'C:/Programme/Python/Python39/python.exe';
await fs.mkdir(path.join(root,'generated/packed'),{recursive:true});
await fs.mkdir(path.join(root,'generated/levels'),{recursive:true});
await fs.mkdir(path.join(root,'build'),{recursive:true});
const disk=await fs.readFile(path.join(parent,'Space_Taxi_(Original).d64'));
if(hash(disk)!=='456b8124f50e785c4679ef2f7c105f7b44dafb973403e8f22dbdff45ca37659a')
  throw new Error('Original disk hash changed; refuse ambiguous provenance');
const main=await fs.readFile(path.join(parent,'D64/taxi-cmd.prg'));
if(hash(main)!=='8c3e6d225e25a28114fadf06cd67f9f56ad0851a3288b06c24126df345a86398')
  throw new Error('Original main hash changed');
await run(python,[path.join(root,'tools/generate_mini_taxi.py'),'--output-dir',path.join(root,'generated'),'--sprite-address','0x23c0']);

// The accepted baseline listing gives every original source line its address.
// Rebuild it if absent. It is a byte-exact original-derived disassembly.
const base=path.join(parent,'SourceBaseline');
await run(tass,['-i','--cbm-prg','-o','build/SpaceTaxi-original-baseline.prg',
  '-l','build/SpaceTaxi.labels','--vice-labels','-L','build/SpaceTaxi.listing',
  '--line-numbers','SpaceTaxi.asm'],base);
const baseline=await fs.readFile(path.join(base,'build/SpaceTaxi-original-baseline.prg'));
if(!baseline.subarray(2+0x4000-0x0801,2+0x7530-0x0801).equals(main.subarray(2)))
  throw new Error('Baseline engine source does not reproduce original');
const text=await fs.readFile(path.join(base,'includes/taxi-cmd.asm'),'utf8');
const lines=text.split(/\r?\n/);
const listing=await fs.readFile(path.join(base,'build/SpaceTaxi.listing'),'utf8');
const addresses=new Map();let inCore=false;
const symbols=new Map((await fs.readFile(path.join(base,'build/SpaceTaxi.labels'),'utf8')).split(/\r?\n/).map(x=>x.match(/^al ([\da-f]+) \.(\w+)/)).filter(Boolean).map(m=>[m[2],parseInt(m[1],16)]));
for(const line of listing.split(/\r?\n/)){
  if(line.includes('Processing file:'))inCore=line.includes('includes/taxi-cmd.asm');
  if(!inCore)continue;
  const m=line.match(/^(\d+)\t(?:[.>]|=\$)([\da-f]{4})\t/);
  if(m&&!addresses.has(+m[1]-1))addresses.set(+m[1]-1,parseInt(m[2],16));
}
const trainer=JSON.parse(await fs.readFile(path.join(root,'tools/trainer_patches.json'),'utf8'));
// Hook records are normalized below, accepting an array or named patches.
const trainerHooks=Array.isArray(trainer)?trainer:(trainer.patches||trainer.hooks);
if(!Array.isArray(trainerHooks))throw new Error('Trainer patch list missing');
const patches=new Map();
const originalFixes=JSON.parse(await fs.readFile(path.join(root,'tools/original_fixes.json'),'utf8'));
for(const fix of originalFixes.fixes) for(const x of fix.patches) {
  const before=Buffer.from(x.expected_hex,'hex');
  if(!main.subarray(2+x.address-0x4000,2+x.address-0x4000+before.length).equals(before))
    throw new Error('Original fix input mismatch: '+fix.id+' '+hex(x.address));
  patches.set(x.address,x.asm);
}
for(const x of trainerHooks){
  const address=typeof x.address==='number'?x.address:parseInt(String(x.address).replace(/^\$/,''),16);
  const asm=x.asm||x.assembly||x.instruction;
  if(!asm)throw new Error('Trainer hook has no assembly at '+hex(address));
  patches.set(address,asm);
}
// Startup no longer reactivates the original drive validation routine.
patches.set(0x5eb3,'.byte $ea, $ea, $ea ; disk validation activation removed');
patches.set(0x5eb6,'jsr StartupFixedResident');
patches.set(0x5eb9,'.byte $ea, $ea, $ea ; original scores already embedded');
const ranges=[
  [0x4924,0x492c,'    jmp RecordingFrame ; bound original demo buffer before resident data\n'],
  [0x4962,0x498c,'    jmp $498c ; demo recording remains in RAM; no disk SAVE\n'],
  [0x4a88,0x4b83,'    .byte $49 ; byte preceding original score table\n    .binary "highscores.bin"\n'],
  [0x4c03,0x4c1f,'StartupFixedResident:\n    lda $50c1\n    sta $716b\n    lda #1\n    sta $721c\n    jsr MemoryLoadLevel\n    lda #4\n    jsr $9802\n    rts\n'],
  [0x4e11,0x4e35,'    rts ; high score edits already update the resident table\n'],
  [0x5d3d,0x5e2f,'    .include "../mini.asm" ; original-derived small taxi gameplay display\n    .include "../sidfix.asm" ; independent cold-start SID correction\n'],
  [0x5f07,0x5f18,'    jmp $5f18 ; original disk-protection checksum gate removed\n'],
  [0x621f,0x62ef,'    jmp MemoryLoadLevel\n'],
  [0x6f55,0x704e,'; Disk loader and filenames replaced by resident loader.\n'],
  [0x706a,0x7085,'    rts ; obsolete drive command\n'],
  [0x70da,0x7148,'; Unreachable assembler source before live game state removed.\n'],
  [0x7227,0x7530,'; Unreachable trailing assembler source removed.\n']
];
let out='; Original engine, address-stable readable source. Generated by tools/build_original.mjs.\n';
let previousRange=null;
for(let i=0;i<lines.length;i++){
  const a=addresses.get(i);
  const range=a===undefined?null:ranges.find(r=>a>=r[0]&&a<r[1]);
  // Encoding delimiters must survive deleted data lines.
  if(range){
    if(previousRange!==range){out+=`\n* = ${hex(range[0])}\n${range[2]}`;previousRange=range;}
    const name=lines[i].match(/^([A-Za-z_]\w*)\b/);
    if(name)out+=`${name[1]} = ${hex(symbols.get(name[1])??a)} ; removed original region\n`;
    continue;
  }
  if(a!==undefined&&previousRange){out+=`\n* = ${hex(a)}\n`;previousRange=null;}
  if(a!==undefined&&patches.has(a)){
    const name=lines[i].match(/^([A-Za-z_]\w*)\b/);
    out+=(name?`${name[1]} `:'    ')+patches.get(a)+` ; original hook ${hex(a)}\n`;
  }else out+=lines[i]+'\n';
}
await fs.writeFile(path.join(root,'generated/taxi-cmd.asm'),out);
for(const name of ['taxi-end','taxi-char','taxi-spri','taxi-inst','taxi-title','taxi-voice','taxi-voc'])
  await fs.copyFile(path.join(base,'includes',name+'.asm'),path.join(root,'includes',name+'.asm'));

// Dali streams are whole contiguous chunks, placed without overlap into proven holes.
const chunks=[];const sources=[];
for(const name of (await fs.readdir(path.join(parent,'D64'))).filter(x=>/^(taxi-mod-|sprites-|demo-).*\.prg$/.test(x)).sort()){
  const original=await fs.readFile(path.join(parent,'D64',name));
  let payload=Buffer.from(original.subarray(2));
  if(name.startsWith('taxi-mod-')){
    for(let i=1000;i<2000;i++)payload[i]&=15;
    const cleaned=path.join(root,'generated','cleaned_'+name.replaceAll('-','_').replace('.prg','.bin'));
    try{const c=await fs.readFile(cleaned);payload.fill(0);c.copy(payload);for(let i=1000;i<2000;i++)payload[i]&=15;}
    catch(e){throw new Error('Missing original-only level cleanup: '+cleaned+' '+e.message);}
    await fs.writeFile(path.join(root,'generated/levels',name.replace('.prg','.raw')),payload);
  }
  const raw=path.join(root,'generated/packed',name.replace('.prg','.raw'));
  const packed=raw.replace('.raw','.dali');
  await fs.writeFile(raw,payload);
  // Always derive the stream again. Matching raw input cannot establish that
  // an existing packed file is intact or came from this Dali configuration.
  await run(dali,['--binfile','--no-inplace','-o',packed,raw]);
  const b=await fs.readFile(packed);
  chunks.push({name,label:'Stream_'+name.replace(/[- .]/g,'_'),size:b.length,sha256:hash(b),file:path.relative(root,packed).replaceAll('\\','/')});
  sources.push({name,original_sha256:hash(original),clean_payload_sha256:hash(payload),payload_bytes:payload.length,packed_bytes:b.length,packed_sha256:hash(b)});
}
const slabs=[
  [0x1604,0x1770],[0x26c0,0x2800],[0x3b40,0x3c00],[0x3fe8,0x4000],
  [0x80e8,0x9024],[0x97f4,0x9800],[0x98c1,0x9b00],
  [0xb866,0xc000],[0xc096,0xc160],[0xc75b,0xcb00],[0xcfa5,0xcfff],
  [0xd000,0xfffa]
].map(([start,end])=>({start,end,cursor:start}));
for(const c of [...chunks].sort((a,b)=>b.size-a.size)){
  const fit=slabs.filter(s=>s.end-s.cursor>=c.size).sort((a,b)=>(a.end-a.cursor)-(b.end-b.cursor))[0];
  if(!fit)throw new Error('Resident packed assets do not fit: '+c.name);
  c.address=fit.cursor;fit.cursor+=c.size;
}
let packedAsm='; Original-only Dali streams in audited RAM holes.\n';
for(const c of [...chunks].sort((a,b)=>a.address-b.address))
  packedAsm+=`* = ${hex(c.address)}\n${c.label}:\n    .binary "${c.file.replace(/^generated\//,'')}"\n`;
await fs.writeFile(path.join(root,'generated/packed-assets.asm'),packedAsm);
let dirs='; One entry per original module A..Y.\n';
for(const [dir,prefix] of [['LevelStreams','taxi-mod-'],['SpriteStreams','sprites-'],['DemoStreams','demo-']]){
  dirs+=dir+':\n';for(let i=0;i<25;i++){
    const c=chunks.find(x=>x.name===prefix+String.fromCharCode(97+i)+'.prg');
    dirs+=`    .word ${c?c.label:0}\n`;
  }
}
await fs.writeFile(path.join(root,'generated/directories.asm'),dirs);
const music=await fs.readFile(path.join(parent,'D64/taxi-music.prg'));
let musicAsm='; Original music/speech selector, streams, state, player.\n';
for(const [start,end] of [[0xc160,0xc75b],[0xcb00,0xcfa5]]){
  musicAsm+=`* = ${hex(start)}\n`;
  const b=music.subarray(2+start-0xc000,2+end-0xc000);
  for(let i=0;i<b.length;i+=16)musicAsm+='    .byte '+[...b.subarray(i,i+16)].map(x=>hex(x).replace('$00','$')).join(', ')+'\n';
}
await fs.writeFile(path.join(root,'generated/taxi-music.asm'),musicAsm);
const scores=await fs.readFile(path.join(parent,'D64/hiscores-taxi.prg'));
// Original main already includes a table; patch its data at boot from original disk scores.
await fs.writeFile(path.join(root,'generated/highscores.bin'),scores.subarray(2));
// Also deliver one literal ASM source file: no includes or binary files needed
// for its assembly. It is equivalent to the maintainable modular entry point.
async function flatten(file){
  const source=await fs.readFile(file,'utf8');let result='';
  for(const line of source.split(/\r?\n/)){
    const include=line.match(/^\s*\.include "([^"]+)"/);
    const binary=line.match(/^\s*\.binary "([^"]+)"/);
    if(include){
      const child=path.resolve(path.dirname(file),include[1]);
      result+=`\n; BEGIN ${path.relative(root,child).replaceAll('\\','/')}\n`+await flatten(child)+'\n; END INCLUDED SOURCE\n';
    }else if(binary){
      const child=path.resolve(path.dirname(file),binary[1]);
      result+=`; Original-derived bytes from ${path.relative(root,child).replaceAll('\\','/')}\n`;
      const bytes=await fs.readFile(child);
      for(let i=0;i<bytes.length;i+=16)
        result+='    .byte '+[...bytes.subarray(i,i+16)].map(x=>'$'+x.toString(16).padStart(2,'0')).join(', ')+'\n';
    }else result+=line+'\n';
  }
  return result;
}
await fs.writeFile(path.join(root,'SpaceTaxi-Standalone.asm'),await flatten(path.join(root,'SpaceTaxi.asm')));
await fs.writeFile(path.join(root,'build/provenance.json'),JSON.stringify({original_disk_sha256:hash(disk),main_sha256:hash(main),toolchain:{assembler_sha256:hash(await fs.readFile(tass)),packer_sha256:hash(await fs.readFile(dali)),stream_arguments:['--binfile','--no-inplace'],packed_cache_reuse:false},sources,chunks,slabs,ranges: ranges.map(x=>({start:x[0],end:x[1]}))},null,2));
console.log(`Generated ${chunks.length} original streams, ${chunks.reduce((n,x)=>n+x.size,0)} packed bytes.`);
