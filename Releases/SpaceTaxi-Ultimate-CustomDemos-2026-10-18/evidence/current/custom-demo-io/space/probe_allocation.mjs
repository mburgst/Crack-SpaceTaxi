// Read-only allocator probe: reuses generated stream lengths without packing.
import fs from 'node:fs/promises';
import path from 'node:path';
const root=path.resolve('UltimateCustomDemos');
const source=await fs.readFile(path.join(root,'tools/build_original.mjs'),'utf8');
const allocator=source.slice(source.indexOf('const slabs=['),source.indexOf("let packedAsm="));
if(!allocator.startsWith('const slabs=['))throw Error('Allocator source not found');
const chunks=[];
for(const name of (await fs.readdir(path.join(root,'generated/packed'))).sort()){
 if(!/^(taxi-mod-|sprites-|demo-[hmst]).*\.dali$/.test(name))continue;
 chunks.push({name,size:(await fs.stat(path.join(root,'generated/packed',name))).size});
}
const io=(await fs.stat(path.join(root,'generated/packed/demo-io.dali'))).size;
const menu=(await fs.stat(path.join(root,'generated/packed/trainer-menu.dali'))).size;
const parts=+(process.argv[2]||8);
for(let i=0;i<parts;i++)chunks.push({name:'demo-io-part'+i,size:Math.ceil(io/parts)});
for(let i=0;i<4;i++)chunks.push({name:'menu-part'+i,size:Math.ceil(menu/4)});
const summary={ioBytes:io,menuBytes:menu,ioParts:parts,ioPartBytes:Math.ceil(io/parts),chunks:chunks.length,totalPackedBytes:chunks.reduce((n,c)=>n+c.size,0)};
try{
 const fn=new Function('chunks',allocator+'return {chunks,slabs};');
 const out=fn(chunks);
 summary.status='passed';summary.capacity=out.slabs.reduce((n,s)=>n+s.end-s.start,0);
 summary.free=summary.capacity-summary.totalPackedBytes;
 summary.slabs=out.slabs.map(s=>({start:s.start.toString(16),end:s.end.toString(16),free:s.end-s.cursor,chunks:out.chunks.filter(c=>c.address>=s.start&&c.address<s.end).map(c=>({name:c.name,bytes:c.size,address:c.address.toString(16)}))}));
}catch(error){summary.status='failed';summary.error=String(error);}
console.log(JSON.stringify(summary,null,2));
