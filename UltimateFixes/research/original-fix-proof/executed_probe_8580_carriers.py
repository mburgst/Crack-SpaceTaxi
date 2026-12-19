"""Independently derived 8580 carrier experiments; no reference-game inputs."""
from pathlib import Path
import json,struct,hashlib,wave,traceback
from audio_backend_probe import AudioVice
from qualify_original_audio import delay,metric,resource
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()

def carrier(v,cleanup=False):
    code=bytearray([0x08,0x78])
    registers=[(0xd40c,0),(0xd40d,0xf0),(0xd409,0xff),(0xd40a,0xff),(0xd40b,0x29)]
    if cleanup:registers=[(0xd404,0),(0xd40b,0),(0xd417,0)]
    for address,value in registers:code.extend([0xa9,value,0x8d,address&255,address>>8])
    code.extend([0x28,0x60]);v.write(0x0700,code);v.call(0x0700,timeout=90)
    return code.hex()

def main():
    folder=HERE/'8580-carriers';folder.mkdir(exist_ok=True)
    raw=(ROOT/'SourceBaseline/build/SpaceTaxi-original-baseline.prg').read_bytes();start=int.from_bytes(raw[:2],'little')
    report={'status':'running','script_sha256':sha(Path(__file__).read_bytes()),'original_baseline_sha256':sha(raw),'cases':[],
       'provenance':'Original player/sample assets plus new source-derived hardware experiments. No foreign game code or assets.',
       'limitations':['Native reSID8580, not physical SID proof.','Carrier setup precedes original A4 configuration to produce a fresh envelope gate.',
                      'Only H and P word fragments are tested here; a shipped adapter needs natural caller and cleanup coverage.']}
    for variant in ['pulse-sustain15','saw-sustain15','two-saw-sustain15']:
        for word in ['H','P']:
            name=variant+'-'+word;output=folder/(name+'.wav')
            row={'variant':variant,'word':word,'status':'running','wav':output.name};report['cases'].append(row)
            try:
                with AudioVice(folder/(name+'.log'),output,1) as v:
                    v.resume_until(0xa474,timeout=90);v.write(start,raw[2:],'ram')
                    assert resource(v,'SidEngine')==1 and resource(v,'SidModel')==1
                    v.call(0x4092,timeout=90)
                    assert v.memory(0x9813,0x9813)==b'\x60' and v.memory(0x9820,0x9820)==b'\x49' and v.memory(0x98af,0x98af)==b'\1'
                    v.write(0x9813,b'\xf0')
                    if 'saw' in variant:v.write(0x9820,b'\x29')
                    if variant.startswith('two-'):
                        v.write(0x98af,b'\3');row['carrier_init_code_hex']=carrier(v)
                    v.set_registers(A=4);v.call(0x9802,timeout=90);delay(v)
                    row['event_start_pcm_frame_lower_bound']=max(0,(output.stat().st_size-44)//2-2048)
                    v.set_registers(A=ord(word));v.call(0x9802,timeout=90)
                    row['sample_pointer_after']=int.from_bytes(v.memory(0x987b,0x987c),'little')
                    row['cleanup_code_hex']=carrier(v,cleanup=True)
                    delay(v)
                    row['voice3_rng_frequency_bytes']=v.memory(0x7171,0x7172).hex()
                    row['vice_command_line']=v.command_line
                data=output.read_bytes()
                with wave.open(str(output),'rb') as w:
                    n=w.getnframes();channels=w.getnchannels();width=w.getsampwidth();rate=w.getframerate();pcm=w.readframes(n)
                assert n>44100 and channels==1 and width==2 and rate==44100
                samples=struct.unpack('<'+'h'*(len(pcm)//2),pcm)
                active=samples[row['event_start_pcm_frame_lower_bound']:]
                tail=samples[-44100:]
                row.update(status='passed',frames=n,channels=channels,rate=rate,bytes=len(data),sha256=sha(data),
                           event_and_tail=metric(active),quiet_last_second=metric(tail),clipped_samples=sum(abs(x)>=32760 for x in samples))
                print(name,'PASS',row['event_and_tail'],'tail',row['quiet_last_second'],flush=True)
            except Exception as e:
                row.update(status='failed',error=str(e),traceback=traceback.format_exc());print(name,'FAIL',str(e),flush=True)
            (folder/'qualification.json').write_text(json.dumps(report,indent=2))
    assert sha(Path(__file__).read_bytes())==report['script_sha256']
    report['status']='passed' if all(x['status']=='passed' for x in report['cases']) else 'failed'
    (folder/'qualification.json').write_text(json.dumps(report,indent=2))
    raise SystemExit(0 if report['status']=='passed' else 1)
if __name__=='__main__':main()
